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

/**
 * Prayer (rak'a/sajda) counter support: keeps the screen on and reports "face over the phone" → onProx(1 near | 0 far | -1 no sensor).
 * Uses the proximity sensor, and the light sensor as a second signal (a face 2-3 cm above the phone makes it dark) because
 * many phones' proximity sensors only work during calls.
 */
public class Rak {
    static final Handler H = new Handler(Looper.getMainLooper());
    static SensorEventListener sl;
    static int last = -2;
    static boolean want;
    static boolean pNear, lNear;
    static float base;

    public static void pause(Activity a) { if (want) apply(a, false); }
    public static void resume(Activity a) { if (want) apply(a, true); }
    public static void rakah(final Context c, final boolean on) { want = on; apply(c, on); }

    static void report(String src) {
        int near = (pNear || lNear) ? 1 : 0;
        if (near == last) return;
        last = near;
        AudioService.js("window.onProx&&onProx(" + near + ",'" + src + "')");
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
            last = -2; pNear = false; lNear = false; base = 0;
            if (!on) return;
            final Sensor p = sm.getDefaultSensor(Sensor.TYPE_PROXIMITY);
            final Sensor l = sm.getDefaultSensor(Sensor.TYPE_LIGHT);
            if (p == null && l == null) { AudioService.js("window.onProx&&onProx(-1)"); return; }
            final float mx = p != null ? p.getMaximumRange() : 5f, lim = mx > 0 ? Math.min(mx, 5f) : 5f;
            sl = new SensorEventListener() {
                public void onSensorChanged(SensorEvent e) {
                    if (e.sensor.getType() == Sensor.TYPE_PROXIMITY) { pNear = e.values[0] < lim; report("p"); return; }
                    float lux = e.values[0];
                    if (!lNear) base = Math.max(lux, base * 0.98f);       // brightness of the room (slowly forgets)
                    if (base >= 8f) {
                        if (!lNear && lux < base * 0.15f) lNear = true;      // face over the phone → dark
                        else if (lNear && lux > base * 0.35f) lNear = false;
                    } else lNear = false;
                    report("l");
                }
                public void onAccuracyChanged(Sensor s, int a) {}
            };
            if (p != null) sm.registerListener(sl, p, SensorManager.SENSOR_DELAY_UI);
            if (l != null) sm.registerListener(sl, l, SensorManager.SENSOR_DELAY_UI);
            AudioService.js("window.onProx&&onProx(0,'" + (p != null ? "p" : "") + (l != null ? "l" : "") + "')");
        } });
    }
}
