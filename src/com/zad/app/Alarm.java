package com.zad.app;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Reminder engine. JS builds the list (ZadApp.setReminders → prefs "zad"/"rem"):
 * [{id, t(ms), title, text, kind: "adhan"|"prayer"|"note", fajr:bool, go:"hash"}]
 * One exact alarm for the next item; on fire, every due item is shown and the next one is scheduled.
 */
public class Alarm extends BroadcastReceiver {
    static SharedPreferences p(Context c) { return c.getSharedPreferences("zad", 0); }

    @Override
    public void onReceive(Context c, Intent i) {
        try {
            if ("com.zad.app.REMIND".equals(i.getAction())) {
                SharedPreferences sp = p(c);
                JSONArray a = new JSONArray(sp.getString("rem", "[]"));
                long last = sp.getLong("last", 0), now = System.currentTimeMillis() + 60000;
                for (int k = 0; k < a.length(); k++) {
                    JSONObject o = a.getJSONObject(k);
                    long t = o.getLong("t");
                    if (t > last && t <= now) fire(c, o);
                }
                sp.edit().putLong("last", now).apply();
            }
        } catch (Throwable ignored) {}
        schedule(c);
    }

    static void fire(Context c, JSONObject o) {
        String kind = o.optString("kind", "note");
        if ("adhan".equals(kind) && System.currentTimeMillis() - o.optLong("t") < 10 * 60000L) {
            try { AdhanService.start(c, o.optString("title"), o.optString("text"), o.optBoolean("fajr"), o.optString("go", "pray")); return; }
            catch (Throwable ignored) { kind = "prayer"; }
        }
        notify(c, o.optInt("id"), o.optString("title"), o.optString("text"), "prayer".equals(kind) || "adhan".equals(kind) ? "prayer" : "remind", o.optString("go", ""));
    }

    public static void schedule(Context c) {
        try {
            SharedPreferences sp = p(c);
            JSONArray a = new JSONArray(sp.getString("rem", "[]"));
            long from = Math.max(sp.getLong("last", 0), System.currentTimeMillis()), next = Long.MAX_VALUE;
            for (int k = 0; k < a.length(); k++) {
                long t = a.getJSONObject(k).getLong("t");
                if (t > from && t < next) next = t;
            }
            Intent in = new Intent(c, Alarm.class).setAction("com.zad.app.REMIND");
            PendingIntent pi = PendingIntent.getBroadcast(c, 0, in, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            if (next == Long.MAX_VALUE) { am.cancel(pi); return; }
            try { am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, next, pi); }
            catch (Throwable t) { am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, next, pi); }
        } catch (Throwable ignored) {}
    }

    static PendingIntent openApp(Context c, String go, int code) {
        Intent open = new Intent().setClassName(c.getPackageName(), "com.zad.app.MainActivity")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        if (go != null && !go.isEmpty()) open.putExtra("go", go);
        return PendingIntent.getActivity(c, code, open, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
    }

    static void channels(NotificationManager nm) {
        if (Build.VERSION.SDK_INT < 26) return;
        nm.createNotificationChannel(new NotificationChannel("prayer", "مواقيت الصلاة", NotificationManager.IMPORTANCE_HIGH));
        nm.createNotificationChannel(new NotificationChannel("remind", "تذكير الأدعية والمناسبات", NotificationManager.IMPORTANCE_DEFAULT));
    }

    public static void notify(Context c, int id, String title, String text, String channel, String go) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        channels(nm);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, channel) : new Notification.Builder(c);
        int icon = c.getResources().getIdentifier("ic_stat", "drawable", c.getPackageName());
        b.setSmallIcon(icon).setContentTitle(title).setContentText(text).setStyle(new Notification.BigTextStyle().bigText(text))
         .setAutoCancel(true).setContentIntent(openApp(c, go, 1000 + id));
        if (Build.VERSION.SDK_INT < 26) b.setDefaults(Notification.DEFAULT_ALL);
        nm.notify(id, b.build());
    }
}
