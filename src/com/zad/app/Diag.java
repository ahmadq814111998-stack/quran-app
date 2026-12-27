package com.zad.app;

import android.app.AlarmManager;
import android.app.NotificationManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import org.json.JSONArray;
import org.json.JSONObject;

/** «🩺 فحص التطبيق» (v2.53): on-device checks the developer can't run from the cloud. */
public class Diag {
    public static String info(Context c) {
        JSONObject o = new JSONObject();
        try {
            o.put("sdk", Build.VERSION.SDK_INT); o.put("model", Build.MANUFACTURER + " " + Build.MODEL);
            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            try { o.put("notif", nm.areNotificationsEnabled()); } catch (Throwable t) { o.put("notif", true); }
            try {
                if (Build.VERSION.SDK_INT >= 26) {
                    android.app.NotificationChannel ch = nm.getNotificationChannel("prayer");
                    o.put("chPrayer", ch == null ? -1 : ch.getImportance());
                }
            } catch (Throwable ignored) {}
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            boolean exact = true;
            if (Build.VERSION.SDK_INT >= 31) { try { exact = (Boolean) AlarmManager.class.getMethod("canScheduleExactAlarms").invoke(am); } catch (Throwable ignored) {} }
            o.put("exact", exact);
            boolean fsi = true;
            if (Build.VERSION.SDK_INT >= 34) { try { fsi = (Boolean) NotificationManager.class.getMethod("canUseFullScreenIntent").invoke(nm); } catch (Throwable ignored) {} }
            o.put("fsi", fsi);
            o.put("bat", Adhan.batOk(c));
            SharedPreferences sp = c.getSharedPreferences("zad", 0);
            JSONArray a = new JSONArray(sp.getString("rem", "[]"));
            long now = System.currentTimeMillis(), last = sp.getLong("last", 0), next = 0, maxAd = 0; int n = 0, nad = 0; String nextT = "";
            for (int k = 0; k < a.length(); k++) {
                JSONObject x = a.getJSONObject(k); String kd = x.optString("kind"); long t = x.optLong("t");
                if (!"adhan".equals(kd) && !"prayer".equals(kd) && !"note".equals(kd)) continue;
                n++;
                if ("adhan".equals(kd) || "prayer".equals(kd)) { nad++; maxAd = Math.max(maxAd, t); }
                if (t > Math.max(last, now) && (next == 0 || t < next)) { next = t; nextT = x.optString("title"); }
            }
            o.put("rem", n); o.put("remAdhan", nad); o.put("next", next); o.put("nextTitle", nextT); o.put("maxAdhan", maxAd);
            o.put("last", last); o.put("now", now);
            try { o.put("fired", new JSONArray(sp.getString("fired", "[]")).length()); } catch (Throwable ignored) {}
            try {
                if (Build.VERSION.SDK_INT >= 21) { AlarmManager.AlarmClockInfo ac = am.getNextAlarmClock(); o.put("sysAlarm", ac == null ? 0 : ac.getTriggerTime()); }
            } catch (Throwable ignored) {}
            more(c, o);
            o.put("dDir", DDl.dir(c).getAbsolutePath());
            o.put("free", DDl.dir(c).getUsableSpace());
        } catch (Throwable t) { try { o.put("err", String.valueOf(t)); } catch (Throwable ignored) {} }
        return o.toString();
    }

    /** v2.68 extra checks: DnD, background restriction, power save, network/data saver, permissions, adhan files, volumes, version. */
    static void more(Context c, JSONObject o) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        try { if (Build.VERSION.SDK_INT >= 23) o.put("dnd", nm.getCurrentInterruptionFilter()); } catch (Throwable ignored) {}
        try { if (Build.VERSION.SDK_INT >= 28) o.put("dndAlarm", (nm.getNotificationPolicy().priorityCategories & 32) != 0); } catch (Throwable ignored) {}   // PRIORITY_CATEGORY_ALARMS
        try { if (Build.VERSION.SDK_INT >= 28) o.put("bgr", ((android.app.ActivityManager) c.getSystemService(Context.ACTIVITY_SERVICE)).isBackgroundRestricted()); } catch (Throwable ignored) {}
        try { o.put("ps", ((android.os.PowerManager) c.getSystemService(Context.POWER_SERVICE)).isPowerSaveMode()); } catch (Throwable ignored) {}
        try {
            android.net.ConnectivityManager cm = (android.net.ConnectivityManager) c.getSystemService(Context.CONNECTIVITY_SERVICE);
            JSONObject n = new JSONObject();
            boolean on = false; String type = "none"; boolean valid = false;
            if (Build.VERSION.SDK_INT >= 23) {
                android.net.Network nw = cm.getActiveNetwork();
                android.net.NetworkCapabilities cap = nw == null ? null : cm.getNetworkCapabilities(nw);
                if (cap != null) {
                    on = cap.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET);
                    valid = cap.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_VALIDATED);
                    type = cap.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI) ? "wifi" : cap.hasTransport(android.net.NetworkCapabilities.TRANSPORT_CELLULAR) ? "cell"
                         : cap.hasTransport(android.net.NetworkCapabilities.TRANSPORT_VPN) ? "vpn" : "other";
                }
            } else { android.net.NetworkInfo ni = cm.getActiveNetworkInfo(); on = ni != null && ni.isConnected(); valid = on; type = on ? "other" : "none"; }
            n.put("on", on).put("type", type).put("valid", valid).put("metered", cm.isActiveNetworkMetered());
            if (Build.VERSION.SDK_INT >= 24) n.put("ds", cm.getRestrictBackgroundStatus());   // 3 = data saver on for this app
            o.put("net", n);
        } catch (Throwable t) { try { o.put("netErr", t.getClass().getSimpleName()); } catch (Throwable ignored) {} }
        try {
            if (Build.VERSION.SDK_INT >= 23) {
                o.put("mic", c.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED);
                o.put("locP", c.checkSelfPermission(android.Manifest.permission.ACCESS_COARSE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED);
            } else { o.put("mic", true); o.put("locP", true); }
        } catch (Throwable ignored) {}
        try {
            android.location.LocationManager lm = (android.location.LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
            o.put("locOn", Build.VERSION.SDK_INT >= 28 ? lm.isLocationEnabled() : (lm.isProviderEnabled("gps") || lm.isProviderEnabled("network")));
        } catch (Throwable ignored) {}
        try { JSONObject a = new JSONObject(Adhan.info(c)); o.put("adN", a.optString("n")); o.put("adF", a.optString("f")); } catch (Throwable ignored) {}
        try { JSONObject v = new JSONObject(Vol.info(c)); java.util.Iterator<String> it = v.keys(); while (it.hasNext()) { String k = it.next(); o.put("v_" + k, v.get(k)); } } catch (Throwable ignored) {}
        try { android.content.pm.PackageInfo pi = c.getPackageManager().getPackageInfo(c.getPackageName(), 0); o.put("vc", pi.versionCode); o.put("vn", pi.versionName); } catch (Throwable ignored) {}
        try { o.put("ringer", ((android.media.AudioManager) c.getSystemService(Context.AUDIO_SERVICE)).getRingerMode()); } catch (Throwable ignored) {}
    }

    /** Settings pages for the «صلّح» buttons. */
    /** video mode: keep the screen on and hide the system bars */
    static void awake(final Context c, final boolean on) {
        if (!(c instanceof android.app.Activity)) return;
        final android.app.Activity a = (android.app.Activity) c;
        a.runOnUiThread(new Runnable() { public void run() { try {
            if (on) a.getWindow().addFlags(128); else a.getWindow().clearFlags(128);   // FLAG_KEEP_SCREEN_ON
            android.view.View v = a.getWindow().getDecorView();
            int f = android.view.View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | android.view.View.SYSTEM_UI_FLAG_FULLSCREEN | android.view.View.SYSTEM_UI_FLAG_HIDE_NAVIGATION;
            v.setSystemUiVisibility(on ? v.getSystemUiVisibility() | f : v.getSystemUiVisibility() & ~f);
        } catch (Throwable ignored) {} } });
    }

    public static void open(Context c, String which) {
        if (which.startsWith("say:")) { Say.start(c, which.substring(4)); return; }
        if (which.startsWith("rakl:")) { try { Rak.mode = Integer.parseInt(which.substring(5)); } catch (Throwable ignored) {} return; }
        if ("sayx".equals(which)) { Say.stop(c); return; }
        if ("ttsdata".equals(which)) { Say.data(c); return; }
        if ("awake1".equals(which) || "awake0".equals(which)) { awake(c, "awake1".equals(which)); return; }
        if ("bksave".equals(which)) { Adhan.backupSave((android.app.Activity) c); return; }
        if ("bkpend".equals(which) || "bkack".equals(which)) { Adhan.backupPending("bkack".equals(which)); return; }
        if ("bkpick".equals(which)) { Adhan.backupPick((android.app.Activity) c); return; }
        String pkg = c.getPackageName(); android.net.Uri u = android.net.Uri.parse("package:" + pkg);
        android.content.Intent i = null;
        try {
            if ("notif".equals(which) || ("channel".equals(which) && Build.VERSION.SDK_INT < 26))
                i = new android.content.Intent("android.settings.APP_NOTIFICATION_SETTINGS").putExtra("android.provider.extra.APP_PACKAGE", pkg).putExtra("app_package", pkg).putExtra("app_uid", c.getApplicationInfo().uid);
            else if ("channel".equals(which))
                i = new android.content.Intent("android.settings.CHANNEL_NOTIFICATION_SETTINGS").putExtra("android.provider.extra.APP_PACKAGE", pkg).putExtra("android.provider.extra.CHANNEL_ID", "prayer");
            else if ("exact".equals(which) && Build.VERSION.SDK_INT >= 31)
                i = new android.content.Intent("android.settings.REQUEST_SCHEDULE_EXACT_ALARM", u);
            else if ("dnd".equals(which))
                i = new android.content.Intent("android.settings.ZEN_MODE_SETTINGS");
            else if ("data".equals(which) && Build.VERSION.SDK_INT >= 24)
                i = new android.content.Intent("android.settings.IGNORE_BACKGROUND_DATA_RESTRICTIONS_SETTINGS", u);
            else if ("loc".equals(which))
                i = new android.content.Intent("android.settings.LOCATION_SOURCE_SETTINGS");
            else if ("wifi".equals(which))
                i = new android.content.Intent("android.settings.WIFI_SETTINGS");
            if (i != null) { c.startActivity(i.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)); return; }
        } catch (Throwable ignored) {}
        try { c.startActivity(new android.content.Intent("android.settings.APPLICATION_DETAILS_SETTINGS", u).addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Throwable ignored) {}
    }

    static final java.util.concurrent.ExecutorService Q = java.util.concurrent.Executors.newSingleThreadExecutor(),   // link scans
                                                      QS = java.util.concurrent.Executors.newSingleThreadExecutor();  // quick source checks

    /** json = [[id,url],…] (tag "src") or {"t":tag,"l":[[id,url],…]}. Jobs run one after another (queued).
     *  One request at a time per host (sites rate-limit), up to 6 hosts in parallel, a failure is retried once.
     *  → progress onDProbeP(done,total,tag) (lists > 12), result onDProbe(json, tag)
     *  values: "ok|<ms>|<bytes>|<type>" | "json|…" | "html|…" | "err|<ms>|<HTTP code or error>" */
    public static void probe(Context ctx, final String json) {
        boolean src = true; try { if (json.trim().startsWith("{")) src = "src".equals(new JSONObject(json).optString("t", "src")); } catch (Throwable ignored) {}
        (src ? QS : Q).execute(new Runnable() { public void run() {
            final JSONObject res = new JSONObject();
            String tag = "src";
            try {
                JSONArray a0;
                if (json.trim().startsWith("{")) { JSONObject o = new JSONObject(json); tag = o.optString("t", "src"); a0 = o.getJSONArray("l"); }
                else a0 = new JSONArray(json);
                final JSONArray a = a0; final String tg = tag;
                final int n = a.length();
                final java.util.LinkedHashMap<String, java.util.ArrayList<Integer>> byHost = new java.util.LinkedHashMap<String, java.util.ArrayList<Integer>>();
                for (int i = 0; i < n; i++) {
                    String h = "?"; try { h = new java.net.URL(a.getJSONArray(i).getString(1)).getHost(); } catch (Throwable ignored) {}
                    String hk = h + "#" + (i % 2);   // two requests at a time per host
                    java.util.ArrayList<Integer> l = byHost.get(hk); if (l == null) { l = new java.util.ArrayList<Integer>(); byHost.put(hk, l); } l.add(i);
                }
                final java.util.concurrent.ConcurrentLinkedQueue<java.util.ArrayList<Integer>> hosts = new java.util.concurrent.ConcurrentLinkedQueue<java.util.ArrayList<Integer>>(byHost.values());
                final java.util.concurrent.atomic.AtomicInteger done = new java.util.concurrent.atomic.AtomicInteger(0);
                final long[] lastP = {0};
                final long deadline = System.currentTimeMillis() + 200000;
                Thread[] w = new Thread[Math.max(1, Math.min(8, byHost.size()))];
                for (int k = 0; k < w.length; k++) {
                    w[k] = new Thread(new Runnable() { public void run() {
                        java.util.ArrayList<Integer> l;
                        while ((l = hosts.poll()) != null) for (int i : l) {
                            String id, url;
                            try { JSONArray x = a.getJSONArray(i); id = x.getString(0); url = x.getString(1); } catch (Throwable t) { done.incrementAndGet(); continue; }
                            if (System.currentTimeMillis() > deadline) { synchronized (res) { try { res.put(id, "err|0|timeout"); } catch (Throwable ignored) {} } done.incrementAndGet(); continue; }
                            String r = one(url);
                            if ((r.startsWith("err") || r.startsWith("html")) && System.currentTimeMillis() < deadline) { try { Thread.sleep(1500); } catch (Throwable ignored) {} String r2 = one(url); if (!r2.startsWith("err")) r = r2; }
                            synchronized (res) { try { res.put(id, r); } catch (Throwable ignored) {} }
                            int d = done.incrementAndGet();
                            if (n > 12) {
                                long now = System.currentTimeMillis();
                                boolean go; synchronized (lastP) { go = now - lastP[0] > 400 || d == n; if (go) lastP[0] = now; }
                                if (go) AudioService.js("window.onDProbeP&&onDProbeP(" + d + "," + n + "," + JSONObject.quote(tg) + ")");
                            }
                        }
                    } });
                    w[k].start();
                }
                for (Thread t : w) try { t.join(); } catch (Throwable ignored) {}
            } catch (Throwable ignored) {}
            String s; synchronized (res) { s = res.toString(); }
            AudioService.js("window.onDProbe&&onDProbe(" + JSONObject.quote(s) + "," + JSONObject.quote(tag) + ")");
        } });
    }

    static String one(String url) {
        long t0 = System.currentTimeMillis();
        java.net.HttpURLConnection con = null;
        try {
            for (int hop = 0; hop < 6; hop++) {
                con = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
                con.setInstanceFollowRedirects(false); con.setConnectTimeout(8000); con.setReadTimeout(10000);
                con.setRequestProperty("User-Agent", DDl.UA);
                con.setRequestProperty("Accept-Encoding", "identity");
                con.setRequestProperty("Range", "bytes=0-4095");
                int rc = con.getResponseCode();
                String loc = con.getHeaderField("Location");
                if (rc >= 300 && rc < 400 && loc != null) { url = new java.net.URL(new java.net.URL(url), loc).toString(); con.disconnect(); con = null; continue; }
                if (rc != 200 && rc != 206) return "err|" + (System.currentTimeMillis() - t0) + "|HTTP " + rc;
                String ct = con.getContentType(); long len = -1;
                try {
                    String cr = con.getHeaderField("Content-Range");
                    if (cr != null && cr.contains("/")) len = Long.parseLong(cr.substring(cr.lastIndexOf('/') + 1).trim());
                    else { String cl = con.getHeaderField("Content-Length"); if (cl != null) len = Long.parseLong(cl.trim()); }
                } catch (Throwable ignored) {}
                java.io.InputStream in = con.getInputStream(); byte[] b = new byte[4096]; int got = 0, k;
                while (got < b.length && (k = in.read(b, got, b.length - got)) > 0) got += k;
                in.close();
                int j = 0; while (j < got && (b[j] == ' ' || b[j] == '\n' || b[j] == '\r' || b[j] == '\t')) j++;
                String kind = j < got && b[j] == '{' ? "json" : DDl.sniff(b, got) ? "ok" : "html";
                return kind + "|" + (System.currentTimeMillis() - t0) + "|" + len + "|" + ct;
            }
            return "err|" + (System.currentTimeMillis() - t0) + "|redirects";
        } catch (Throwable t) { return "err|" + (System.currentTimeMillis() - t0) + "|" + t.getClass().getSimpleName(); }
        finally { try { if (con != null) con.disconnect(); } catch (Throwable ignored) {} }
    }
}
