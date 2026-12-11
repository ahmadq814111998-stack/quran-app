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
    // 2.64: heading works however the phone is held: flat → direction of the phone's top edge; upright → direction the
    // back camera faces. Falls back to accelerometer + magnetometer when there is no rotation-vector sensor.
    // onHead(deg, accuracy 0-3, mode 0 flat / 1 upright)
    static SensorEventListener sl;
    static float decl = 0;
    static int acc = 3;
    static long lastSent = 0;
    static float smooth = -1;
    static final float[] grav = new float[3], geo = new float[3];
    static boolean hasG = false, hasM = false;

    static float headingFrom(float[] R) {
        // R maps device → world (x east, y north, z up). Device Y (top edge) and -Z (back camera) in world coordinates:
        float yx = R[1], yy = R[4];
        float zx = -R[2], zy = -R[5];
        float hy = (float) Math.sqrt(yx * yx + yy * yy);      // how horizontal the top edge is (1 flat … 0 upright)
        float hz = (float) Math.sqrt(zx * zx + zy * zy);      // how horizontal the camera axis is (0 flat … 1 upright)
        // blend the two directions by how horizontal each one is, so there is no jump when tilting
        float vx = yx * hy + zx * hz, vy = yy * hy + zy * hz;
        if (vx == 0 && vy == 0) { vx = yx; vy = yy; }
        return (float) Math.toDegrees(Math.atan2(vx, vy));
    }

    public static void compass(final Context c, final boolean on, final double lat, final double lng) {
        H.post(new Runnable() { public void run() {
            SensorManager sm = (SensorManager) c.getSystemService(Context.SENSOR_SERVICE);
            if (sl != null) { sm.unregisterListener(sl); sl = null; }
            if (!on) return;
            try { decl = new GeomagneticField((float) lat, (float) lng, 0, System.currentTimeMillis()).getDeclination(); } catch (Throwable t) { decl = 0; }
            Sensor rv = sm.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR);
            if (rv == null) rv = sm.getDefaultSensor(Sensor.TYPE_GEOMAGNETIC_ROTATION_VECTOR);
            final Sensor mag = sm.getDefaultSensor(Sensor.TYPE_MAGNETIC_FIELD);
            final Sensor accel = sm.getDefaultSensor(Sensor.TYPE_ACCELEROMETER);
            final boolean useRv = rv != null;
            if (!useRv && (mag == null || accel == null)) { AudioService.js("window.onHead&&onHead(-1,0,0)"); return; }
            smooth = -1; hasG = false; hasM = false; acc = 3; java.util.Arrays.fill(grav, 0); java.util.Arrays.fill(geo, 0);
            sl = new SensorEventListener() {
                final float[] R = new float[9], I = new float[9];
                public void onSensorChanged(SensorEvent e) {
                    int t = e.sensor.getType();
                    if (useRv) {
                        if (t == Sensor.TYPE_MAGNETIC_FIELD || t == Sensor.TYPE_ACCELEROMETER) return;
                        SensorManager.getRotationMatrixFromVector(R, e.values);
                    } else {
                        if (t == Sensor.TYPE_ACCELEROMETER) { lowPass(e.values, grav); hasG = true; }
                        else if (t == Sensor.TYPE_MAGNETIC_FIELD) { lowPass(e.values, geo); hasM = true; }
                        if (!hasG || !hasM || !SensorManager.getRotationMatrix(R, I, grav, geo)) return;
                    }
                    float az = headingFrom(R) + decl; // true north
                    az = (az % 360 + 360) % 360;
                    if (smooth < 0) smooth = az;
                    else { float d = ((az - smooth + 540) % 360) - 180; smooth = (smooth + d * 0.2f + 360) % 360; }
                    long now = System.currentTimeMillis();
                    if (now - lastSent < 60) return;
                    lastSent = now;
                    int mode = Math.abs(R[8]) < 0.5f ? 1 : 0;      // world-up vs device Z: < 0.5 → phone held upright
                    AudioService.js("window.onHead&&onHead(" + Math.round(smooth * 10) / 10f + "," + acc + "," + mode + ")");
                }
                void lowPass(float[] in, float[] out) {
                    if (out[0] == 0 && out[1] == 0 && out[2] == 0) { System.arraycopy(in, 0, out, 0, 3); return; }
                    for (int i = 0; i < 3; i++) out[i] = out[i] + 0.15f * (in[i] - out[i]);
                }
                public void onAccuracyChanged(Sensor s, int a) { if (s.getType() == Sensor.TYPE_MAGNETIC_FIELD) acc = a; }
            };
            if (useRv) sm.registerListener(sl, rv, SensorManager.SENSOR_DELAY_GAME);
            else if (accel != null) sm.registerListener(sl, accel, SensorManager.SENSOR_DELAY_GAME);
            if (mag != null) sm.registerListener(sl, mag, useRv ? SensorManager.SENSOR_DELAY_UI : SensorManager.SENSOR_DELAY_GAME);
        } });
    }
}
