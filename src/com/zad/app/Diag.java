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
            o.put("dDir", DDl.dir(c).getAbsolutePath());
            o.put("free", DDl.dir(c).getUsableSpace());
        } catch (Throwable t) { try { o.put("err", String.valueOf(t)); } catch (Throwable ignored) {} }
        return o.toString();
    }

    /** json [[id,url],…] → GET the first 4 KB of each (redirects followed) → onDProbe({id:"ok|<ms>|<bytes>|<type>" or "html|…" or "err|…"}) */
    public static void probe(Context ctx, final String json) {
        new Thread(new Runnable() { public void run() {
            final JSONObject res = new JSONObject();
            try {
                JSONArray a = new JSONArray(json);
                for (int i = 0; i < a.length(); i++) {
                    JSONArray x = a.getJSONArray(i); String id = x.getString(0), url = x.getString(1);
                    long t0 = System.currentTimeMillis(); String r;
                    java.net.HttpURLConnection con = DDl.open(url, "GET", 0);
                    if (con == null) r = "err|" + (System.currentTimeMillis() - t0) + "|no response";
                    else {
                        try {
                            String ct = con.getContentType(); long len = -1;
                            try { String cl = con.getHeaderField("Content-Length"); if (cl != null) len = Long.parseLong(cl.trim()); } catch (Throwable ignored) {}
                            java.io.InputStream in = con.getInputStream(); byte[] b = new byte[4096]; int got = 0, k;
                            while (got < b.length && (k = in.read(b, got, b.length - got)) > 0) got += k;
                            in.close();
                            r = (DDl.sniff(b, got) ? "ok" : "html") + "|" + (System.currentTimeMillis() - t0) + "|" + len + "|" + ct;
                        } catch (Throwable t) { r = "err|" + (System.currentTimeMillis() - t0) + "|" + t.getClass().getSimpleName(); }
                        finally { con.disconnect(); }
                    }
                    synchronized (res) { res.put(id, r); }
                }
            } catch (Throwable ignored) {}
            AudioService.js("window.onDProbe&&onDProbe(" + JSONObject.quote(res.toString()) + ")");
        } }).start();
    }
}
