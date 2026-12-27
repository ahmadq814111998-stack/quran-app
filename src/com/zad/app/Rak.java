package com.zad.app;

import android.app.Activity;
import android.content.Context;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.os.Handler;
import android.os.Looper;
import android.view.WindowManager;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;

/**
 * Prayer (rak'a/sajda) counter support: keeps the screen on and reports "face over the phone" → onProx(1 near | 0 far | -1 no sensor).
 * Uses every proximity sensor and every light sensor the phone has (foldables like the Galaxy Fold have one set per screen —
 * the cover screen's faces the floor when the phone is open). A sensor that is "near" from the start and never went far
 * (covered / facing the floor) is ignored, so it can't block the others. Light = a face over the phone makes it darker.
 * 3.9: the light decision lives in Dim.java (thresholds follow the room; mode from JS openSet('rakl:N') before rakah(true)).
 */
public class Rak {
    static final Handler H = new Handler(Looper.getMainLooper());
    static SensorEventListener sl;
    static int last = -2;
    static boolean want;
    static final HashMap<Sensor, float[]> st = new HashMap<Sensor, float[]>(); // [near 0/1, everFar 0/1, base lux, last value]
    static final HashMap<Sensor, Dim> dm = new HashMap<Sensor, Dim>();
    static volatile int mode;
    static long dbgT;

    public static void pause(Activity a) { if (want) apply(a, false); }
    public static void resume(Activity a) { if (want) apply(a, true); }
    public static void rakah(final Context c, final boolean on) { want = on; apply(c, on); }

    static void report(String src) {
        int near = 0;
        for (float[] s : st.values()) if (s[0] > 0 && s[1] > 0) { near = 1; break; }
        if (near != last) {
            last = near;
            AudioService.js("window.onProx&&onProx(" + near + ",'" + src + "')");
        }
        long now = System.currentTimeMillis();
        if (now - dbgT > 700) {
            dbgT = now;
            StringBuilder b = new StringBuilder();
            for (java.util.Map.Entry<Sensor, float[]> e : st.entrySet()) {
                float[] s = e.getValue();
                boolean px = e.getKey().getType() == Sensor.TYPE_PROXIMITY;
                if (b.length() > 0) b.append(" | ");
                b.append(px ? "P " : "L ").append(Math.round(s[3] * 10) / 10f);
                if (!px) b.append("/").append(Math.round(s[2])).append(" <").append(Math.round(dm.get(e.getKey()).thr() * 100)).append("%");
                b.append(s[0] > 0 ? (s[1] > 0 ? " ✋" : " ⛔") : "");
            }
            AudioService.js("window.onRakDbg&&onRakDbg('" + b.toString().replace("'", "") + "')");
        }
    }

    static void apply(final Context c, final boolean on) {
        H.post(new Runnable() { public void run() {
            try {
                if (c instanceof Activity) {
                    if (on) ((Activity) c).getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                    else ((Activity) c).getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                }
            } catch (Throwable ignored) {}
            SensorManager sm = (SensorManager) c.getSystemService(Context.SENSOR_SERVICE);
            if (sm == null) { if (on) AudioService.js("window.onProx&&onProx(-1)"); return; }
            if (sl != null) { sm.unregisterListener(sl); sl = null; }
            last = -2; st.clear(); dm.clear();
            if (!on) return;
            List<Sensor> all = new ArrayList<Sensor>();
            boolean hp = false, hl = false;
            try {
                for (Sensor s : sm.getSensorList(Sensor.TYPE_PROXIMITY)) if (s != null && !all.contains(s)) { all.add(s); hp = true; }
                for (Sensor s : sm.getSensorList(Sensor.TYPE_LIGHT)) if (s != null && !all.contains(s)) { all.add(s); hl = true; }
            } catch (Throwable ignored) {}
            Sensor dp = sm.getDefaultSensor(Sensor.TYPE_PROXIMITY), dl = sm.getDefaultSensor(Sensor.TYPE_LIGHT);
            if (dp != null && !all.contains(dp)) { all.add(dp); hp = true; }
            if (dl != null && !all.contains(dl)) { all.add(dl); hl = true; }
            if (all.isEmpty()) { AudioService.js("window.onProx&&onProx(-1)"); return; }
            for (Sensor s : all) {
                boolean l = s.getType() == Sensor.TYPE_LIGHT;
                st.put(s, new float[]{0, l ? 1 : 0, 0, 0});
                if (l) dm.put(s, new Dim(mode));
            }
            sl = new SensorEventListener() {
                public void onSensorChanged(SensorEvent e) {
                    float[] s = st.get(e.sensor);
                    if (s == null || e.values == null || e.values.length == 0) return;
                    float v = e.values[0];
                    s[3] = v;
                    if (e.sensor.getType() == Sensor.TYPE_PROXIMITY) {
                        float mx = e.sensor.getMaximumRange(), lim = mx > 0 ? Math.min(mx, 5f) : 5f;
                        boolean n = v < lim;
                        s[0] = n ? 1 : 0;
                        if (!n) s[1] = 1;                                    // seen far once → trusted
                        report("p");
                        return;
                    }
                    Dim d = dm.get(e.sensor);
                    if (d == null) return;
                    s[0] = d.feed(v, android.os.SystemClock.elapsedRealtime()) ? 1 : 0;
                    s[2] = d.base;
                    report("l");
                }
                public void onAccuracyChanged(Sensor s, int a) {}
            };
            for (Sensor s : all) { try { sm.registerListener(sl, s, SensorManager.SENSOR_DELAY_GAME); } catch (Throwable ignored) {} }
            AudioService.js("window.onProx&&onProx(0,'" + (hp ? "p" : "") + (hl ? "l" : "") + "')");
        } });
    }
}
