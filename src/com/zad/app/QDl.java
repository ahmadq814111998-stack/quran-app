package com.zad.app;

import android.content.Context;
import org.json.JSONObject;
import java.io.File;

/** Offline Quran audio: downloads everyayah per-ayah mp3 into filesDir/q/<reciter>/SSSAAA.mp3.
 *  AudioService.url() plays the local file when it exists. Progress → JS onQDl(s,done,total) / onQDl(s,-2) done / onQDl(s,-1) error / onQDl(0,-3) queue finished. */
public class QDl {
    static volatile boolean busy, cancel;

    static File dir(Context c, String rec) { File d = new File(new File(c.getFilesDir(), "q"), rec); d.mkdirs(); return d; }
    public static String local(Context c, String rec, int s, int a) {
        File f = new File(new File(new File(c.getFilesDir(), "q"), rec), String.format(java.util.Locale.US, "%03d%03d.mp3", s, a));
        return f.exists() && f.length() > 1000 ? f.getAbsolutePath() : null;
    }

    static boolean fetch(String url, File out) {
        try {
            java.net.HttpURLConnection con = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            con.setInstanceFollowRedirects(true); con.setConnectTimeout(15000); con.setReadTimeout(30000);
            if (con.getResponseCode() != 200) { con.disconnect(); return false; }
            File tmp = new File(out.getPath() + ".part");
            java.io.InputStream in = new java.io.BufferedInputStream(con.getInputStream());
            java.io.OutputStream os = new java.io.FileOutputStream(tmp);
            byte[] buf = new byte[32768]; int n; long got = 0;
            while ((n = in.read(buf)) > 0) { os.write(buf, 0, n); got += n; }
            os.close(); in.close(); con.disconnect();
            if (got < 1000) { tmp.delete(); return false; }
            return tmp.renameTo(out);
        } catch (Throwable t) { return false; }
    }

    /** spec = "18:110,36:83" (surah:ayahCount, …) */
    public static void download(final Context c, final String rec, final String spec) {
        if (busy) return;
        busy = true; cancel = false;
        new Thread(new Runnable() { public void run() {
            try {
                File d = dir(c, rec);
                String base = "https://everyayah.com/data/" + rec + "/";
                File b = new File(d, "001001.mp3"); if (!b.exists()) fetch(base + "001001.mp3", b);
                for (String part : spec.split(",")) {
                    if (cancel) break;
                    String[] x = part.split(":"); int s = Integer.parseInt(x[0].trim()), n = Integer.parseInt(x[1].trim());
                    int fails = 0;
                    for (int a = 1; a <= n && !cancel; a++) {
                        String nm = String.format(java.util.Locale.US, "%03d%03d.mp3", s, a);
                        File f = new File(d, nm);
                        if (!(f.exists() && f.length() > 1000)) {
                            boolean ok = fetch(base + nm, f);
                            if (!ok) ok = fetch(base + nm, f);
                            if (!ok) fails++;
                        }
                        if (a % 3 == 0 || a == n) AudioService.js("window.onQDl&&onQDl(" + s + "," + a + "," + n + ")");
                    }
                    AudioService.js("window.onQDl&&onQDl(" + s + "," + (cancel ? -4 : fails > 0 ? -1 : -2) + "," + n + ")");
                }
            } catch (Throwable t) {
                AudioService.js("window.onQDl&&onQDl(0,-1,0)");
            } finally { busy = false; AudioService.js("window.onQDl&&onQDl(0,-3,0)"); }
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
