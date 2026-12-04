package com.zad.app;

import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.RecognitionListener;
import android.speech.SpeechRecognizer;

import org.json.JSONObject;

import java.util.ArrayList;

/**
 * Experimental listening modes for تسميع (tried from the mic-test screen first).
 * mode 1 = like Native.recStart (2.5 s silence ends a chunk)
 * mode 2 = long silence (5 s) → fewer restarts
 * mode 3 = segmented session (Android 13+): one session, a result per pause, no restart
 * mode 4 = segmented session on the on-device recogniser (Android 13+, needs the offline Arabic pack)
 * JS callbacks: onSpeechReady(), onSpeechEnd(), onSpeechPart(t), onSpeech(t), onSpeechSeg(t), onSpeechSegEnd(), onSpeechErr(code)
 * (t = alternatives joined by \u0001). Error -3 = mode not supported on this phone.
 */
public class Rec {
    static final Handler H = new Handler(Looper.getMainLooper());
    static SpeechRecognizer sr;
    static int curMode;

    static void js(String s) { AudioService.js(s); }
    static String q(String s) { return JSONObject.quote(s == null ? "" : s); }

    static String joined(Bundle b) {
        if (b == null) return "";
        ArrayList<String> l = b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
        if (l == null || l.isEmpty()) return "";
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < l.size(); i++) { if (i > 0) sb.append('\u0001'); sb.append(l.get(i)); }
        return sb.toString();
    }

    static ArrayList<String> hints;

    public static void start(final Context c, final int mode) { start(c, mode, null); }

    /** hints = phrases separated by \n (the ayat about to be recited) → EXTRA_BIASING_STRINGS (Android 13+; ignored where unsupported) */
    public static void start(final Context c, final int mode, final String h) {
        H.post(new Runnable() { public void run() {
            hints = null;
            if (h != null && h.length() > 0) { hints = new ArrayList<String>(); for (String x : h.split("\n")) { x = x.trim(); if (x.length() > 0 && hints.size() < 60) hints.add(x); } }
            startNow(c, mode);
        } });
    }

    static void startNow(Context c, int mode) {
        try {
            if (Build.VERSION.SDK_INT >= 23 && c.checkSelfPermission("android.permission.RECORD_AUDIO") != 0) { js("window.onSpeechErr&&onSpeechErr(9)"); return; }
            boolean seg = mode >= 3;
            if (seg && Build.VERSION.SDK_INT < 33) { js("window.onSpeechErr&&onSpeechErr(-3)"); return; }
            if (sr == null || curMode != mode) {
                destroy();
                if (mode == 4) {
                    Object ok = SpeechRecognizer.class.getMethod("isOnDeviceRecognitionAvailable", Context.class).invoke(null, c);
                    if (!Boolean.TRUE.equals(ok)) { js("window.onSpeechErr&&onSpeechErr(-3)"); return; }
                    sr = (SpeechRecognizer) SpeechRecognizer.class.getMethod("createOnDeviceSpeechRecognizer", Context.class).invoke(null, c);
                } else sr = SpeechRecognizer.createSpeechRecognizer(c);
                curMode = mode;
                sr.setRecognitionListener(new L());
            }
            Intent in = new Intent("android.speech.action.RECOGNIZE_SPEECH");
            in.putExtra("android.speech.extra.LANGUAGE_MODEL", "free_form");
            in.putExtra("android.speech.extra.LANGUAGE", "ar-SA");
            in.putExtra("android.speech.extra.LANGUAGE_PREFERENCE", "ar-SA");
            in.putExtra("calling_package", c.getPackageName());
            in.putExtra("android.speech.extra.PARTIAL_RESULTS", true);
            in.putExtra("android.speech.extra.MAX_RESULTS", 5);
            long sil = mode == 2 ? 5000L : seg ? 60000L : 2500L;
            in.putExtra("android.speech.extras.SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS", sil);
            in.putExtra("android.speech.extras.SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS", sil);
            if (hints != null && !hints.isEmpty()) in.putStringArrayListExtra("android.speech.extra.BIASING_STRINGS", hints);
            if (seg) in.putExtra("android.speech.extra.SEGMENTED_SESSION", "android.speech.extras.SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS");
            sr.startListening(in);
        } catch (Throwable t) {
            js("window.onSpeechErr&&onSpeechErr(-2," + q(String.valueOf(t)) + ")");
        }
    }

    public static void stop() {
        H.post(new Runnable() { public void run() { try { if (sr != null) sr.cancel(); } catch (Throwable ignored) {} } });
    }

    static void destroy() {
        try { if (sr != null) { sr.cancel(); sr.destroy(); } } catch (Throwable ignored) {}
        sr = null;
    }

    static class L implements RecognitionListener {
        public void onReadyForSpeech(Bundle b) { js("window.onSpeechReady&&onSpeechReady()"); }
        public void onBeginningOfSpeech() {}
        public void onRmsChanged(float v) {}
        public void onBufferReceived(byte[] b) {}
        public void onEndOfSpeech() { js("window.onSpeechEnd&&onSpeechEnd()"); }
        public void onError(int e) { js("window.onSpeechErr&&onSpeechErr(" + e + ")"); }
        public void onResults(Bundle b) { js("window.onSpeech&&onSpeech(" + q(joined(b)) + ")"); }
        public void onPartialResults(Bundle b) { js("window.onSpeechPart&&onSpeechPart(" + q(joined(b)) + ")"); }
        public void onEvent(int t, Bundle b) {}
        // Android 13+ (API 33) — called by the framework even though we compile against an older android.jar
        public void onSegmentResults(Bundle b) { js("window.onSpeechSeg&&onSpeechSeg(" + q(joined(b)) + ")"); }
        public void onEndOfSegmentedSession() { js("window.onSpeechSegEnd&&onSpeechSegEnd()"); }
    }
}
