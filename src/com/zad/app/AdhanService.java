package com.zad.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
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

/** Plays the full adhan at prayer time (foreground service, alarm audio stream) with a «stop» button. */
public class AdhanService extends Service implements AudioManager.OnAudioFocusChangeListener {
    static volatile AdhanService inst;
    MediaPlayer mp;
    AudioManager am;
    final Handler h = new Handler(Looper.getMainLooper());
    final Runnable cap = new Runnable() { public void run() { stopAll(); } };
    String pk = "", dk = "";
    boolean fade;
    float vol = 1f;
    /** Gradual volume: starts at 15% and rises to full over ~25 s. */
    final Runnable ramp = new Runnable() { public void run() {
        if (mp == null) return;
        vol = Math.min(1f, vol + 0.05f);
        try { mp.setVolume(vol, vol); } catch (Throwable ignored) {}
        if (vol < 1f) h.postDelayed(this, 1500);
    } };

    public static void start(Context c, String title, String text, boolean fajr, String go) { start(c, title, text, fajr, go, "", "", false); }

    public static void start(Context c, String title, String text, boolean fajr, String go, String pk, String dk, boolean fade) {
        Intent i = new Intent(c, AdhanService.class).setAction("play").putExtra("title", title).putExtra("text", text).putExtra("fajr", fajr).putExtra("go", go)
                .putExtra("pk", pk).putExtra("dk", dk).putExtra("fade", fade);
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
        nTitle = title; nText = text; nGo = go;
        h.removeCallbacksAndMessages(null); fellBack = false;   // a 2nd adhan must not inherit the 1st one's cut-off/fade
        foreground(build(title, text, go));
        play(Adhan.soundUri(this, fajr));
        return START_NOT_STICKY;
    }

    void play(Uri u) {
        try {
            if (mp != null) mp.release();
            mp = new MediaPlayer();
            mp.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
            mp.setWakeMode(this, PowerManager.PARTIAL_WAKE_LOCK);
            mp.setDataSource(this, u);
            mp.setOnCompletionListener(new MediaPlayer.OnCompletionListener() { public void onCompletion(MediaPlayer m) { stopAll(); } });
            mp.setOnErrorListener(new MediaPlayer.OnErrorListener() { public boolean onError(MediaPlayer m, int a, int b) { fallback(); return true; } });
            mp.prepare();
            am = (AudioManager) getSystemService(AUDIO_SERVICE);
            am.requestAudioFocus(this, AudioManager.STREAM_ALARM, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT);
            if (fade && !fellBack) { vol = 0.15f; mp.setVolume(vol, vol); }
            mp.start();
            if (fade && !fellBack) h.postDelayed(ramp, 1500);
            h.postDelayed(cap, 6 * 60000L);
        } catch (Throwable t) { fallback(); }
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

    void stopAll() {
        h.removeCallbacksAndMessages(null);
        try { if (mp != null) mp.release(); } catch (Throwable ignored) {}
        mp = null;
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

    @Override public void onDestroy() { if (inst == this) stopAll(); super.onDestroy(); }
}
