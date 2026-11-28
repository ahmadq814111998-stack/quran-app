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

    static String get(String u) throws IOException {
        HttpURLConnection con = (HttpURLConnection) new URL(u + "?t=" + System.currentTimeMillis()).openConnection();
        con.setConnectTimeout(10000); con.setReadTimeout(15000);
        con.setUseCaches(false);
        try {
            InputStream in = con.getInputStream();
            ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[4096]; int n;
            while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
            in.close();
            return b.toString("UTF-8");
        } finally { con.disconnect(); }
    }

    /** Blocking; call from a background thread. */
    public static void check(Context c) {
        state = "checking";
        try {
            JSONObject o = new JSONObject(get(VERSION_URL));
            latestCode = o.getInt("versionCode");
            latestName = o.optString("versionName", "");
            notes = o.optString("notes", "");
            apkUrl = o.getString("apk");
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
            HttpURLConnection con = (HttpURLConnection) new URL(apkUrl + "?t=" + System.currentTimeMillis()).openConnection();
            con.setConnectTimeout(15000); con.setReadTimeout(30000);
            long total = con.getContentLength(), got = 0;
            InputStream in = new BufferedInputStream(con.getInputStream());
            OutputStream out = new FileOutputStream(f);
            byte[] buf = new byte[65536]; int n;
            while ((n = in.read(buf)) > 0) { out.write(buf, 0, n); got += n; if (total > 0) progress = (int) (got * 100 / total); }
            out.close(); in.close();
            con.disconnect();
            state = "installing";
            PackageInstaller pi = c.getPackageManager().getPackageInstaller();
            PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
            sp.setAppPackageName(c.getPackageName());
            int id = pi.createSession(sp);
            PackageInstaller.Session s = pi.openSession(id);
            InputStream fin = new FileInputStream(f);
            OutputStream sout = s.openWrite("zad.apk", 0, f.length());
            while ((n = fin.read(buf)) > 0) sout.write(buf, 0, n);
            s.fsync(sout);
            sout.close(); fin.close();
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? 0x02000000 /* FLAG_MUTABLE */ : 0);
            PendingIntent pend = PendingIntent.getBroadcast(c, 7, new Intent(c, InstallReceiver.class), flags);
            s.commit(pend.getIntentSender());
            s.close();
        } catch (Exception e) {
            state = "error"; err = String.valueOf(e.getMessage());
        }
    }

    // ---------- called from the JS bridge (Bridge.smali) ----------
    public static void checkAsync(final Context c, boolean force) {
        schedule(c);
        long last = p(c).getLong("updCheck", 0);
        if (!force && "available".equals(state)) return;
        if (!force && System.currentTimeMillis() - last < 30 * 60 * 1000L && !"".equals(state) && !"error".equals(state)) return;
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

    /** Background check every ~12 h → notification when a new version exists. */
    public static void schedule(Context c) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            Intent i = new Intent(c, UpdReceiver.class).setAction("com.zad.app.UPDCHECK");
            PendingIntent pi = PendingIntent.getBroadcast(c, 77, i, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000 /* FLAG_IMMUTABLE */);
            am.setInexactRepeating(AlarmManager.RTC, System.currentTimeMillis() + AlarmManager.INTERVAL_HOUR, AlarmManager.INTERVAL_HALF_DAY, pi);
        } catch (Exception ignored) {}
    }
}
