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

    static String key(JSONObject o) { return o.optInt("id") + "|" + o.optLong("t"); }

    /** ZadApp.setReminders: keep «last» monotonic so items already fired (alarm fires everything up to now+60 s) never fire twice */
    public static void setRem(Context c, String json) {
        Vol.recover(c);   // every app open: heal an alarm volume left raised by a killed adhan
        try {
            SharedPreferences sp = p(c);
            // «last» = now (as before: heals a wrong-clock «last» on every app open); double firing is prevented by the «fired» list
            sp.edit().putString("rem", json).putLong("last", System.currentTimeMillis()).putLong("stale", 0).apply();
            schedule(c);
        } catch (Throwable ignored) {}
    }

    /** the app has not been opened for weeks → the adhan list (filled 30 days ahead by JS) is about to run out: ask once to open the app */
    static void staleCheck(Context c, SharedPreferences sp, JSONArray a) {
        try {
            long max = 0, now = System.currentTimeMillis();
            for (int k = 0; k < a.length(); k++) {
                JSONObject o = a.getJSONObject(k); String kd = o.optString("kind");
                if ("adhan".equals(kd) || "prayer".equals(kd)) max = Math.max(max, o.optLong("t"));
            }
            if (max > 0 && max - now < 2 * 86400000L && sp.getLong("stale", 0) != max) {
                sp.edit().putLong("stale", max).apply();
                notify(c, 9990, "🕌 افتح زاد", "افتح التطبيق مرة عشان يحدّث مواقيت الصلاة والأذان للأيام الجاية", "prayer", "pray");
            }
        } catch (Throwable ignored) {}
    }

    @Override
    public void onReceive(Context c, Intent i) {
        try {
            if ("com.zad.app.REMIND".equals(i.getAction())) {
                SharedPreferences sp = p(c);
                JSONArray a = new JSONArray(sp.getString("rem", "[]"));
                long now = System.currentTimeMillis() + 60000, last = sp.getLong("last", 0);
                if (last > now + 60000) last = now - 120000;          // clock was ahead (wrong RTC) → don't stay deaf
                JSONArray fired = new JSONArray(sp.getString("fired", "[]"));
                java.util.HashSet<String> done = new java.util.HashSet<>();
                for (int k = 0; k < fired.length(); k++) done.add(fired.getString(k));
                JSONArray nf = new JSONArray();
                for (int k = Math.max(0, fired.length() - 40); k < fired.length(); k++) nf.put(fired.getString(k));
                for (int k = 0; k < a.length(); k++) {
                    JSONObject o = a.getJSONObject(k);
                    long t = o.getLong("t");
                    if (t > last && t <= now && !done.contains(key(o))) { fire(c, o); nf.put(key(o)); }
                }
                sp.edit().putLong("last", now).putString("fired", nf.toString()).apply();
                staleCheck(c, sp, a);
            } else if (Intent.ACTION_TIME_CHANGED.equals(i.getAction()) || Intent.ACTION_TIMEZONE_CHANGED.equals(i.getAction())) {
                p(c).edit().putLong("last", System.currentTimeMillis()).apply();
            } else if ("com.zad.app.TAS".equals(i.getAction())) {
                int n = p(c).getInt("tas", 0); n = n >= 100 ? 1 : n + 1;
                p(c).edit().putInt("tas", n).apply();
                try {
                    android.os.Vibrator vb = (android.os.Vibrator) c.getSystemService(Context.VIBRATOR_SERVICE);
                    if (vb != null) vb.vibrate(n == 34 || n == 67 || n == 100 ? 250 : 25);
                } catch (Throwable ignored) {}
                Widget.update(c); return;
            } else if ("com.zad.app.TASR".equals(i.getAction())) {
                p(c).edit().putInt("tas", 0).apply(); Widget.update(c); return;
            } else if ("com.zad.app.PRAY".equals(i.getAction())) {
                String pk = i.getStringExtra("pk");
                if (Widget.prayed(c, new JSONArray(p(c).getString("rem", "[]")), pk))
                    android.widget.Toast.makeText(c, "مسجّلة ✅ — تقدر تشيلها من التطبيق", android.widget.Toast.LENGTH_SHORT).show();
                else { done(c, pk, Widget.today()); android.widget.Toast.makeText(c, "✅ تقبّل الله", android.widget.Toast.LENGTH_SHORT).show(); }
                Widget.update(c); return;
            } else if ("com.zad.app.DONE".equals(i.getAction())) {
                done(c, i.getStringExtra("pk"), i.getStringExtra("dk"));
                AdhanService.stop(c);
                int nid = i.getIntExtra("nid", 0);
                if (nid != 0) ((NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE)).cancel(nid);
                android.widget.Toast.makeText(c, "✅ تقبّل الله", android.widget.Toast.LENGTH_SHORT).show();
            }
        } catch (Throwable ignored) {}
        schedule(c);
    }

    /** «صليت ✓» from a notification → prefs "done" (JS merges it into its prayer log via adhanInfo().done). */
    static void done(Context c, String pk, String dk) {
        if (pk == null || dk == null) return;
        try {
            SharedPreferences sp = p(c);
            JSONArray a = new JSONArray(sp.getString("done", "[]")), b = new JSONArray();
            for (int k = Math.max(0, a.length() - 59); k < a.length(); k++) b.put(a.getString(k));
            b.put(pk + "|" + dk + "|" + System.currentTimeMillis()); // unique per tap, so a re-tick after un-ticking in the app is seen
            sp.edit().putString("done", b.toString()).apply();
        } catch (Throwable ignored) {}
    }

    static boolean isDone(Context c, String pk, String dk) {
        try { return Widget.prayed(c, new JSONArray(p(c).getString("rem", "[]")), pk); } catch (Throwable t) { return false; }
    }

    /** every pk prayed on day dk: the app's log (rem item kind "pl" for that dk) or a native «✅ صليت» not yet merged. */
    static boolean allPrayed(Context c, String[] pks, String dk) {
        try {
            JSONArray a = new JSONArray(p(c).getString("rem", "[]")); JSONObject pl = null;
            for (int k = 0; k < a.length(); k++) { JSONObject x = a.getJSONObject(k); if ("pl".equals(x.optString("kind")) && dk.equals(x.optString("dk"))) { pl = x; break; } }
            String v = pl == null ? "" : pl.optString("v"), seen = pl == null ? "," : "," + pl.optString("ns") + ",";
            JSONArray d = new JSONArray(p(c).getString("done", "[]"));
            for (String pk : pks) {
                if (v.contains(pk)) continue;
                boolean ok = false;
                for (int k = 0; k < d.length() && !ok; k++) { String e = d.optString(k); if ((e + "|").startsWith(pk + "|" + dk + "|") && !seen.contains("," + e + ",")) ok = true; }
                if (!ok) return false;
            }
            return true;
        } catch (Throwable t) { return false; }
    }

    static PendingIntent doneIntent(Context c, String pk, String dk, int nid) {
        Intent in = new Intent(c, Alarm.class).setAction("com.zad.app.DONE").putExtra("pk", pk).putExtra("dk", dk).putExtra("nid", nid);
        return PendingIntent.getBroadcast(c, 5000 + nid, in, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
    }

    /** ringing, phone call or internet call (WhatsApp…). AudioManager mode needs no permission. */
    static boolean inCall(Context c) {
        try {
            int m = ((android.media.AudioManager) c.getSystemService(Context.AUDIO_SERVICE)).getMode();
            return m == 1 /* RINGTONE */ || m == 2 /* IN_CALL */ || m == 3 /* IN_COMMUNICATION */;
        } catch (Throwable t) { return false; }
    }

    static void fire(Context c, JSONObject o) {
        String kind = o.optString("kind", "note");
        if (!"adhan".equals(kind) && !"prayer".equals(kind) && !"note".equals(kind)) return; // widget-only items (time/wd/pl/tick)
        String chk = o.optString("chk", "");
        if (!chk.isEmpty() && allPrayed(c, chk.split(","), o.optString("cdk", ""))) return;   // «تصير قضاء» reminder: already prayed
        String text = o.optString("text");
        if ("adhan".equals(kind) && o.optBoolean("cq", true) && inCall(c)) {          // in a call → quiet notification + vibration
            kind = "prayer"; text = text + "، الأذان بدون صوت لأنك بمكالمة";
            try { ((android.os.Vibrator) c.getSystemService(Context.VIBRATOR_SERVICE)).vibrate(new long[]{0, 500, 300, 500}, -1,
                    new android.media.AudioAttributes.Builder().setUsage(android.media.AudioAttributes.USAGE_ALARM).build()); // without a usage Android 10+ ignores background vibration
            } catch (Throwable ignored) {}
        }
        if ("adhan".equals(kind) && System.currentTimeMillis() - o.optLong("t") < 10 * 60000L) {
            try { AdhanService.start(c, o.optString("title"), o.optString("text"), o.optBoolean("fajr"), o.optString("go", "pray"), o.optString("pk", ""), o.optString("dk", ""), o.optBoolean("fade"), o.optBoolean("keys", true)); return; }
            catch (Throwable ignored) { kind = "prayer"; }
        }
        notify(c, o.optInt("id"), o.optString("title"), text, "prayer".equals(kind) || "adhan".equals(kind) ? "prayer" : "remind", o.optString("go", ""), o.optString("pk", ""), o.optString("dk", ""));
    }

    public static void schedule(Context c) {
        try {
            SharedPreferences sp = p(c);
            JSONArray a = new JSONArray(sp.getString("rem", "[]"));
            long nowS = System.currentTimeMillis(), lst = sp.getLong("last", 0);
            if (lst > nowS + 120000) { lst = nowS; sp.edit().putLong("last", nowS).apply(); }   // wrong clock earlier
            long from = Math.max(lst, nowS), next = Long.MAX_VALUE;
            for (int k = 0; k < a.length(); k++) {
                long t = a.getJSONObject(k).getLong("t");
                if (t > from && t < next) next = t;
            }
            Intent in = new Intent(c, Alarm.class).setAction("com.zad.app.REMIND");
            PendingIntent pi = PendingIntent.getBroadcast(c, 0, in, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            try { Widget.update(c); } catch (Throwable ignored) {}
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

    public static void notify(Context c, int id, String title, String text, String channel, String go) { notify(c, id, title, text, channel, go, "", ""); }

    public static void notify(Context c, int id, String title, String text, String channel, String go, String pk, String dk) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        channels(nm);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, channel) : new Notification.Builder(c);
        int icon = c.getResources().getIdentifier("ic_stat", "drawable", c.getPackageName());
        b.setSmallIcon(icon).setContentTitle(title).setContentText(text).setStyle(new Notification.BigTextStyle().bigText(text))
         .setAutoCancel(true).setContentIntent(openApp(c, go, 1000 + id));
        if (pk != null && !pk.isEmpty() && dk != null && !dk.isEmpty())
            b.addAction(new Notification.Action(android.R.drawable.checkbox_on_background, "✅ صليت", doneIntent(c, pk, dk, id)));
        if (Build.VERSION.SDK_INT < 26) b.setDefaults(Notification.DEFAULT_ALL);
        nm.notify(id, b.build());
    }
}
