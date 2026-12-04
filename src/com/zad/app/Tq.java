package com.zad.app;

import android.content.Context;
import android.webkit.WebResourceResponse;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.RandomAccessFile;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.HashMap;
import java.util.Map;

/**
 * «مايك ترتيل»: downloads transformers.js + ONNX runtime + Tarteel's Quran Whisper model into filesDir/tq
 * and serves them to the WebView at https://zad.local/tq/... (the page itself is file://).
 * JS callback: onTq(done, total, state, msg) with state dl | ok | err | cancel.
 */
public class Tq {
    static final String RT = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1/dist/";
    static final String HF = "https://huggingface.co/Oa-4/whisper-base-ar-quran-ONNX-tjs/resolve/main/";
    // [url, local path under filesDir/tq, approx bytes (for the progress bar before sizes are known)]
    static final String[][] FILES = {
        { RT + "transformers.min.js", "transformers.min.js", "888173" },
        { RT + "ort-wasm-simd-threaded.jsep.mjs", "ort-wasm-simd-threaded.jsep.mjs", "44484" },
        { RT + "ort-wasm-simd-threaded.jsep.wasm", "ort-wasm-simd-threaded.jsep.wasm", "21596019" },
        { HF + "config.json", "model/m/config.json", "1220" },
        { HF + "generation_config.json", "model/m/generation_config.json", "276" },
        { HF + "preprocessor_config.json", "model/m/preprocessor_config.json", "356" },
        { HF + "tokenizer.json", "model/m/tokenizer.json", "3650000" },
        { HF + "tokenizer_config.json", "model/m/tokenizer_config.json", "20500" },
        { HF + "added_tokens.json", "model/m/added_tokens.json", "2110" },
        { HF + "special_tokens_map.json", "model/m/special_tokens_map.json", "2180" },
        { HF + "vocab.json", "model/m/vocab.json", "836000" },
        { HF + "merges.txt", "model/m/merges.txt", "494000" },
        { HF + "normalizer.json", "model/m/normalizer.json", "52700" },
        { HF + "onnx/encoder_model_quantized.onnx", "model/m/onnx/encoder_model_quantized.onnx", "23100000" },
        { HF + "onnx/decoder_model_merged_quantized.onnx", "model/m/onnx/decoder_model_merged_quantized.onnx", "208000000" },
    };
    static volatile boolean busy, cancel;

    static File root(Context c) { return new File(c.getFilesDir(), "tq"); }

    public static boolean ready(Context c) { return new File(root(c), "ok").exists(); }

    static void js(String s) { AudioService.js(s); }
    static void report(long done, long total, String st, String msg) {
        js("window.onTq&&onTq(" + done + "," + total + ",'" + st + "'," + org.json.JSONObject.quote(msg == null ? "" : msg) + ")");
    }

    public static void cancel() { cancel = true; }

    public static void delete(Context c) {
        cancel = true;
        del(root(c));
    }
    static void del(File f) {
        File[] k = f.listFiles();
        if (k != null) for (File x : k) del(x);
        f.delete();
    }

    public static void download(final Context ctx) {
        if (busy) return;
        busy = true; cancel = false;
        final Context c = ctx.getApplicationContext();
        new Thread(new Runnable() { public void run() {
            long total = 0, done = 0;
            for (String[] f : FILES) total += Long.parseLong(f[2]);
            try {
                File r = root(c);
                long last = 0;
                for (String[] f : FILES) {
                    File out = new File(r, f[1]);
                    long want = Long.parseLong(f[2]);
                    if (out.exists() && out.length() > 0) { done += Math.max(out.length(), 0); continue; }
                    out.getParentFile().mkdirs();
                    File part = new File(out.getPath() + ".part");
                    int tries = 0;
                    while (true) {
                        long have = part.exists() ? part.length() : 0;
                        HttpURLConnection h = (HttpURLConnection) new URL(f[0]).openConnection();
                        h.setInstanceFollowRedirects(true);
                        h.setConnectTimeout(20000); h.setReadTimeout(30000);
                        h.setRequestProperty("User-Agent", "Zad");
                        if (have > 0) h.setRequestProperty("Range", "bytes=" + have + "-");
                        int code;
                        try { code = h.getResponseCode(); } catch (Exception e) { if (++tries > 4) throw e; Thread.sleep(2000); continue; }
                        if (code == 416) { h.disconnect(); break; }               // already complete
                        if (code != 200 && code != 206) { h.disconnect(); if (++tries > 4) throw new Exception("HTTP " + code + " " + f[1]); Thread.sleep(2000); continue; }
                        if (code == 200 && have > 0) { done -= have; have = 0; }  // server ignored Range: start again
                        long len = h.getContentLengthLong();
                        if (len > 0) { total += (have + len) - want; want = have + len; }
                        RandomAccessFile raf = new RandomAccessFile(part, "rw");
                        raf.setLength(have); raf.seek(have);
                        InputStream in = h.getInputStream();
                        byte[] buf = new byte[65536];
                        int n;
                        try {
                            while ((n = in.read(buf)) > 0) {
                                if (cancel) throw new InterruptedException();
                                raf.write(buf, 0, n); done += n;
                                long now = System.currentTimeMillis();
                                if (now - last > 500) { last = now; report(done, total, "dl", f[1]); }
                            }
                        } catch (InterruptedException ie) {
                            raf.close(); in.close(); h.disconnect(); throw ie;
                        } catch (Exception e) {
                            raf.close(); in.close(); h.disconnect();
                            if (++tries > 6) throw e;
                            Thread.sleep(2000); continue;                         // resume with Range
                        }
                        raf.close(); in.close(); h.disconnect();
                        break;
                    }
                    if (!part.renameTo(out)) throw new Exception("rename " + f[1]);
                }
                new FileOutputStream(new File(r, "ok")).close();
                report(total, total, "ok", "");
            } catch (InterruptedException ie) {
                report(done, total, "cancel", "");
            } catch (Throwable t) {
                report(done, total, "err", String.valueOf(t.getMessage() != null ? t.getMessage() : t));
            } finally { busy = false; }
        } }).start();
    }

    static Context app;
    /** true if the app may record; otherwise asks (request code 9 → JS onMicPerm) and returns false. */
    public static boolean mic(Context c) {
        app = c.getApplicationContext();
        if (android.os.Build.VERSION.SDK_INT < 23 || c.checkSelfPermission("android.permission.RECORD_AUDIO") == 0) return true;
        if (c instanceof android.app.Activity) ((android.app.Activity) c).requestPermissions(new String[] { "android.permission.RECORD_AUDIO" }, 9);
        return false;
    }

    /** WebView getUserMedia: grant only the microphone, and only when the app itself holds RECORD_AUDIO. */
    public static void grant(android.webkit.PermissionRequest r) {
        try {
            boolean ok = app == null || android.os.Build.VERSION.SDK_INT < 23 || app.checkSelfPermission("android.permission.RECORD_AUDIO") == 0;
            if (ok) for (String x : r.getResources()) if ("android.webkit.resource.AUDIO_CAPTURE".equals(x)) { r.grant(new String[] { x }); return; }
            r.deny();
        } catch (Throwable ignored) {}
    }

    static final Map<String, String> MIME = new HashMap<String, String>();
    static {
        MIME.put("js", "text/javascript"); MIME.put("mjs", "text/javascript"); MIME.put("wasm", "application/wasm");
        MIME.put("json", "application/json"); MIME.put("txt", "text/plain");
    }

    /** Called from Client.shouldInterceptRequest (any thread). */
    public static WebResourceResponse serve(Context c, String url) {
        try {
            if (url == null || !url.startsWith("https://zad.local/tq/")) return null;
            String p = url.substring("https://zad.local/tq/".length());
            int q = p.indexOf('?'); if (q >= 0) p = p.substring(0, q);
            p = java.net.URLDecoder.decode(p, "UTF-8");
            Map<String, String> hd = new HashMap<String, String>();
            hd.put("Access-Control-Allow-Origin", "*");
            hd.put("Cache-Control", "no-cache");
            if (p.contains("..")) return new WebResourceResponse("text/plain", "utf-8", 403, "Forbidden", hd, null);
            File f = new File(root(c), p);
            if (!f.isFile()) return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", hd, null);
            String ext = p.substring(p.lastIndexOf('.') + 1);
            String mt = MIME.containsKey(ext) ? MIME.get(ext) : "application/octet-stream";
            hd.put("Content-Length", String.valueOf(f.length()));
            return new WebResourceResponse(mt, mt.startsWith("text") || mt.endsWith("json") ? "utf-8" : null, 200, "OK", hd, new FileInputStream(f));
        } catch (Throwable t) {
            return null;
        }
    }
}
