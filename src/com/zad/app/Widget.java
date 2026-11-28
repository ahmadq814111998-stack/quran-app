package com.zad.app;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.os.SystemClock;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Home-screen widget: next prayer + live countdown (Chronometer) + the day's five times + Hijri date.
 * Data = items {kind:"time", t, pk, n(name), hm, h(hijri), dk} that JS puts in the reminders list (prefs "zad"/"rem").
 * Refreshed whenever Alarm.schedule runs (app open, every prayer time, boot) and every 30 min.
 */
public class Widget extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) { update(c); }
    @Override public void onEnabled(Context c) { update(c); }

    static int id(Context c, String n) { return c.getResources().getIdentifier(n, "id", c.getPackageName()); }

    public static void update(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, Widget.class));
        if (ids == null || ids.length == 0) return;
        int lay = c.getResources().getIdentifier("w_zad", "layout", c.getPackageName());
        RemoteViews v = new RemoteViews(c.getPackageName(), lay);
        long now = System.currentTimeMillis();
        JSONObject next = null;
        JSONArray a;
        try { a = new JSONArray(Alarm.p(c).getString("rem", "[]")); } catch (Throwable t) { a = new JSONArray(); }
        try {
            for (int k = 0; k < a.length(); k++) {
                JSONObject o = a.getJSONObject(k);
                if (!"time".equals(o.optString("kind"))) continue;
                long t = o.optLong("t");
                if (t > now && (next == null || t < next.optLong("t"))) next = o;
            }
        } catch (Throwable ignored) {}
        if (next == null) {
            v.setTextViewText(id(c, "w_title"), "افتح «زاد» عشان تتحدث المواقيت");
            v.setTextViewText(id(c, "w_times"), "");
            v.setTextViewText(id(c, "w_hijri"), "زاد");
            v.setChronometer(id(c, "w_cd"), SystemClock.elapsedRealtime(), "", false);
        } else {
            v.setTextViewText(id(c, "w_title"), "صلاة " + next.optString("n") + " · " + next.optString("hm"));
            long base = SystemClock.elapsedRealtime() + (next.optLong("t") - now);
            v.setChronometer(id(c, "w_cd"), base, null, true);
            try { v.setChronometerCountDown(id(c, "w_cd"), true); } catch (Throwable ignored) {}
            StringBuilder sb = new StringBuilder();
            String dk = next.optString("dk");
            try {
                for (int k = 0; k < a.length(); k++) {
                    JSONObject o = a.getJSONObject(k);
                    if (!"time".equals(o.optString("kind")) || !dk.equals(o.optString("dk"))) continue;
                    if (sb.length() > 0) sb.append("   ");
                    boolean is = o.optLong("t") == next.optLong("t");
                    sb.append(is ? "● " : "").append(o.optString("n")).append(" ").append(o.optString("hm").replace(" ص", "").replace(" م", ""));
                }
            } catch (Throwable ignored) {}
            v.setTextViewText(id(c, "w_times"), sb.toString());
            v.setTextViewText(id(c, "w_hijri"), next.optString("h") + "  ·  " + next.optString("city"));
        }
        PendingIntent open = Alarm.openApp(c, "pray", 777);
        v.setOnClickPendingIntent(id(c, "w_root"), open);
        m.updateAppWidget(ids, v);
    }
}
