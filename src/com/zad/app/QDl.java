package com.zad.app;

import android.content.Context;
import org.json.JSONObject;
import java.io.File;

/** Offline Quran audio: downloads everyayah per-ayah mp3 into filesDir/q/<reciter>/SSSAAA.mp3.
 *  AudioService.url() plays the local file when it exists. Progress → JS onQDl(s,done,total) / onQDl(s,-2) done / onQDl(s,-1) error / onQDl(0,-3) queue finished. */
public class QDl {
    static volatile boolean busy, cancel;
    static volatile int allN, allDone, curS; // whole job progress (shown again when the sheet is reopened)

    static File dir(Context c, String rec) { File d = new File(new File(c.getFilesDir(), "q"), rec); d.mkdirs(); return d; }
    public static String local(Context c, String rec, int s, int a) {
        File f = new File(new File(new File(c.getFilesDir(), "q"), rec), String.format(java.util.Locale.US, "%03d%03d.mp3", s, a));
        return f.exists() && f.length() > 1000 ? f.getAbsolutePath() : null;
    }

    static final String[] MIRRORS = { "https://everyayah.com/data/", "https://mirrors.quranicaudio.com/everyayah/", "https://www.everyayah.com/data/" };
    static volatile int good = 0; // index of the mirror that worked last

    /** GET with a browser User-Agent and manual redirects (also https→http), → out. */
    static boolean fetch(String url, File out) {
        try {
            java.net.HttpURLConnection con = null;
            for (int hop = 0; hop < 5; hop++) {
                con = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
                con.setInstanceFollowRedirects(false); con.setConnectTimeout(12000); con.setReadTimeout(25000);
                con.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36");
                con.setRequestProperty("Accept", "audio/mpeg,audio/*;q=0.9,*/*;q=0.5");
                int rc = con.getResponseCode();
                if (rc >= 300 && rc < 400 && con.getHeaderField("Location") != null) {
                    url = new java.net.URL(new java.net.URL(url), con.getHeaderField("Location")).toString(); con.disconnect(); continue;
                }
                if (rc != 200) { con.disconnect(); return false; }
                break;
            }
            File tmp = new File(out.getPath() + ".part");
            java.io.InputStream in = new java.io.BufferedInputStream(con.getInputStream());
            java.io.OutputStream os = new java.io.FileOutputStream(tmp);
            byte[] buf = new byte[32768]; int n; long got = 0;
            while ((n = in.read(buf)) > 0) { if (cancel) break; os.write(buf, 0, n); got += n; }
            os.close(); in.close(); con.disconnect();
            if (cancel || got < 1000) { tmp.delete(); return false; }
            return tmp.renameTo(out);
        } catch (Throwable t) { return false; }
    }

    /** try the last good mirror first, then the others */
    static boolean get(String rec, String nm, File f) {
        for (int k = 0; k < MIRRORS.length && !cancel; k++) {
            int m = (good + k) % MIRRORS.length;
            if (fetch(MIRRORS[m] + rec + "/" + nm, f)) { good = m; return true; }
        }
        return false;
    }

    /** spec = "18:110,36:83" (surah:ayahCount, …). 4 parallel downloads, progress after every ayah. */
    public static void download(final Context c, final String rec, final String spec) {
        if (busy) { AudioService.js("window.onQDl&&onQDl(0,-5,0)"); return; }
        busy = true; cancel = false;
        new Thread(new Runnable() { public void run() {
            java.util.concurrent.ExecutorService ex = java.util.concurrent.Executors.newFixedThreadPool(4);
            try {
                final File d = dir(c, rec);
                File b = new File(d, "001001.mp3"); if (!b.exists()) get(rec, "001001.mp3", b);
                int totalFails = 0, totalDone = 0;
                allN = 0; allDone = 0;
                for (String part : spec.split(",")) allN += Integer.parseInt(part.split(":")[1].trim());
                for (String part : spec.split(",")) {
                    if (cancel) break;
                    String[] x = part.split(":"); final int s = Integer.parseInt(x[0].trim()), n = Integer.parseInt(x[1].trim());
                    curS = s;
                    final java.util.concurrent.atomic.AtomicInteger done = new java.util.concurrent.atomic.AtomicInteger(), fails = new java.util.concurrent.atomic.AtomicInteger();
                    java.util.List<java.util.concurrent.Future<?>> fu = new java.util.ArrayList<>();
                    for (int a = 1; a <= n; a++) {
                        final int aa = a;
                        fu.add(ex.submit(new Runnable() { public void run() {
                            if (cancel) return;
                            String nm = String.format(java.util.Locale.US, "%03d%03d.mp3", s, aa);
                            File f = new File(d, nm);
                            if (!(f.exists() && f.length() > 1000)) { if (!get(rec, nm, f) && !get(rec, nm, f)) fails.incrementAndGet(); }
                            int dn = done.incrementAndGet(); int all; synchronized (QDl.class) { all = ++allDone; }
                            AudioService.js("window.onQDl&&onQDl(" + s + "," + dn + "," + n + "," + (allN > 0 ? all * 100 / allN : 0) + ")");
                        } }));
                    }
                    for (java.util.concurrent.Future<?> q : fu) { try { q.get(); } catch (Throwable ignored) {} }
                    totalFails += fails.get(); totalDone += n;
                    AudioService.js("window.onQDl&&onQDl(" + s + "," + (cancel ? -4 : fails.get() > 0 ? -1 : -2) + "," + n + ")");
                    if (totalDone >= 6 && totalFails == totalDone) { AudioService.js("window.onQDl&&onQDl(0,-1,0)"); break; } // nothing works → stop early
                }
            } catch (Throwable t) {
                AudioService.js("window.onQDl&&onQDl(0,-1,0)");
            } finally { ex.shutdownNow(); busy = false; AudioService.js("window.onQDl&&onQDl(0,-3,0)"); }
        } }).start();
    }

    public static void cancel() { cancel = true; }

    /** {"busy":bool,"files":{"18":110,…},"bytes":N} for one reciter */
    public static String list(Context c, String rec) {
        try {
            JSONObject o = new JSONObject(), f = new JSONObject(); long bytes = 0;
            File[] fs = dir(c, rec).listFiles();
            if (fs != null) for (File x : fs) {
                String n = x.getName(); if (!n.endsWith(".mp3") || n.length() != 10) continue;
                bytes += x.length();
                String s = String.valueOf(Integer.parseInt(n.substring(0, 3)));
                f.put(s, f.optInt(s, 0) + 1);
            }
            o.put("busy", busy); o.put("files", f); o.put("bytes", bytes);
            if (busy && allN > 0) { o.put("pct", allDone * 100 / allN); o.put("cur", curS); }
            return o.toString();
        } catch (Throwable t) { return "{}"; }
    }

    public static void delete(Context c, String rec, String surah) {
        try {
            int s = Integer.parseInt(surah.trim()); String pre = String.format(java.util.Locale.US, "%03d", s);
            File[] fs = dir(c, rec).listFiles();
            if (fs != null) for (File x : fs) if (x.getName().startsWith(pre) || (s == 0)) x.delete();
        } catch (Throwable ignored) {}
    }
}
