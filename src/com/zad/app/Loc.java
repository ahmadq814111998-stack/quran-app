package com.zad.app;

import android.content.Context;
import android.hardware.GeomagneticField;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;

/**
 * Accurate location + native compass for the Qibla page.
 * locFresh(): asks GPS + network for a NEW fix (up to 25 s), reports each better fix → onLoc(lat,lng,accMeters,final).
 * compass(on): rotation-vector sensor → true-north heading (magnetic declination corrected) → onHead(deg, accuracy 0-3).
 */
public class Loc {
    static final Handler H = new Handler(Looper.getMainLooper());
    static LocationListener ll;
    static Location best;
    static Runnable stopper;

    public static void locFresh(final Context c) {
        H.post(new Runnable() { public void run() { startLoc(c.getApplicationContext()); } });
    }

    static void send(Location l, boolean fin) {
        if (l == null) { if (fin) AudioService.js("window.onLoc&&onLoc(0,0," + (fine ? -1 : -3) + ",1)"); return; }
        AudioService.js("window.onLoc&&onLoc(" + l.getLatitude() + "," + l.getLongitude() + "," + Math.round(l.hasAccuracy() ? l.getAccuracy() : 9999) + "," + (fin ? 1 : 0) + ",'" + ("gps".equals(l.getProvider()) ? "gps" : "net") + "'," + (fine ? 1 : 0) + ")");
    }

    static boolean better(Location l) {
        if (best == null) return true;
        float a = l.hasAccuracy() ? l.getAccuracy() : 9999, b = best.hasAccuracy() ? best.getAccuracy() : 9999;
        return a <= b || l.getTime() - best.getTime() > 60000;
    }

    static void stopLoc(Context c, boolean report) {
        try { if (ll != null) ((LocationManager) c.getSystemService(Context.LOCATION_SERVICE)).removeUpdates(ll); } catch (Throwable ignored) {}
        ll = null;
        if (stopper != null) H.removeCallbacks(stopper);
        stopper = null;
        if (report) send(best, true);
    }

    static boolean fine = true;

    static void startLoc(final Context c) {
        stopLoc(c, false);
        fine = c.checkCallingOrSelfPermission("android.permission.ACCESS_FINE_LOCATION") == 0;
        best = null;
        try {
            final LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
            // a recent (≤2 min) last-known fix gives an instant first answer
            for (String p : new String[] { "gps", "network", "fused" }) {
                try { Location l = lm.getLastKnownLocation(p); if (l != null && System.currentTimeMillis() - l.getTime() < 120000 && better(l)) best = l; } catch (Throwable ignored) {}
            }
            if (best != null) send(best, false);
            ll = new LocationListener() {
                public void onLocationChanged(Location l) {
                    if (!better(l)) return;
                    best = l; send(l, false);
                    if (l.hasAccuracy() && l.getAccuracy() <= 25) stopLoc(c, true); // good enough
                }
                public void onStatusChanged(String p, int s, Bundle b) {}
                public void onProviderEnabled(String p) {}
                public void onProviderDisabled(String p) {}
            };
            boolean any = false;
            for (String p : fine ? new String[] { "gps", "network" } : new String[] { "network" }) {
                try { if (lm.isProviderEnabled(p)) { lm.requestLocationUpdates(p, 0, 0, ll, Looper.getMainLooper()); any = true; } } catch (Throwable ignored) {}
            }
            if (!any) { AudioService.js("window.onLoc&&onLoc(0,0," + (fine ? -2 : -3) + ",1)"); stopLoc(c, false); return; }
            stopper = new Runnable() { public void run() { stopLoc(c, true); } };
            H.postDelayed(stopper, 25000);
        } catch (Throwable t) { AudioService.js("window.onLoc&&onLoc(0,0,-1,1)"); }
    }

    // ---------- compass ----------
    static SensorEventListener sl;
    static float decl = 0;
    static int acc = 3;
    static long lastSent = 0;
    static float smooth = -1;

    public static void compass(final Context c, final boolean on, final double lat, final double lng) {
        H.post(new Runnable() { public void run() {
            SensorManager sm = (SensorManager) c.getSystemService(Context.SENSOR_SERVICE);
            if (sl != null) { sm.unregisterListener(sl); sl = null; }
            if (!on) return;
            try { decl = new GeomagneticField((float) lat, (float) lng, 0, System.currentTimeMillis()).getDeclination(); } catch (Throwable t) { decl = 0; }
            Sensor rv = sm.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR);
            if (rv == null) rv = sm.getDefaultSensor(Sensor.TYPE_GEOMAGNETIC_ROTATION_VECTOR);
            final Sensor mag = sm.getDefaultSensor(Sensor.TYPE_MAGNETIC_FIELD);
            if (rv == null) { AudioService.js("window.onHead&&onHead(-1,0)"); return; }
            smooth = -1;
            sl = new SensorEventListener() {
                final float[] R = new float[9], O = new float[3];
                public void onSensorChanged(SensorEvent e) {
                    if (e.sensor.getType() == Sensor.TYPE_MAGNETIC_FIELD) return;
                    SensorManager.getRotationMatrixFromVector(R, e.values);
                    SensorManager.getOrientation(R, O);
                    float az = (float) Math.toDegrees(O[0]) + decl; // true north
                    az = (az % 360 + 360) % 360;
                    if (smooth < 0) smooth = az;
                    else { float d = ((az - smooth + 540) % 360) - 180; smooth = (smooth + d * 0.25f + 360) % 360; }
                    long now = System.currentTimeMillis();
                    if (now - lastSent < 60) return;
                    lastSent = now;
                    AudioService.js("window.onHead&&onHead(" + Math.round(smooth * 10) / 10f + "," + acc + ")");
                }
                public void onAccuracyChanged(Sensor s, int a) { if (s.getType() == Sensor.TYPE_MAGNETIC_FIELD) acc = a; }
            };
            sm.registerListener(sl, rv, SensorManager.SENSOR_DELAY_GAME);
            if (mag != null) sm.registerListener(sl, mag, SensorManager.SENSOR_DELAY_UI);
        } });
    }
}
