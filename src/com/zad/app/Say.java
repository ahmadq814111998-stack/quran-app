package com.zad.app;

import android.content.Context;
import android.content.Intent;
import android.media.AudioAttributes;
import android.media.AudioManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import java.util.Locale;
import org.json.JSONArray;
import org.json.JSONObject;

/** 🔊 reads explanations aloud with the phone's own Arabic voice (3.6). All state is touched on the main thread only. */
final class Say {
    static final String GOOGLE = "com.google.android.tts";
    static final Handler H = new Handler(Looper.getMainLooper());
    static TextToSpeech tts;
    static boolean ready, triedDefault;
    static int gen;
    static String[] list;
    static float rate = 1f;
    static AudioManager.OnAudioFocusChangeListener focus;

    static int sid;   // id of the JS request being read; JS ignores callbacks of older requests
    static android.content.BroadcastReceiver noisy;

    static void cb(int n) { AudioService.js("window.onSay&&onSay(" + n + "," + sid + ")"); }

    static void start(Context c, final String json) {
        final Context app = c.getApplicationContext();
        H.post(new Runnable() { public void run() {
            try {
                JSONObject o = new JSONObject(json);
                JSONArray a = o.getJSONArray("t");
                halt(app);
                sid = o.optInt("id");
                list = new String[a.length()];
                for (int i = 0; i < list.length; i++) list[i] = a.getString(i);
                rate = (float) o.optDouble("r", 1);
                if (tts != null && ready) speak(app);
                else if (tts == null) { triedDefault = false; init(app, GOOGLE); }
            } catch (Throwable e) { cb(-2); }
        } });
    }

    static void stop(Context c) {
        final Context app = c.getApplicationContext();
        H.post(new Runnable() { public void run() { halt(app); list = null; } });
    }

    static void halt(Context app) {
        gen++;
        try { if (tts != null) tts.stop(); } catch (Throwable ignored) {}
        unfocus(app);
    }

    static void unfocus(Context app) {
        try { if (focus != null) ((AudioManager) app.getSystemService(Context.AUDIO_SERVICE)).abandonAudioFocus(focus); } catch (Throwable ignored) {}
        focus = null;
        try { if (noisy != null) app.unregisterReceiver(noisy); } catch (Throwable ignored) {}
        noisy = null;
    }

    static void init(final Context app, String engine) {
        ready = false;
        final TextToSpeech[] me = new TextToSpeech[1];
        TextToSpeech.OnInitListener l = new TextToSpeech.OnInitListener() { public void onInit(final int st) {
            // posted: onInit may run inside the constructor, before tts is assigned
            H.post(new Runnable() { public void run() { if (tts == me[0] && !ready) inited(app, st); } });
        } };
        me[0] = engine == null ? new TextToSpeech(app, l) : new TextToSpeech(app, l, engine);
        tts = me[0];
        H.postDelayed(new Runnable() { public void run() { if (tts != null && tts == me[0] && !ready) inited(app, TextToSpeech.ERROR); } }, 8000);   // engine never answered
    }

    static void inited(Context app, int st) {
        boolean ok = false;
        try {
            if (st == TextToSpeech.SUCCESS) {
                int r = tts.setLanguage(new Locale("ar"));
                if (r < TextToSpeech.LANG_AVAILABLE) r = tts.setLanguage(new Locale("ar", "SA"));
                ok = r >= TextToSpeech.LANG_AVAILABLE;
            }
        } catch (Throwable ignored) {}
        if (!ok) {
            try { tts.shutdown(); } catch (Throwable ignored) {}
            tts = null;                       // next try starts fresh (e.g. after the voice was installed)
            if (!triedDefault) { triedDefault = true; init(app, null); return; }
            if (list != null) { list = null; cb(-3); }
            return;
        }
        ready = true;
        try { tts.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()); } catch (Throwable ignored) {}
        if (list != null) speak(app);
    }

    static void speak(final Context app) {
        final int g = ++gen;
        final String[] L = list;
        final int n = L.length;
        if (n == 0) { cb(-1); return; }
        focus = new AudioManager.OnAudioFocusChangeListener() { public void onAudioFocusChange(int f) {
            if (f < 0 && f != AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK && g == gen) { halt(app); cb(-4); }
        } };
        try {
            if (((AudioManager) app.getSystemService(Context.AUDIO_SERVICE)).requestAudioFocus(focus, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT) == AudioManager.AUDIOFOCUS_REQUEST_FAILED) { halt(app); cb(-4); return; }   // e.g. during a call
        } catch (Throwable ignored) {}
        noisy = new android.content.BroadcastReceiver() { @Override public void onReceive(Context x, Intent i) { if (g == gen) { halt(app); cb(-4); } } };   // headphones unplugged
        try { app.registerReceiver(noisy, new android.content.IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY)); } catch (Throwable ignored) { noisy = null; }
        tts.setSpeechRate(rate);
        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            void on(final String id, final int what) { H.post(new Runnable() { public void run() {
                if (g != gen || !id.startsWith(g + ":")) return;
                int i = Integer.parseInt(id.substring(id.indexOf(':') + 1));
                if (what == 0) cb(i);
                else if (what == 1) { if (i == n - 1) { halt(app); list = null; cb(-1); } }
                else {
                    halt(app); list = null;
                    if (what == 3) { ready = false; try { tts.shutdown(); } catch (Throwable ignored) {} tts = null; cb(-3); }
                    else cb(-2);
                }
            } }); }
            @Override public void onStart(String id) { on(id, 0); }
            @Override public void onDone(String id) { on(id, 1); }
            @Override public void onError(String id) { on(id, 2); }
            @Override public void onError(String id, int code) { on(id, code == TextToSpeech.ERROR_NOT_INSTALLED_YET ? 3 : 2); }
        });
        for (int i = 0; i < n; i++) {
            int r = tts.speak(L[i], i == 0 ? TextToSpeech.QUEUE_FLUSH : TextToSpeech.QUEUE_ADD, new Bundle(), g + ":" + i);
            if (r != TextToSpeech.SUCCESS) {   // engine died (updated / killed): start fresh next time
                halt(app); list = null; ready = false;
                try { tts.shutdown(); } catch (Throwable ignored) {}
                tts = null; cb(-2); return;
            }
        }
    }

    /** opens the voice-data installer, else the phone's text-to-speech settings */
    static void data(Context c) {
        try { c.startActivity(new Intent("android.speech.tts.engine.INSTALL_TTS_DATA").setPackage(GOOGLE).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return; } catch (Throwable ignored) {}
        try { c.startActivity(new Intent("com.android.settings.TTS_SETTINGS").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Throwable ignored) {}
    }
}
