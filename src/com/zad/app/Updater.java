package com.zad.app;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import org.json.JSONObject;

import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;

/** In-app updates (same design as Mane3): version.json in the public repo quran-app/updates. */
public class Updater {
    public static final String VERSION_URL = "https://raw.githubusercontent.com/ahmadq814111998-stack/quran-app/main/updates/version.json";
    public static volatile String state = "";      // "", checking, latest, available, downloading, installing, error
    public static volatile String latestName = "";
    public static volatile String notes = "";
    public static volatile String err = "";
    public static volatile int progress = 0;
    static volatile String apkUrl = null;
    static volatile int latestCode = 0;

    static android.content.SharedPreferences p(Context c) { return c.getSharedPreferences("upd", 0); }

    public static int myCode(Context c) {
        try { return c.getPackageManager().getPackageInfo(c.getPackageName(), 0).versionCode; } catch (Exception e) { return 0; }
    }

    public static String myName(Context c) {
        try { return c.getPackageManager().getPackageInfo(c.getPackageName(), 0).versionName; } catch (Exception e) { return "?"; }
    }

    /** GitHub contents API (not behind raw.githubusercontent's 5-min CDN cache). */
    static final String API = "https://api.github.com/repos/ahmadq814111998-stack/quran-app/contents/";

    static HttpURLConnection open(String u, boolean api) throws IOException {
        HttpURLConnection con = (HttpURLConnection) new URL(u + (u.contains("?") ? "&" : "?") + "t=" + System.currentTimeMillis()).openConnection();
        con.setConnectTimeout(15000); con.setReadTimeout(30000); con.setUseCaches(false);
        con.setRequestProperty("User-Agent", "Zad-app");
        con.setRequestProperty("Cache-Control", "no-cache");
        if (api) con.setRequestProperty("Accept", "application/vnd.github.raw");
        return con;
    }

    static String get(String u) throws IOException { return get(u, false); }

    static String get(String u, boolean api) throws IOException {
        HttpURLConnection con = open(u, api);
        try {
            InputStream in = con.getInputStream();
            ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[4096]; int n;
            while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
            in.close();
            return b.toString("UTF-8");
        } finally { con.disconnect(); }
    }


    /** version.json through the API with ETag: an unchanged answer (304) doesn't use up GitHub's 60-per-hour limit. */
    static String apiVersion(Context c, String path) throws IOException {
        android.content.SharedPreferences sp = p(c);
        HttpURLConnection con = open(API + path, true);
        String et = sp.getString("etag", ""), cached = sp.getString("etagBody", "");
        if (et.length() > 0 && cached.length() > 0) con.setRequestProperty("If-None-Match", et);
        try {
            int code = con.getResponseCode();
            if (code == 304 && cached.length() > 0) return cached;
            if (code != 200) throw new IOException("HTTP " + code);
            InputStream in = con.getInputStream();
            ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[4096]; int n;
            while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
            in.close();
            String body = b.toString("UTF-8"), e = con.getHeaderField("ETag");
            if (e != null) sp.edit().putString("etag", e).putString("etagBody", body).apply();
            return body;
        } finally { con.disconnect(); }
    }

    static volatile String[] mirrors = new String[0];
    static void readMirrors(JSONObject o) {
        org.json.JSONArray a = o.optJSONArray("mirrors");
        String[] m = new String[a == null ? 0 : a.length()];
        for (int i = 0; i < m.length; i++) m[i] = a.optString(i, "");
        mirrors = m;
    }

    /** Blocking; call from a background thread. */
    public static void check(Context c) {
        state = "checking";
        try {
            JSONObject o = null;
            try { o = new JSONObject(apiVersion(c, "updates/version.json")); } catch (Exception ignored) {}
            try { JSONObject r = new JSONObject(get(VERSION_URL)); if (o == null || r.optInt("versionCode") > o.optInt("versionCode")) o = r; } catch (Exception e) { if (o == null) throw e; }
            latestCode = o.getInt("versionCode");
            latestName = o.optString("versionName", "");
            notes = o.optString("notes", "");
            apkUrl = o.getString("apk");
            readMirrors(o);
            state = latestCode > myCode(c) ? "available" : "latest";
            p(c).edit().putLong("updCheck", System.currentTimeMillis()).apply();
        } catch (Exception e) { state = "error"; err = String.valueOf(e.getMessage()); }
    }

    public static boolean canInstall(Context c) {
        return Build.VERSION.SDK_INT < 26 || c.getPackageManager().canRequestPackageInstalls();
    }

    public static void askInstallPermission(Context c) {
        try {
            c.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + c.getPackageName())).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        } catch (Exception ignored) {}
    }

    /** Blocking: download then hand the APK to the system installer. */
    public static void downloadAndInstall(Context c) {
        if (apkUrl == null) { check(c); if (!"available".equals(state)) return; }
        File f = new File(c.getCacheDir(), "update.apk");
        try {
            state = "downloading"; progress = 0;
            byte[] buf = new byte[65536]; int n;
            // 1) the commit-pinned link in version.json (never stale), 2) other mirrors, 3) the API; keep the file only if it really is the new version.
            // GitHub can lag a minute after a release, so try again up to 3 rounds before giving up.
            java.util.ArrayList<String[]> srcs = new java.util.ArrayList<String[]>();
            srcs.add(new String[] { apkUrl, "0" });
            for (String m : mirrors) if (m.length() > 0) srcs.add(new String[] { m, "0" });
            srcs.add(new String[] { API + "updates/Zad.apk", "1" });
            boolean ok = false;
            for (int round = 0; round < 3 && !ok; round++) {
            if (round > 0) { err = "GitHub متأخر شوي — أعيد المحاولة…"; progress = 0; try { Thread.sleep(20000); } catch (InterruptedException ignored) {} }
            for (String[] src : srcs) {
                try {
                    HttpURLConnection con = open(src[0], "1".equals(src[1]));
                    if (con.getResponseCode() != 200) { con.disconnect(); continue; }
                    long total = con.getContentLength(), got = 0;
                    try (InputStream in = new BufferedInputStream(con.getInputStream()); OutputStream out = new FileOutputStream(f)) {
                        while ((n = in.read(buf)) > 0) { out.write(buf, 0, n); got += n; if (total > 0) progress = (int) (got * 100 / total); }
                    } finally { con.disconnect(); }
                    android.content.pm.PackageInfo pk = c.getPackageManager().getPackageArchiveInfo(f.getPath(), 0);
                    if (pk != null && pk.versionCode > myCode(c)) { ok = true; break; }
                } catch (Exception ignored) {}
            }
            }
            if (!ok) throw new IOException("ما وصل الملف الجديد للحين — جرّب بعد دقائق");
            state = "installing";
            if (p(c).getBoolean("viewInstall", false) && viewInstall(c)) return;   // this phone blocks session self-updates
            PackageInstaller pi = c.getPackageManager().getPackageInstaller();
            PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
            sp.setAppPackageName(c.getPackageName());
            int id = pi.createSession(sp);
            PackageInstaller.Session s = pi.openSession(id);
            try {
            InputStream fin = new FileInputStream(f);
            OutputStream sout = s.openWrite("zad.apk", 0, f.length());
            while ((n = fin.read(buf)) > 0) sout.write(buf, 0, n);
            s.fsync(sout);
            sout.close(); fin.close();
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? 0x02000000 /* FLAG_MUTABLE */ : 0);
            PendingIntent pend = PendingIntent.getBroadcast(c, 7, new Intent(c, InstallReceiver.class), flags);
            s.commit(pend.getIntentSender());
            s.close();
            } catch (Exception ex) { try { s.abandon(); } catch (Exception ignored) {} throw ex; }
        } catch (Exception e) {
            state = "error"; err = String.valueOf(e.getMessage());
        }
    }

    /** Fallback: open the downloaded APK in the system installer (Android 17 can block PackageInstaller self-updates). */
    static boolean viewInstall(Context c) {
        try {
            File f = new File(c.getCacheDir(), "update.apk");
            if (!f.exists()) return false;
            Intent i = new Intent(Intent.ACTION_VIEW).setDataAndType(Uri.parse("content://com.zad.app.img/update.apk"), "application/vnd.android.package-archive")
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    .putExtra(Intent.EXTRA_NOT_UNKNOWN_SOURCE, true).putExtra(Intent.EXTRA_RETURN_RESULT, false);
            c.startActivity(i);
            state = "available"; err = "";
            return true;
        } catch (Throwable t) { return false; }
    }

    // ---------- called from the JS bridge (Bridge.smali) ----------
    public static void checkAsync(final Context c, boolean force) {
        schedule(c);
        try { ((android.app.NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE)).cancel(9002); } catch (Throwable ignored) {}
        long last = p(c).getLong("updCheck", 0);
        if (!force && "available".equals(state)) return;
        if (!force && System.currentTimeMillis() - last < 2 * 60 * 1000L && !"".equals(state) && !"error".equals(state)) return;
        new Thread(new Runnable() { public void run() { check(c); } }).start();
    }

    public static void installAsync(final Context c) {
        if (!canInstall(c)) { askInstallPermission(c); return; }
        if ("downloading".equals(state) || "installing".equals(state)) return;
        new Thread(new Runnable() { public void run() { downloadAndInstall(c); } }).start();
    }

    public static String json(Context c) {
        try {
            JSONObject o = new JSONObject();
            o.put("state", state); o.put("name", latestName); o.put("notes", notes); o.put("err", err);
            o.put("progress", progress); o.put("canInstall", canInstall(c)); o.put("my", myName(c));
            return o.toString();
        } catch (Exception e) { return "{}"; }
    }

    /** Background check every ~3 h → notification when a new version exists. */
    public static void schedule(Context c) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            Intent i = new Intent(c, UpdReceiver.class).setAction("com.zad.app.UPDCHECK");
            PendingIntent old = PendingIntent.getBroadcast(c, 77, i, PendingIntent.FLAG_NO_CREATE | 0x04000000);
            if (old != null) { am.cancel(old); old.cancel(); }   // the old 12-h alarm
            if (PendingIntent.getBroadcast(c, 78, i, PendingIntent.FLAG_NO_CREATE | 0x04000000) != null) return;   // already armed — don't push the next check back
            PendingIntent pi = PendingIntent.getBroadcast(c, 78, i, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000 /* FLAG_IMMUTABLE */);
            am.setInexactRepeating(AlarmManager.RTC, System.currentTimeMillis() + AlarmManager.INTERVAL_HOUR, 3 * AlarmManager.INTERVAL_HOUR, pi);
        } catch (Exception ignored) {}
    }
}
