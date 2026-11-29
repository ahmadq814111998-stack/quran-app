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
        try { updNext(c); } catch (Throwable ignored) {}
        try { updAyah(c); } catch (Throwable ignored) {}
        try { updDay(c); } catch (Throwable ignored) {}
        try { updPray(c); } catch (Throwable ignored) {}
        try { updTas(c); } catch (Throwable ignored) {}
        try { updAll(c); } catch (Throwable ignored) {}
    }

    static String today() {
        java.util.Calendar k = java.util.Calendar.getInstance();
        return k.get(java.util.Calendar.YEAR) + "-" + (k.get(java.util.Calendar.MONTH) + 1) + "-" + k.get(java.util.Calendar.DAY_OF_MONTH);
    }

    static JSONArray rem(Context c) { try { return new JSONArray(Alarm.p(c).getString("rem", "[]")); } catch (Throwable t) { return new JSONArray(); } }

    /** item of the given kind for today (kind "wd" = day info, "pl" = prayer log from the app) */
    static JSONObject todayItem(JSONArray a, String kind) {
        String dk = today();
        for (int k = 0; k < a.length(); k++) { JSONObject o = a.optJSONObject(k); if (o != null && kind.equals(o.optString("kind")) && dk.equals(o.optString("dk"))) return o; }
        return null;
    }

    static int[] ids(Context c, Class<?> cl) { return AppWidgetManager.getInstance(c).getAppWidgetIds(new ComponentName(c, cl)); }
    static RemoteViews rv(Context c, String layout) { return new RemoteViews(c.getPackageName(), c.getResources().getIdentifier(layout, "layout", c.getPackageName())); }
    static PendingIntent bc(Context c, String action, String pk, int code) {
        android.content.Intent in = new android.content.Intent(c, Alarm.class).setAction(action).putExtra("pk", pk);
        return PendingIntent.getBroadcast(c, code, in, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
    }
    static final String OPEN_APP = "افتح «زاد» مرة عشان يتعبى";

    static void updAyah(Context c) {
        int[] ids = ids(c, WAyah.class); if (ids == null || ids.length == 0) return;
        RemoteViews v = rv(c, "w_ayah");
        JSONObject o = todayItem(rem(c), "wd");
        String txt = o == null ? "" : o.optString("at");
        v.setTextViewText(id(c, "w_a_txt"), txt.isEmpty() ? OPEN_APP : "﴿ " + txt + " ﴾");
        v.setTextViewText(id(c, "w_a_ref"), o == null ? "📖 آية اليوم" : "📖 سورة " + o.optString("an") + " · آية " + o.optString("aa"));
        v.setOnClickPendingIntent(id(c, "w_root"), Alarm.openApp(c, o == null || txt.isEmpty() ? "home" : "s/" + o.optInt("as") + "/" + o.optInt("aa"), 778));
        AppWidgetManager.getInstance(c).updateAppWidget(ids, v);
    }

    static void updDay(Context c) {
        int[] ids = ids(c, WDay.class); if (ids == null || ids.length == 0) return;
        RemoteViews v = rv(c, "w_day");
        JSONObject o = todayItem(rem(c), "wd");
        v.setTextViewText(id(c, "w_d_h"), o == null ? "زاد" : o.optString("h"));
        v.setTextViewText(id(c, "w_d_g"), o == null ? OPEN_APP : o.optString("g"));
        String ev = o == null ? "" : o.optString("ev");
        v.setTextViewText(id(c, "w_d_ev"), ev.isEmpty() ? "" : "🗓️ " + ev);
        v.setViewVisibility(id(c, "w_d_ev"), ev.isEmpty() ? android.view.View.GONE : android.view.View.VISIBLE);
        v.setTextViewText(id(c, "w_d_du"), o == null ? "" : "🤲 " + o.optString("du"));
        v.setOnClickPendingIntent(id(c, "w_root"), Alarm.openApp(c, "dayall", 779));
        AppWidgetManager.getInstance(c).updateAppWidget(ids, v);
    }

    static final String[] PK = { "f", "d", "a", "m", "i" };
    static final String[] PN = { "الفجر", "الظهر", "العصر", "المغرب", "العشاء" };

    static boolean prayed(Context c, JSONArray a, String pk) {
        String dk = today();
        JSONObject o = todayItem(a, "pl");
        if (o != null && o.optString("v").contains(pk)) return true;
        String seen = o == null ? "" : "," + o.optString("ns") + ",";
        // a native «صليت» counts unless the app already merged it (then the app's own log decides, so un-ticking in the app sticks)
        try { JSONArray d = new JSONArray(Alarm.p(c).getString("done", "[]")); for (int k = 0; k < d.length(); k++) { String e = d.optString(k); if ((e + "|").startsWith(pk + "|" + dk + "|") && !seen.contains("," + e + ",")) return true; } } catch (Throwable ignored) {}
        return false;
    }

    static void updPray(Context c) {
        int[] ids = ids(c, WPray.class); if (ids == null || ids.length == 0) return;
        RemoteViews v = rv(c, "w_pray");
        fillPray(c, v, rem(c));
        AppWidgetManager.getInstance(c).updateAppWidget(ids, v);
    }

    static void fillPray(Context c, RemoteViews v, JSONArray a) {
        int n = 0;
        for (int k = 0; k < 5; k++) {
            boolean ok = prayed(c, a, PK[k]); if (ok) n++;
            int vid = id(c, "w_p_" + PK[k]);
            v.setTextViewText(vid, (ok ? "✅" : "⬜") + "\n" + PN[k]);
            v.setOnClickPendingIntent(vid, bc(c, "com.zad.app.PRAY", PK[k], 880 + k));
        }
        v.setTextViewText(id(c, "w_p_t"), "✅ صلواتي اليوم  " + n + "/5" + (n == 5 ? "  — تقبّل الله 🤍" : ""));
        v.setOnClickPendingIntent(id(c, "w_p_t"), Alarm.openApp(c, "pray", 781));
    }

    static void updTas(Context c) {
        int[] ids = ids(c, WTas.class); if (ids == null || ids.length == 0) return;
        RemoteViews v = rv(c, "w_tas");
        int n = Alarm.p(c).getInt("tas", 0);
        String lbl, sub;
        if (n >= 100) { lbl = "✅ تمّ تسبيح الزهراء (ع)"; sub = "اضغط تبدأ من جديد"; }
        else if (n < 34) { lbl = "الله أكبر"; sub = n + " / 34"; }
        else if (n < 67) { lbl = "الحمد لله"; sub = (n - 34) + " / 33"; }
        else { lbl = "سبحان الله"; sub = (n - 67) + " / 33"; }
        v.setTextViewText(id(c, "w_t_lbl"), lbl);
        v.setTextViewText(id(c, "w_t_cnt"), String.valueOf(Math.min(n, 100)));
        v.setTextViewText(id(c, "w_t_sub"), sub);
        v.setOnClickPendingIntent(id(c, "w_root"), bc(c, "com.zad.app.TAS", "", 890));
        v.setOnClickPendingIntent(id(c, "w_t_rs"), bc(c, "com.zad.app.TASR", "", 891));
        AppWidgetManager.getInstance(c).updateAppWidget(ids, v);
    }

    static void updNext(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, Widget.class));
        if (ids == null || ids.length == 0) return;
        RemoteViews v = rv(c, "w_zad");
        fillNext(c, v, rem(c));
        v.setOnClickPendingIntent(id(c, "w_root"), Alarm.openApp(c, "pray", 777));
        m.updateAppWidget(ids, v);
    }

    /** next prayer title + countdown + the day's times + hijri line (ids w_title w_cd w_times w_hijri) */
    static JSONObject fillNext(Context c, RemoteViews v, JSONArray a) {
        long now = System.currentTimeMillis();
        JSONObject next = null;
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
        return next;
    }

    /** All-in-one: hijri date · next prayer + countdown · times · today's dua/occasion · prayer log buttons */
    static void updAll(Context c) {
        int[] ids = ids(c, WAll.class); if (ids == null || ids.length == 0) return;
        RemoteViews v = rv(c, "w_all");
        JSONArray a = rem(c);
        fillNext(c, v, a);
        JSONObject o = todayItem(a, "wd");
        v.setTextViewText(id(c, "w_hijri"), o == null ? "زاد" : o.optString("h") + "  ·  " + o.optString("g"));
        String ev = o == null ? "" : o.optString("ev"), du = o == null ? "" : o.optString("du");
        v.setTextViewText(id(c, "w_d_du"), (ev.isEmpty() ? "" : "🗓️ " + ev + "\n") + (du.isEmpty() ? "" : "🤲 " + du));
        v.setViewVisibility(id(c, "w_d_du"), ev.isEmpty() && du.isEmpty() ? android.view.View.GONE : android.view.View.VISIBLE);
        fillPray(c, v, a);
        v.setOnClickPendingIntent(id(c, "w_top"), Alarm.openApp(c, "pray", 782));
        v.setOnClickPendingIntent(id(c, "w_d_du"), Alarm.openApp(c, "dayall", 783));
        AppWidgetManager.getInstance(c).updateAppWidget(ids, v);
    }
}
