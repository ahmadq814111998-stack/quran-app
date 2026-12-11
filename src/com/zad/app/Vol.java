package com.zad.app;

import android.content.Context;
import android.content.SharedPreferences;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.media.audiofx.LoudnessEnhancer;
import android.os.Handler;
import android.os.Looper;
import org.json.JSONObject;

/** «قوة الصوت»: gain boost (LoudnessEnhancer) for every native player + adhan at max alarm volume. */
public class Vol {
    static final int[] MB = {0, 500, 900, 1200};

    static SharedPreferences p(Context c) { return c.getSharedPreferences("zad", 0); }

    static int level(Context c) { int l = p(c).getInt("boost", 1); return l < 0 ? 0 : l > 3 ? 3 : l; }

    static boolean amax(Context c) { return p(c).getBoolean("amax", true); }

    /** Attach a LoudnessEnhancer to the player's audio session; null if the level is 0 or the device refuses. */
    static LoudnessEnhancer attach(Context c, MediaPlayer mp) {
        int l = level(c);
        if (l == 0 || mp == null) return null;
        try {
            LoudnessEnhancer le = new LoudnessEnhancer(mp.getAudioSessionId());
            le.setTargetGain(MB[l]);
            le.setEnabled(true);
            return le;
        } catch (Throwable t) { return null; }
    }

    /** The process died while the adhan had the alarm raised → put the user's level back (prefs aSave/aTo). */
    static void recover(Context c) {
        AdhanService x = AdhanService.inst;
        if (x != null && x.savedAlarm >= 0) return;   // an adhan is playing with it raised
        SharedPreferences sp = p(c);
        int sv = sp.getInt("aSave", -1), to = sp.getInt("aTo", -1);
        if (sv < 0) return;
        try {
            AudioManager am = (AudioManager) c.getSystemService(Context.AUDIO_SERVICE);
            if (am.getStreamVolume(AudioManager.STREAM_ALARM) == to) am.setStreamVolume(AudioManager.STREAM_ALARM, sv, 0);
        } catch (Throwable ignored) {}
        sp.edit().remove("aSave").remove("aTo").apply();
    }

    static void release(LoudnessEnhancer le) { try { if (le != null) le.release(); } catch (Throwable ignored) {} }

    /** Live update of a running player (main thread). Returns the enhancer to keep (may be new or null). */
    static LoudnessEnhancer apply(Context c, MediaPlayer mp, LoudnessEnhancer le) {
        int l = level(c);
        if (mp == null) return le;
        if (l == 0) { release(le); return null; }
        if (le == null) return attach(c, mp);
        try { le.setTargetGain(MB[l]); le.setEnabled(true); } catch (Throwable t) { release(le); return attach(c, mp); }
        return le;
    }

    public static String info(Context c) {
        try {
            AudioManager am = (AudioManager) c.getSystemService(Context.AUDIO_SERVICE);
            JSONObject o = new JSONObject();
            o.put("boost", level(c)).put("amax", amax(c));
            o.put("mc", am.getStreamVolume(AudioManager.STREAM_MUSIC)).put("mm", am.getStreamMaxVolume(AudioManager.STREAM_MUSIC));
            o.put("ac", am.getStreamVolume(AudioManager.STREAM_ALARM)).put("am", am.getStreamMaxVolume(AudioManager.STREAM_ALARM));
            return o.toString();
        } catch (Throwable t) { return "{}"; }
    }

    public static void set(final Context c, String json) {
        try {
            JSONObject o = new JSONObject(json);
            if (o.has("boost")) {
                int l = Math.max(0, Math.min(3, o.getInt("boost")));
                p(c).edit().putInt("boost", l).apply();
                new Handler(Looper.getMainLooper()).post(new Runnable() { public void run() {
                    AudioService a = AudioService.inst; if (a != null && a.mp != null) a.le = apply(a, a.mp, a.le);
                    AdhanService d = AdhanService.inst; if (d != null && d.mp != null) d.le = apply(d, d.mp, d.le);
                } });
            }
            if (o.has("amax")) p(c).edit().putBoolean("amax", o.optInt("amax", 1) != 0).apply();
            if ("m".equals(o.optString("up"))) {
                AudioManager am = (AudioManager) c.getSystemService(Context.AUDIO_SERVICE);
                int mx = am.getStreamMaxVolume(AudioManager.STREAM_MUSIC), want = Math.round(mx * 0.85f);
                if (am.getStreamVolume(AudioManager.STREAM_MUSIC) < want) am.setStreamVolume(AudioManager.STREAM_MUSIC, want, AudioManager.FLAG_SHOW_UI);
                else am.adjustStreamVolume(AudioManager.STREAM_MUSIC, AudioManager.ADJUST_SAME, AudioManager.FLAG_SHOW_UI);
            }
        } catch (Throwable ignored) {}
    }
}
