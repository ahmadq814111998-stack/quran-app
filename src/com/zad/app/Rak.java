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
 * 4.1: dark room → the screen becomes the lamp and Glow.java looks for reflected light (docs/specs/v410-dark-glow.md).
 */
public class Rak {
    static final Handler H = new Handler(Looper.getMainLooper());
    static SensorEventListener sl;
    static int last = -2;
    static boolean want;
    static final HashMap<Sensor, float[]> st = new HashMap<Sensor, float[]>(); // [near 0/1, everFar 0/1, base lux, last value]
    static final HashMap<Sensor, Dim> dm = new HashMap<Sensor, Dim>();
    static final List<Dim> lights = new ArrayList<Dim>();      // same dims in sensor order (calibration order)
    static volatile int mode;
    static volatile float[] cal = {}, calG = {};
    static volatile boolean glowOk;             // allowed by JS (rakg:1)
    static boolean glow;                        // screen is the lamp now
    static final HashMap<Sensor, Glow> gl = new HashMap<Sensor, Glow>();
    static long tDark = -1;
    static Activity act;
    static long pend;
    static void lock(long ms) { pend = 0; long now = android.os.SystemClock.elapsedRealtime(); for (Dim d : lights) d.lock(ms, now); for (Glow g : gl.values()) g.lock(ms, now); }
    static int step;             // calibration: 0 off, 1 sajda, 2 standing + ruku
    static final Runnable TICK = new Runnable() { public void run() {
        if (sl == null) return;
        long now = android.os.SystemClock.elapsedRealtime();
        for (java.util.Map.Entry<Sensor, Dim> e : dm.entrySet()) {
            Dim d = e.getValue(); Glow g = gl.get(e.getKey()); float[] s = st.get(e.getKey());
            boolean n = g != null ? g.tick(now) : d.tick(now);
            if (s != null) { s[0] = n ? 1 : 0; s[2] = g != null ? Math.max(0, g.base) : d.base; }
            if (step > 0) { if (g != null) g.sample(step); else d.sample(step); }
        }
        if (glow) {
            boolean lamp = false;
            for (Glow g : gl.values()) if (g.lamp(now)) lamp = true;
            if (lamp && last != 1 && step == 0) glow(false, now);
        } else if (glowOk) {
            boolean seen = false, dark = step > 0 || last != 1;
            for (Dim d : lights) if (d.last >= 0) { seen = true; if (d.last >= 4f || d.base >= 5f) dark = false; }
            if (!seen || !dark) tDark = -1;
            else if (tDark < 0) tDark = now;
            else if (now - tDark >= (step > 0 ? 1000 : 4000)) glow(true, now);
        }
        report();
        H.postDelayed(this, 200);
    } };

    static void bright(Activity a, float v) {
        try { WindowManager.LayoutParams p = a.getWindow().getAttributes(); p.screenBrightness = v; a.getWindow().setAttributes(p); } catch (Throwable ignored) {}
    }
    static float at(float[] f, int j) { return f.length > j ? (f[j] > 0 ? f[j] : -1) : 0; }

    static void glow(boolean on, long now) {
        glow = on; tDark = -1;
        HashMap<Sensor, Glow> old = new HashMap<Sensor, Glow>(gl); gl.clear();
        if (act != null) bright(act, on ? 1f : -1f);
        for (Sensor s : new ArrayList<Sensor>(dm.keySet())) {
            Dim d = dm.get(s); int j = lights.indexOf(d);
            float[] f = st.get(s); if (f != null) f[0] = 0;
            if (on) {
                if (d.last < 0) continue;
                Glow g = new Glow(d.last, at(calG, j), now); g.lockUntil = d.lockUntil; gl.put(s, g);
            } else { Dim n = new Dim(mode, at(cal, j)); Glow o = old.get(s);
                if (o != null || d.last >= 0) n.feed(o != null ? o.last : d.last, now);   // sensors report changes only
                n.lockUntil = d.lockUntil; lights.set(j, n); dm.put(s, n); }
        }
        AudioService.js("window.onRakGlow&&onRakGlow(" + (on ? 1 : 0) + ")");
    }

    /** Settings from JS (openSet): rakg:<1 = may light the screen in the dark> rakcg:<rise,…> rakl:<mode> rakc:<thr,…> rakk:<lock ms> rakcal:<step> */
    static void set(final String w) {
        final int i = w.indexOf(':'); final String k = w.substring(0, i), v = w.substring(i + 1);
        H.post(new Runnable() { public void run() { try {
            if (k.equals("rakl")) mode = Integer.parseInt(v);
            else if (k.equals("rakg")) glowOk = v.equals("1");
            else if (k.equals("rakc") || k.equals("rakcg")) {
                String[] p = v.length() == 0 ? new String[0] : v.split(",");
                float[] f = new float[p.length];
                for (int j = 0; j < p.length; j++) f[j] = Float.parseFloat(p[j]);
                if (k.equals("rakc")) cal = f; else calG = f;
            } else if (k.equals("rakk")) {
                long ms = Long.parseLong(v);
                if (last == 1 && ms > 0) pend = ms;      // starts when the face leaves (any sensor)
                else lock(ms);
            } else if (k.equals("rakcal")) {
                int n = Integer.parseInt(v);
                if (n == 0 && step > 0) {
                    StringBuilder b = new StringBuilder();
                    if (glow) { b.append("g:"); for (Dim d : lights) { Glow g = null; for (Sensor q : gl.keySet()) if (dm.get(q) == d) g = gl.get(q); if (b.length() > 2) b.append(';'); b.append(g == null ? "0,-1,-1" : g.result()); } }
                    else for (Dim d : lights) { if (b.length() > 0) b.append(';'); b.append(d.room()).append(',').append(d.sLo).append(',').append(d.oLo); }
                    AudioService.js("window.onRakCal&&onRakCal('" + b + "')");
                }
                step = n;
                for (Dim d : lights) d.gap();
            }
        } catch (Throwable ignored) {} } });
    }
    static long dbgT;

    public static void pause(Activity a) { if (want) apply(a, false); }
    public static void resume(Activity a) { if (want) apply(a, true); }
    public static void rakah(final Context c, final boolean on) { want = on; apply(c, on); }

    static void report() {
        int near = 0; String src = "l";
        for (java.util.Map.Entry<Sensor, float[]> e : st.entrySet()) if (e.getValue()[0] > 0 && e.getValue()[1] > 0) {
            near = 1;
            if (e.getKey().getType() == Sensor.TYPE_PROXIMITY) src = "p";
        }
        if (near == 0 && pend > 0) lock(pend);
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
                Glow g = gl.get(e.getKey());
                if (g != null) b.append("/").append(Math.round(s[2])).append(" 🔆+").append(Math.round(g.rise()));
                else if (!px) b.append("/").append(Math.round(s[2])).append(" <").append(Math.round(dm.get(e.getKey()).thr() * 100)).append("%");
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
                    act = on ? (Activity) c : null;
                    if (glow) bright((Activity) c, -1f);
                }
            } catch (Throwable ignored) {}
            if (glow) { glow = false; AudioService.js("window.onRakGlow&&onRakGlow(0)"); }
            gl.clear(); tDark = -1;
            SensorManager sm = (SensorManager) c.getSystemService(Context.SENSOR_SERVICE);
            if (sm == null) { if (on) AudioService.js("window.onProx&&onProx(-1)"); return; }
            if (sl != null) { sm.unregisterListener(sl); sl = null; }
            last = -2; st.clear(); dm.clear(); lights.clear(); step = 0; pend = 0; H.removeCallbacks(TICK);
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
                if (l) {
                    Dim d = new Dim(mode, at(cal, lights.size())); lights.add(d); dm.put(s, d);
                }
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
                        report();
                        return;
                    }
                    Dim d = dm.get(e.sensor);
                    if (d == null) return;
                    long now = android.os.SystemClock.elapsedRealtime();
                    Glow g = gl.get(e.sensor);
                    if (g == null && glow) { g = new Glow(v, at(calG, lights.indexOf(d)), now); gl.put(e.sensor, g); }
                    if (g != null) { s[0] = g.feed(v, now) ? 1 : 0; s[2] = Math.max(0, g.base); report(); return; }
                    s[0] = d.feed(v, now) ? 1 : 0;
                    s[2] = d.base;
                    report();
                }
                public void onAccuracyChanged(Sensor s, int a) {}
            };
            for (Sensor s : all) { try { sm.registerListener(sl, s, SensorManager.SENSOR_DELAY_GAME); } catch (Throwable ignored) {} }
            H.postDelayed(TICK, 200);
            AudioService.js("window.onProx&&onProx(0,'" + (hp ? "p" : "") + (hl ? "l" : "") + "')");
        } });
    }
}
