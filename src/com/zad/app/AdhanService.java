package com.zad.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.IntentFilter;
import android.content.Intent;
import android.media.AudioAttributes;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.media.RingtoneManager;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;

/** Plays the full adhan at prayer time (foreground service, alarm audio stream) with a «stop» button. */
public class AdhanService extends Service implements AudioManager.OnAudioFocusChangeListener {
    static volatile AdhanService inst;
    MediaPlayer mp;
    android.media.audiofx.LoudnessEnhancer le;   // «قوة الصوت» gain (Vol)
    volatile int savedAlarm = -1, raisedTo = -1;   // read by Vol.recover on the bridge thread
    volatile boolean ownRaise;                      // ignore the one VOLUME_CHANGED our raiseAlarm() causes
    AudioManager am;
    final Handler h = new Handler(Looper.getMainLooper());
    final Runnable cap = new Runnable() { public void run() { stopAll(); } };
    String pk = "", dk = "";
    boolean fade;
    float vol = 1f;
    /** Gradual volume: starts at 40% and rises to full over ~9 s. */
    final Runnable ramp = new Runnable() { public void run() {
        if (mp == null) return;
        vol = Math.min(1f, vol + 0.1f);
        try { mp.setVolume(vol, vol); } catch (Throwable ignored) {}
        if (vol < 1f) h.postDelayed(this, 1500);
    } };

    public static void start(Context c, String title, String text, boolean fajr, String go) { start(c, title, text, fajr, go, "", "", false, Adhan.keysPref(c)); }

    public static void start(Context c, String title, String text, boolean fajr, String go, String pk, String dk, boolean fade) { start(c, title, text, fajr, go, pk, dk, fade, Adhan.keysPref(c)); }

    public static void start(Context c, String title, String text, boolean fajr, String go, String pk, String dk, boolean fade, boolean keys) {
        Intent i = new Intent(c, AdhanService.class).setAction("play").putExtra("title", title).putExtra("text", text).putExtra("fajr", fajr).putExtra("go", go)
                .putExtra("pk", pk).putExtra("dk", dk).putExtra("fade", fade).putExtra("keys", keys);
        if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i); else c.startService(i);
    }

    public static void stop(Context c) {
        final AdhanService x = inst;
        if (x != null) new Handler(Looper.getMainLooper()).post(new Runnable() { public void run() { x.stopAll(); } });
    }

    public static boolean playing() { return inst != null; }

    @Override public IBinder onBind(Intent i) { return null; }

    @Override
    public int onStartCommand(Intent i, int f, int id) {
        if (i != null && "stop".equals(i.getAction())) { stopAll(); return START_NOT_STICKY; }
        inst = this;
        String title = i == null ? "حان وقت الصلاة" : i.getStringExtra("title");
        String text = i == null ? "" : i.getStringExtra("text");
        boolean fajr = i != null && i.getBooleanExtra("fajr", false);
        String go = i == null ? "pray" : i.getStringExtra("go");
        pk = i == null ? "" : i.getStringExtra("pk"); dk = i == null ? "" : i.getStringExtra("dk");
        fade = i != null && i.getBooleanExtra("fade", false);
        keys = i == null || i.getBooleanExtra("keys", true);
        nTitle = title; nText = text; nGo = go; ended = false; stopping = false;
        h.removeCallbacksAndMessages(null); fellBack = false;   // a 2nd adhan must not inherit the 1st one's cut-off/fade
        disarmKeys(); AdhanActivity.close();
        // post a fresh notification so the full-screen intent fires again (an update with onlyAlertOnce doesn't)
        try { stopForeground(true); ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).cancel(4343); } catch (Throwable ignored) {}
        foreground(build(title, text, go));
        raiseAlarm();
        play(Adhan.soundUri(this, fajr));
        if (keys) armKeys();
        return START_NOT_STICKY;
    }

    void play(Uri u) {
        try {
            Vol.release(le); le = null;
            if (mp != null) mp.release();
            mp = new MediaPlayer();
            mp.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
            mp.setWakeMode(this, PowerManager.PARTIAL_WAKE_LOCK);
            mp.setDataSource(this, u);
            le = Vol.attach(this, mp);
            mp.setOnCompletionListener(new MediaPlayer.OnCompletionListener() { public void onCompletion(MediaPlayer m) { stopAll(); } });
            mp.setOnErrorListener(new MediaPlayer.OnErrorListener() { public boolean onError(MediaPlayer m, int a, int b) { fallback(); return true; } });
            final MediaPlayer me = mp;
            // async prepare: a picked cloud file (Drive…) on a slow/offline network must not freeze the service (ANR) — 12 s timeout → default alarm sound
            final Runnable slow = new Runnable() { public void run() { if (mp == me && !started) fallback(); } };
            started = false;
            mp.setOnPreparedListener(new MediaPlayer.OnPreparedListener() { public void onPrepared(MediaPlayer m) {
                if (mp != me) return;
                h.removeCallbacks(slow); started = true;
                try {
                    am = (AudioManager) getSystemService(AUDIO_SERVICE);
                    am.requestAudioFocus(AdhanService.this, AudioManager.STREAM_ALARM, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT);
                    if (fade && !fellBack) { vol = 0.4f; m.setVolume(vol, vol); }
                    m.start();
                    if (fade && !fellBack) h.postDelayed(ramp, 1500);
                    h.postDelayed(cap, 6 * 60000L);
                } catch (Throwable t) { fallback(); }
            } });
            h.postDelayed(slow, 12000);
            mp.prepareAsync();
        } catch (Throwable t) { fallback(); }
    }
    volatile boolean started;

    /** «الأذان على أعلى صوت»: alarm stream to max for the adhan; restoreAlarm() puts the user's level back. */
    void raiseAlarm() {
        if (savedAlarm < 0) Vol.recover(this);           // a previous process died with the alarm raised
        if (savedAlarm >= 0 || !Vol.amax(this)) return;   // a 2nd adhan keeps the first saved level
        try {
            AudioManager a = (AudioManager) getSystemService(AUDIO_SERVICE);
            int cur = a.getStreamVolume(AudioManager.STREAM_ALARM), mx = a.getStreamMaxVolume(AudioManager.STREAM_ALARM);
            int to = mx > 1 ? mx - 1 : mx;   // one step below max so volume-up still changes it (= stops the adhan)
            if (cur >= to) return;
            savedAlarm = cur; raisedTo = to; ownRaise = true;
            Vol.p(this).edit().putInt("aSave", cur).putInt("aTo", to).apply();   // survives a killed process (Vol.recover)
            a.setStreamVolume(AudioManager.STREAM_ALARM, to, 0);
        } catch (Throwable t) { savedAlarm = -1; raisedTo = -1; ownRaise = false; try { Vol.p(this).edit().remove("aSave").remove("aTo").apply(); } catch (Throwable ignored) {} }
    }

    void restoreAlarm() {
        if (savedAlarm < 0) return;
        try {
            AudioManager a = (AudioManager) getSystemService(AUDIO_SERVICE);
            // only if still at our level (±1: a volume key press that stopped the adhan moves it one step)
            if (Math.abs(a.getStreamVolume(AudioManager.STREAM_ALARM) - raisedTo) <= 1) a.setStreamVolume(AudioManager.STREAM_ALARM, savedAlarm, 0);
        } catch (Throwable ignored) {}
        savedAlarm = -1; raisedTo = -1;
        try { Vol.p(this).edit().remove("aSave").remove("aTo").apply(); } catch (Throwable ignored) {}
    }

    boolean fellBack;
    void fallback() {
        if (fellBack) { stopAll(); return; }
        fellBack = true;
        Uri d = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM);
        if (d == null) d = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION);
        if (d == null) { stopAll(); return; }
        play(d);
        h.postDelayed(cap, 60000L);
    }

    @Override public void onAudioFocusChange(int f) {
        if (f == AudioManager.AUDIOFOCUS_LOSS || f == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) stopAll();
    }

    String nTitle, nText, nGo;
    boolean ended;

    Notification build(String title, String text, String go) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel ch = new NotificationChannel("adhan_play", "الأذان", NotificationManager.IMPORTANCE_HIGH);
            ch.setSound(null, null);
            nm.createNotificationChannel(ch);
            b = new Notification.Builder(this, "adhan_play");
        } else b = new Notification.Builder(this);
        int icon = getResources().getIdentifier("ic_stat", "drawable", getPackageName());
        PendingIntent stop = PendingIntent.getService(this, 90, new Intent(this, AdhanService.class).setAction("stop"), PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
        b.setSmallIcon(icon).setContentTitle(title).setContentText(text).setContentIntent(Alarm.openApp(this, go, 91))
         .setCategory(Notification.CATEGORY_ALARM).setVisibility(Notification.VISIBILITY_PUBLIC).setOnlyAlertOnce(true);
        if (!ended && keys) {
            Intent fs = new Intent(this, AdhanActivity.class).putExtra("title", title).putExtra("text", text)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_NO_USER_ACTION);
            b.setFullScreenIntent(PendingIntent.getActivity(this, 92, fs, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000), true);
        }
        if (!ended) b.setDeleteIntent(stop).addAction(new Notification.Action(android.R.drawable.ic_lock_silent_mode, "⏹ إيقاف الأذان", stop));
        else b.setAutoCancel(true);
        if (pk != null && !pk.isEmpty() && dk != null && !dk.isEmpty())
            b.addAction(new Notification.Action(android.R.drawable.checkbox_on_background, "✅ صليت", Alarm.doneIntent(this, pk, dk, 4343)));
        return b.build();
    }

    void foreground(Notification n) {
        try {
            if (Build.VERSION.SDK_INT >= 29)
                Service.class.getMethod("startForeground", int.class, Notification.class, int.class).invoke(this, 4343, n, 2 /* MEDIA_PLAYBACK */);
            else startForeground(4343, n);
        } catch (Throwable t) { try { startForeground(4343, n); } catch (Throwable ignored) {} }
    }

    boolean keys, stopping;
    BroadcastReceiver kr;
    PowerManager.WakeLock wl;
    long t0;
    boolean offAtStart, noFsi;   // screen was off when the adhan began / Android refuses the adhan screen over the lock

    /** Hardware buttons stop the adhan: power (screen off) and volume keys (when the full-screen adhan screen isn't in front). */
    void armKeys() {
        disarmKeys();
        t0 = SystemClock.elapsedRealtime();
        try { offAtStart = !((PowerManager) getSystemService(POWER_SERVICE)).isInteractive(); } catch (Throwable t) { offAtStart = false; }
        noFsi = !Adhan.fsiOk(this);
        try {
            PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
            // keep the screen from timing out while the adhan plays, so SCREEN_OFF means the power key (doesn't wake the screen itself)
            wl = pm.newWakeLock(PowerManager.SCREEN_DIM_WAKE_LOCK, "zad:adhankeys");
            wl.setReferenceCounted(false);
            wl.acquire(7 * 60000L);
        } catch (Throwable ignored) {}
        kr = new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) {
                if (inst != AdhanService.this || stopping || i == null) return;
                String a = i.getAction();
                if (Intent.ACTION_SCREEN_OFF.equals(a)) { stopAll(); return; }
                // locked phone without the adhan screen (Android 14 refused it): the power key only turns the screen ON → that stops it
                if (Intent.ACTION_SCREEN_ON.equals(a)) {
                    if (offAtStart && noFsi && AdhanActivity.cur == null && SystemClock.elapsedRealtime() - t0 > 3000) stopAll();
                    return;
                }
                if ("android.media.VOLUME_CHANGED_ACTION".equals(a)) {
                    int st = i.getIntExtra("android.media.EXTRA_VOLUME_STREAM_TYPE", -1);
                    int v = i.getIntExtra("android.media.EXTRA_VOLUME_STREAM_VALUE", -1), pv = i.getIntExtra("android.media.EXTRA_PREV_VOLUME_STREAM_VALUE", -1);
                    long dt = SystemClock.elapsedRealtime() - t0;
                    if (ownRaise && st == AudioManager.STREAM_ALARM && v == raisedTo) { ownRaise = false; return; }   // our own raiseAlarm()
                    if (st >= 2 && st <= 5 && v != pv && dt > 700) stopAll();
                }
            }
        };
        try {
            IntentFilter f = new IntentFilter(Intent.ACTION_SCREEN_OFF);
            f.addAction(Intent.ACTION_SCREEN_ON);
            f.addAction("android.media.VOLUME_CHANGED_ACTION");
            if (Build.VERSION.SDK_INT >= 33) registerReceiver(kr, f, null, null, 4 /* RECEIVER_NOT_EXPORTED */);
            else registerReceiver(kr, f);
        } catch (Throwable t) { kr = null; }
    }

    void disarmKeys() {
        try { if (kr != null) unregisterReceiver(kr); } catch (Throwable ignored) {}
        kr = null;
        try { if (wl != null && wl.isHeld()) wl.release(); } catch (Throwable ignored) {}
        wl = null;
    }

    void stopAll() {
        if (stopping) return;
        stopping = true;
        disarmKeys();
        AdhanActivity.close();
        h.removeCallbacksAndMessages(null);
        Vol.release(le); le = null;
        try { if (mp != null) mp.release(); } catch (Throwable ignored) {}
        mp = null;
        restoreAlarm();
        try { if (am != null) am.abandonAudioFocus(this); } catch (Throwable ignored) {}
        // leave the notification (without sound) so the user still sees the prayer time
        try {
            if (Build.VERSION.SDK_INT >= 24) stopForeground(Service.STOP_FOREGROUND_DETACH); else stopForeground(false);
            NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            // keep a silent copy with «✅ صليت» (without the stop button) so the prayer can still be logged
            if (nTitle != null && pk != null && !pk.isEmpty() && !Alarm.isDone(this, pk, dk)) { ended = true; nm.notify(4343, build(nTitle, nText, nGo)); }
            else nm.cancel(4343);
        } catch (Throwable ignored) {}
        inst = null;
        stopSelf();
    }

    @Override public void onDestroy() { if (inst == this) stopAll(); disarmKeys(); super.onDestroy(); }
}
