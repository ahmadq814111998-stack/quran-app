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
 * Prayer (rak'a/sajda) counter support: keeps the screen on and reports the proximity sensor → onProx(1 near | 0 far | -1 no sensor).
 */
public class Rak {
    static final Handler H = new Handler(Looper.getMainLooper());
    static SensorEventListener sl;
    static int last = -2;
    static boolean want; // JS asked for it; paused by the activity while in background

    public static void pause(Activity a) { if (want) apply(a, false); }
    public static void resume(Activity a) { if (want) apply(a, true); }

    public static void rakah(final Context c, final boolean on) { want = on; apply(c, on); }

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
            last = -2;
            if (!on) return;
            final Sensor p = sm.getDefaultSensor(Sensor.TYPE_PROXIMITY);
            if (p == null) { AudioService.js("window.onProx&&onProx(-1)"); return; }
            final float mx = p.getMaximumRange(), lim = mx > 0 ? Math.min(mx, 5f) : 5f;
            sl = new SensorEventListener() {
                public void onSensorChanged(SensorEvent e) {
                    int near = e.values[0] < lim ? 1 : 0;
                    if (near == last) return;
                    last = near;
                    AudioService.js("window.onProx&&onProx(" + near + ")");
                }
                public void onAccuracyChanged(Sensor s, int a) {}
            };
            sm.registerListener(sl, p, SensorManager.SENSOR_DELAY_UI);
        } });
    }
}
