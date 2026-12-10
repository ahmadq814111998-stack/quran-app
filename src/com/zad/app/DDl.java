package com.zad.app;

import android.content.Context;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.File;

/** Offline dua recordings (spec docs/specs/dua-offline.md): downloads mp3s into filesDir/d/<fname>.
 *  JS callbacks: onDDl(state,i,n,doneBytes,totalBytes,fname) — 1 progress, 2 file done, -1 file failed,
 *  -3 job end (i = failed count), -4 cancelled, -5 busy, -6 not enough space; onDDlSz(json {fname:bytes}). */
public class DDl {
    static volatile boolean busy, cancel, sizing;
    static volatile int jobN, jobI; static volatile long jobDone, jobTotal; static volatile String jobCur = "";

    static File dir(Context c) { File d = new File(c.getNoBackupFilesDir(), "d"); d.mkdirs(); return d; }
    static boolean safe(String f) { return f != null && f.matches("d[0-9a-f]{8}\\.mp3"); }
    static void js(String s) { AudioService.js(s); }
    static String q(String s) { return JSONObject.quote(s == null ? "" : s); }
    static final String UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36";

    /** open with manual redirects; method GET/HEAD; from = Range start (0 = none). null on failure. */
    static java.net.HttpURLConnection open(String url, String method, long from) {
        try {
            for (int hop = 0; hop < 6; hop++) {
                java.net.HttpURLConnection con = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
                con.setInstanceFollowRedirects(false); con.setConnectTimeout(15000); con.setReadTimeout(30000);
                con.setRequestMethod(method);
                con.setRequestProperty("User-Agent", UA);
                con.setRequestProperty("Accept", "audio/mpeg,audio/*;q=0.9,*/*;q=0.5");
                con.setRequestProperty("Accept-Encoding", "identity");
                if (from > 0) con.setRequestProperty("Range", "bytes=" + from + "-");
                int rc = con.getResponseCode();
                if (rc >= 300 && rc < 400 && con.getHeaderField("Location") != null) {
                    url = new java.net.URL(new java.net.URL(url), con.getHeaderField("Location")).toString(); con.disconnect(); continue;
                }
                if (rc == 200 || rc == 206) return con;
                con.disconnect(); return null;
            }
        } catch (Throwable ignored) {}
        return null;
    }

    static long head(String url) {
        java.net.HttpURLConnection con = open(url, "HEAD", 0);
        if (con == null) return -1;
        long n = -1;
        try { String cl = con.getHeaderField("Content-Length"); if (cl != null) n = Long.parseLong(cl.trim()); } catch (Throwable ignored) {}
        con.disconnect(); return n;
    }

    /** one file with Range resume; returns true when complete */
    static boolean fetch(String url, File out, final int idx, final int n, final String fname) {
        File part = new File(out.getPath() + ".part");
        long have = part.exists() ? part.length() : 0;
        java.net.HttpURLConnection con = open(url, "GET", have);
        if (con == null && have > 0) { part.delete(); have = 0; con = open(url, "GET", 0); }
        if (con == null) return false;
        try {
            int rc = con.getResponseCode();
            boolean append = rc == 206 && have > 0;
            if (!append) { jobDone -= have; have = 0; }
            long len = -1; try { String cl = con.getHeaderField("Content-Length"); if (cl != null) len = Long.parseLong(cl.trim()); } catch (Throwable ignored) {}
            java.io.InputStream in = new java.io.BufferedInputStream(con.getInputStream());
            java.io.OutputStream os = new java.io.FileOutputStream(part, append);
            byte[] buf = new byte[65536]; int k; long got = 0, last = 0;
            try {
                while ((k = in.read(buf)) > 0) {
                    if (cancel) break;
                    os.write(buf, 0, k); got += k; jobDone += k;
                    long now = System.currentTimeMillis();
                    if (now - last > 500) { last = now; js("window.onDDl&&onDDl(1," + idx + "," + n + "," + jobDone + "," + jobTotal + "," + q(fname) + ")"); }
                }
            } finally { try { os.close(); } catch (Throwable ignored) {} try { in.close(); } catch (Throwable ignored) {} con.disconnect(); }
            if (cancel) return false;
            if (len > 0 && got < len) return false;           // cut off → keep .part for resume
            if (have + got < 10000) { part.delete(); return false; }
            if (!audio(part)) { part.delete(); return false; }   // HTML error page etc.
            out.delete();
            return part.renameTo(out);
        } catch (Throwable t) { try { con.disconnect(); } catch (Throwable ignored) {} return false; }
    }

    /** mp3 (ID3 / MPEG frame sync), mp4/m4a (ftyp), ogg, wav — anything that is not markup */
    static boolean audio(File f) {
        byte[] b = new byte[12]; int n = 0;
        try (java.io.FileInputStream in = new java.io.FileInputStream(f)) { n = in.read(b); } catch (Throwable t) { return false; }
        return sniff(b, n);
    }

    static boolean sniff(byte[] b, int n) {
        if (n < 4) return false;
        if (b[0] == 'I' && b[1] == 'D' && b[2] == '3') return true;
        if ((b[0] & 0xFF) == 0xFF && (b[1] & 0xE0) == 0xE0) return true;
        if (n >= 8 && b[4] == 'f' && b[5] == 't' && b[6] == 'y' && b[7] == 'p') return true;
        if (b[0] == 'O' && b[1] == 'g' && b[2] == 'g' && b[3] == 'S') return true;
        if (b[0] == 'R' && b[1] == 'I' && b[2] == 'F' && b[3] == 'F') return true;
        int i = 0; while (i < n && (b[i] == ' ' || b[i] == '\n' || b[i] == '\r' || b[i] == '\t' || (b[i] & 0xFF) == 0xEF || (b[i] & 0xFF) == 0xBB || (b[i] & 0xFF) == 0xBF)) i++;
        return i < n && b[i] != '<' && b[i] != '{';
    }

    static boolean done(File f) { return f.exists() && f.length() > 10000; }

    /** json = [[fname,url,title],…] */
    public static void download(final Context ctx, final String json) {
        if (busy) { js("window.onDDl&&onDDl(-5,0,0,0,0,'')"); return; }
        busy = true; cancel = false;
        final Context c = ctx.getApplicationContext();
        new Thread(new Runnable() { public void run() {
            android.os.PowerManager.WakeLock wl = null; android.net.wifi.WifiManager.WifiLock wf = null;
            int fails = 0;
            try {
                try { wl = ((android.os.PowerManager) c.getSystemService(Context.POWER_SERVICE)).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "zad:ddl"); wl.acquire(3 * 3600 * 1000L); } catch (Throwable ignored) {}
                try { wf = ((android.net.wifi.WifiManager) c.getSystemService(Context.WIFI_SERVICE)).createWifiLock(3, "zad:ddl"); wf.acquire(); } catch (Throwable ignored) {}
                JSONArray a = new JSONArray(json); File d = dir(c);
                java.util.List<String[]> todo = new java.util.ArrayList<>();
                for (int i = 0; i < a.length(); i++) {
                    JSONArray x = a.getJSONArray(i); String f = x.getString(0);
                    if (!safe(f) || done(new File(d, f))) continue;
                    todo.add(new String[]{ f, x.getString(1), x.optString(2, ""), String.valueOf(x.optLong(3, 0)) });
                }
                int n = todo.size(); jobN = n; jobI = 0; jobDone = 0; jobTotal = 0; jobCur = "";
                // total size (HEAD) for progress + free-space check
                long total = 0, partial = 0;
                int hi = 0;
                for (String[] t : todo) {
                    if (cancel) break;
                    long sz = Long.parseLong(t[3]);
                    if (sz <= 0) { js("window.onDDl&&onDDl(0," + hi + "," + n + ",0,0,'')"); sz = head(t[1]); }
                    hi++;
                    if (sz > 0) total += sz;
                    File p = new File(d, t[0] + ".part"); if (p.exists()) partial += p.length();
                }
                jobTotal = total; jobDone = partial;
                long free = d.getUsableSpace();
                if (!cancel && total - partial > free - 200L * 1024 * 1024) { js("window.onDDl&&onDDl(-6,0," + n + ",0," + (total - partial) + ",'')"); return; }
                for (int i = 0; i < n && !cancel; i++) {
                    String[] t = todo.get(i); jobI = i; jobCur = t[0];
                    js("window.onDDl&&onDDl(1," + i + "," + n + "," + jobDone + "," + jobTotal + "," + q(t[0]) + ")");
                    File out = new File(d, t[0]);
                    boolean ok = fetch(t[1], out, i, n, t[0]);
                    for (int r = 0; r < 4 && !ok && !cancel; r++) { try { Thread.sleep(2000L * (r + 1)); } catch (Throwable ignored) {} ok = fetch(t[1], out, i, n, t[0]); }
                    if (cancel) break;
                    if (ok) js("window.onDDl&&onDDl(2," + (i + 1) + "," + n + "," + jobDone + "," + jobTotal + "," + q(t[0]) + ")");
                    else { fails++; js("window.onDDl&&onDDl(-1," + (i + 1) + "," + n + "," + jobDone + "," + jobTotal + "," + q(t[0]) + ")"); }
                }
                if (cancel) js("window.onDDl&&onDDl(-4,0,0,0,0,'')");
            } catch (Throwable t) {
                fails++;
            } finally {
                try { if (wl != null && wl.isHeld()) wl.release(); } catch (Throwable ignored) {}
                try { if (wf != null && wf.isHeld()) wf.release(); } catch (Throwable ignored) {}
                busy = false; jobCur = "";
                js("window.onDDl&&onDDl(-3," + fails + ",0,0,0,'')");
            }
        } }).start();
    }

    /** sizes of the given files (HEAD, 4 parallel) → onDDlSz({fname:bytes}) */
    public static void size(Context ctx, final String json) {
        if (sizing) return;
        sizing = true;
        new Thread(new Runnable() { public void run() {
            final JSONObject res = new JSONObject();
            java.util.concurrent.ExecutorService ex = java.util.concurrent.Executors.newFixedThreadPool(4);
            try {
                JSONArray a = new JSONArray(json);
                java.util.List<java.util.concurrent.Future<?>> fu = new java.util.ArrayList<>();
                for (int i = 0; i < a.length(); i++) {
                    final JSONArray x = a.getJSONArray(i);
                    fu.add(ex.submit(new Runnable() { public void run() {
                        try { long n = head(x.getString(1)); if (n > 0) synchronized (res) { res.put(x.getString(0), n); } } catch (Throwable ignored) {}
                    } }));
                }
                for (java.util.concurrent.Future<?> f : fu) { try { f.get(); } catch (Throwable ignored) {} }
            } catch (Throwable ignored) {
            } finally { ex.shutdownNow(); sizing = false; js("window.onDDlSz&&onDDlSz(" + q(res.toString()) + ")"); }
        } }).start();
    }

    public static void cancel() { cancel = true; }

    public static String list(Context c) {
        try {
            JSONObject o = new JSONObject(), f = new JSONObject(); long bytes = 0;
            File d = dir(c); File[] fs = d.listFiles();
            if (fs != null) for (File x : fs) { if (x.getName().endsWith(".mp3") && done(x)) { f.put(x.getName(), x.length()); bytes += x.length(); } }
            o.put("busy", busy); o.put("dir", d.getAbsolutePath()); o.put("files", f); o.put("bytes", bytes);
            if (busy) { o.put("i", jobI); o.put("n", jobN); o.put("cur", jobCur); o.put("done", jobDone); o.put("total", jobTotal); }
            return o.toString();
        } catch (Throwable t) { return "{}"; }
    }

    public static void delete(Context c, String fname) {
        try {
            File[] fs = dir(c).listFiles(); if (fs == null) return;
            for (File x : fs) {
                String n = x.getName();
                if ("*".equals(fname) ? !(busy && (n.equals(jobCur) || n.equals(jobCur + ".part"))) : (safe(fname) && !(busy && fname.equals(jobCur)) && (n.equals(fname) || n.equals(fname + ".part")))) x.delete();
            }
        } catch (Throwable ignored) {}
    }
}
