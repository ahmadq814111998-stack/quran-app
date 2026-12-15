package com.zad.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.media.AudioManager;
import android.media.MediaMetadata;
import android.media.MediaPlayer;
import android.media.session.MediaSession;
import android.media.session.PlaybackState;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;

import org.json.JSONArray;
import org.json.JSONObject;

/** Per-ayah Quran playback that keeps going with the screen off (foreground media service). */
public class AudioService extends Service implements MediaPlayer.OnCompletionListener, MediaPlayer.OnPreparedListener,
        MediaPlayer.OnErrorListener, AudioManager.OnAudioFocusChangeListener {

    public static volatile Sink sink;
    static volatile AudioService inst;
    static final Handler MAIN = new Handler(Looper.getMainLooper());

    String rec = "Alafasy_128kbps", recName = "";
    int[] counts = new int[0];
    String[] names = new String[0];
    int s, a, es, ea, startS, startA, rep = 1, repLeft = 1, rr = 1, rrLeft = 1, gapMs = 0;
    float spd = 1f;
    boolean bas, paused, prepared, sleepSurahEnd, transientLoss;
    String single = null, title1 = "";
    // 2.77 playlist («الذنوب الكبيرة»): list = [{u:url}|{s,a}, t:title], li = current item; every item plays as `single`
    JSONArray list = null; int li = 0, badItems = 0;
    long sleepAt = 0;
    MediaPlayer mp;
    android.media.audiofx.LoudnessEnhancer le;   // «قوة الصوت» gain (Vol)
    MediaSession ms;
    AudioManager am;
    final Handler h = new Handler(Looper.getMainLooper());
    final Runnable sleepR = new Runnable() { public void run() { stopAll(); } };
    final Runnable nextR = new Runnable() { public void run() { startAyah(); } };
    // 2.67: a streamed dua that drops mid-way (network hiccup / server closes the connection) resumes where it stopped
    int drops = 0, retries = 0, resumeMs = 0, lastPos = 0, lastDur = 0;
    android.net.wifi.WifiManager.WifiLock wifi;
    final Runnable retryR = new Runnable() { public void run() { if (mp != null) startAyah(); } };
    final Runnable posR = new Runnable() { public void run() {
        try { if (mp != null && prepared && mp.isPlaying()) { lastPos = mp.getCurrentPosition(); int d = mp.getDuration(); if (d > 0) lastDur = d; if (retries > 0 && lastPos > resumeMs0 + 60000) retries = 0; } } catch (Exception ignored) {}
        if (single != null) h.postDelayed(this, 2000);
    } };
    int resumeMs0 = 0;
    final BroadcastReceiver noisy = new BroadcastReceiver() {
        @Override public void onReceive(Context c, Intent i) { if (!paused) togglePause(); }
    };

    // ---------- static API used by Bridge.smali ----------
    public static void play(Context c, String json) {
        Intent i = new Intent(c, AudioService.class).setAction("play").putExtra("j", json);
        if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i); else c.startService(i);
    }

    public static void ctl(final String cmd) {
        MAIN.post(new Runnable() { public void run() { AudioService x = inst; if (x != null) x.handle(cmd); } });
    }

    public static String state() {
        AudioService x = inst;
        if (x == null) return "{\"on\":false}";
        try {
            JSONObject o = new JSONObject();
            o.put("on", true); o.put("paused", x.paused); o.put("s", x.s); o.put("a", x.a); o.put("single", x.single != null); o.put("drops", x.drops);
            if (x.list != null) { o.put("list", true); o.put("li", x.li); }
            try { if (x.mp != null && x.prepared) { o.put("pos", x.mp.getCurrentPosition()); o.put("dur", x.mp.getDuration()); }
                  else if (x.single != null) { o.put("pos", Math.max(x.resumeMs, x.lastPos)); o.put("dur", x.lastDur); o.put("buf", x.retries > 0); } } catch (Exception ignored) {}
            o.put("sleep", x.sleepSurahEnd ? -1 : (x.sleepAt > 0 ? Math.max(0, (x.sleepAt - System.currentTimeMillis()) / 60000 + 1) : 0));
            return o.toString();
        } catch (Exception e) { return "{\"on\":false}"; }
    }

    static void js(String code) {
        final Sink k = sink;
        if (k == null) return;
        final String cd = code;
        // WebView must be touched on the UI thread (calls from download threads were silently dropped)
        if (Looper.myLooper() == Looper.getMainLooper()) { try { k.js(cd); } catch (Throwable ignored) {} return; }
        new Handler(Looper.getMainLooper()).post(new Runnable() { public void run() { try { k.js(cd); } catch (Throwable ignored) {} } });
    }

    // ---------- service ----------
    @Override public IBinder onBind(Intent i) { return null; }

    @Override
    public int onStartCommand(Intent i, int flags, int id) {
        inst = this;
        String act = i == null ? null : i.getAction();
        if ("play".equals(act)) {
            foreground();   // must be first after startForegroundService(), even if the request is bad
            try { load(new JSONObject(i.getStringExtra("j"))); } catch (Exception e) { stopAll(); return START_NOT_STICKY; }
            startAyah();
        } else if (act != null) {
            if (mp == null) { stopSelf(); return START_NOT_STICKY; }
            handle(act);
        }
        return START_NOT_STICKY;
    }

    void load(JSONObject o) throws Exception {
        rec = o.optString("rec", rec); recName = o.optString("recName", "");
        single = o.has("url") ? o.getString("url") : null; title1 = o.optString("title", "");
        list = o.optJSONArray("list"); badItems = 0;
        if (list != null) { li = Math.max(0, Math.min(o.optInt("i", 0), list.length() - 1)); pickItem(); }
        drops = 0; retries = 0; resumeMs = 0; resumeMs0 = 0; lastPos = 0; lastDur = 0;
        h.removeCallbacks(retryR); h.removeCallbacks(posR);
        if (single != null) h.postDelayed(posR, 2000);
        wifiLock(list != null || single == null || single.startsWith("http"));
        JSONArray c = o.optJSONArray("counts"); if (c != null) { counts = new int[c.length()]; for (int k = 0; k < c.length(); k++) counts[k] = c.getInt(k); }
        JSONArray n = o.optJSONArray("names"); if (n != null) { names = new String[n.length()]; for (int k = 0; k < n.length(); k++) names[k] = n.getString(k); }
        s = startS = o.optInt("s", 1); a = startA = o.optInt("a", 1);
        es = o.optInt("es", 0); ea = o.optInt("ea", 0);
        rep = o.optInt("rep", 1); repLeft = rep;
        rr = o.optInt("rr", 1); rrLeft = rr;
        gapMs = o.optInt("gap", 0) * 1000;
        spd = (float) o.optDouble("spd", 1.0);
        bas = single == null && (a == 1 && s != 1 && s != 9) && o.optBoolean("bas", true);
        paused = false;
        setSleep(o.optInt("sleep", 0));
        if (am == null) {
            am = (AudioManager) getSystemService(AUDIO_SERVICE);
            try { registerReceiver(noisy, new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY)); } catch (Exception ignored) {}
        }
        am.requestAudioFocus(this, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN);
        if (ms == null) {
            ms = new MediaSession(this, "zad");
            ms.setFlags(MediaSession.FLAG_HANDLES_MEDIA_BUTTONS | MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS);
            ms.setCallback(new MediaSession.Callback() {
                @Override public void onPlay() { if (paused) togglePause(); }
                @Override public void onPause() { if (!paused) togglePause(); }
                @Override public void onSkipToNext() { skip(1); }
                @Override public void onSkipToPrevious() { skip(-1); }
                @Override public void onStop() { stopAll(); }
            });
            ms.setActive(true);
        }
    }

    /** current playlist item → single/title1 (verses use the chosen reciter, downloaded file first) */
    void pickItem() throws Exception {
        JSONObject x = list.getJSONObject(li);
        single = x.has("s") ? url(x.getInt("s"), x.getInt("a")) : x.getString("u");
        title1 = x.optString("t", title1);
    }

    /** play playlist item k; false when there is none */
    boolean goItem(int k) {
        if (list == null || k < 0 || k >= list.length()) return false;
        h.removeCallbacks(retryR);
        retries = 0; resumeMs = 0; resumeMs0 = 0; lastPos = 0; lastDur = 0;
        li = k;
        try { pickItem(); } catch (Exception e) { return false; }
        wifiLock(true);
        js("window.onQItem&&onQItem(" + li + ")");
        startAyah();
        return true;
    }

    void wifiLock(boolean on) {
        try {
            if (on) {
                if (wifi == null) { wifi = ((android.net.wifi.WifiManager) getApplicationContext().getSystemService(WIFI_SERVICE)).createWifiLock(3, "zad:aud"); wifi.setReferenceCounted(false); }
                if (!wifi.isHeld()) wifi.acquire();
            } else if (wifi != null && wifi.isHeld()) wifi.release();
        } catch (Throwable ignored) {}
    }

    void setSleep(int m) {
        h.removeCallbacks(sleepR);
        sleepSurahEnd = m == -1;
        sleepAt = 0;
        if (m > 0) { sleepAt = System.currentTimeMillis() + m * 60000L; h.postDelayed(sleepR, m * 60000L); }
    }

    void handle(String cmd) {
        if ("toggle".equals(cmd)) togglePause();
        else if ("next".equals(cmd)) skip(1);
        else if ("prev".equals(cmd)) skip(-1);
        else if ("stop".equals(cmd)) stopAll();
        else if (cmd.startsWith("sleep:")) { try { setSleep(Integer.parseInt(cmd.substring(6))); } catch (Exception ignored) {} }
        else if (cmd.startsWith("seek:")) { try { int v = Integer.parseInt(cmd.substring(5)); if (mp != null && prepared) mp.seekTo(v); else if (single != null && retries > 0) { resumeMs = resumeMs0 = lastPos = v; } } catch (Exception ignored) {} }
        else if (cmd.startsWith("spd:")) { try { spd = Float.parseFloat(cmd.substring(4)); applySpeed(); } catch (Exception ignored) {} }
    }

    String url(int ss, int aa) {
        String loc = QDl.local(this, rec, ss, aa);
        if (loc != null) return loc;
        return "https://everyayah.com/data/" + rec + "/" + String.format(java.util.Locale.US, "%03d%03d", ss, aa) + ".mp3";
    }

    void startAyah() {
        h.removeCallbacks(nextR); h.removeCallbacks(repR);
        try {
            if (mp == null) {
                mp = new MediaPlayer();
                mp.setAudioStreamType(AudioManager.STREAM_MUSIC);
                mp.setWakeMode(this, PowerManager.PARTIAL_WAKE_LOCK);
                mp.setOnCompletionListener(this); mp.setOnPreparedListener(this); mp.setOnErrorListener(this);
                Vol.release(le); le = Vol.attach(this, mp);   // reset() keeps the session, so one enhancer per player
            } else mp.reset();
            prepared = false;
            if (single != null && (single.startsWith("content:") || single.startsWith("file:"))) mp.setDataSource(this, android.net.Uri.parse(single));
            else mp.setDataSource(single != null ? single : (bas ? url(1, 1) : url(s, a)));
            mp.prepareAsync();
        } catch (Exception e) {
            if (list != null && ++badItems < 3 && goItem(li + 1)) return;   // e.g. a downloaded clip that was deleted meanwhile
            js("window.onQErr&&onQErr()"); stopAll(); return;
        }
        if (!bas && single == null) js("window.onQAyah&&onQAyah(" + s + "," + a + ")");
        refresh();
    }

    void applySpeed() {
        if (mp == null || !prepared || Build.VERSION.SDK_INT < 23) return;
        try {
            boolean wasPlaying = mp.isPlaying();
            mp.setPlaybackParams(mp.getPlaybackParams().setSpeed(spd));
            if (!wasPlaying || paused) mp.pause();
        } catch (Exception ignored) {}
    }

    @Override public void onPrepared(MediaPlayer m) {
        prepared = true;
        if (resumeMs > 0) {
            final int to = resumeMs; resumeMs = 0;
            m.setOnSeekCompleteListener(new MediaPlayer.OnSeekCompleteListener() { public void onSeekComplete(MediaPlayer x) {
                x.setOnSeekCompleteListener(null);
                if (x == mp && !paused) { try { x.start(); } catch (Exception ignored) {} if (spd != 1f) applySpeed(); }
            } });
            try { m.seekTo(to); return; } catch (Exception e) { m.setOnSeekCompleteListener(null); }
        }
        if (paused) return;
        m.start();
        if (spd != 1f) applySpeed();
    }

    @Override public void onCompletion(MediaPlayer m) {
        if (single != null) { if (!streamRetry(m, false)) { badItems = 0; if (!goItem(li + 1)) stopAll(); } return; }
        if (bas) { bas = false; startAyah(); return; }
        if (rep == 0 || repLeft > 1) {               // repeat this ayah
            if (repLeft > 1) repLeft--;
            h.postDelayed(repR, 250);
            return;
        }
        repLeft = rep;
        if (sleepSurahEnd && s <= counts.length && a >= counts[s - 1]) { stopAll(); return; }
        if (es > 0 && s == es && a == ea) {          // end of the chosen range
            if (rr == 0 || rrLeft > 1) {
                if (rrLeft > 1) rrLeft--;
                s = startS; a = startA; bas = false;
                h.postDelayed(nextR, Math.max(300, gapMs));
                return;
            }
            stopAll(); return;
        }
        a++;
        if (s <= counts.length && a > counts[s - 1]) { s++; a = 1; }
        if (s > 114) { stopAll(); return; }
        bas = (a == 1 && s != 1 && s != 9);
        startAyah();
    }

    /** Early end of a streamed single track → reopen the URL and seek back (≤6 tries, reset after 1 min of good play). */
    boolean streamRetry(MediaPlayer m, boolean err) {
        if (single == null || !single.startsWith("http") || retries >= 6) return false;
        int pos = lastPos, dur = lastDur;
        try { if (prepared) { pos = Math.max(pos, m.getCurrentPosition()); int d = m.getDuration(); if (d > 0) dur = d; } } catch (Exception ignored) {}
        if (dur > 0 && pos >= dur - (list != null ? Math.min(4000, dur / 10 + 300) : 4000)) return false;     // really finished
        if (dur <= 0 && !err) return false;                 // unknown length: only an error means a drop
        if (pos <= 0 && err && retries >= (list != null ? 5 : 2)) return false;  // never started: bad link, give up sooner
        if (retries > 0 && pos <= resumeMs0 + 5000 && !(list != null && err)) return false;  // no progress since last retry (VBR duration estimate past the real end)
        retries++; drops++;
        lastPos = pos; if (dur > 0) lastDur = dur;
        resumeMs = Math.max(0, pos - 2000); resumeMs0 = resumeMs;
        prepared = false;
        h.removeCallbacks(retryR); h.postDelayed(retryR, 1500L * retries);
        refresh();
        return true;
    }

    @Override public boolean onError(MediaPlayer m, int what, int extra) {
        if (streamRetry(m, true)) return true;
        // playlist: one dead item must not end the book, but stop after 3 in a row (no internet)
        if (list != null && ++badItems < 3 && goItem(li + 1)) return true;
        js("window.onQErr&&onQErr()");
        stopAll();
        return true;
    }

    final Runnable repR = new Runnable() { public void run() { if (mp != null && !paused) { mp.seekTo(0); mp.start(); } } };

    void skip(int d) {
        if (list != null) {
            int pos = 0; try { if (mp != null && prepared) pos = mp.getCurrentPosition(); } catch (Exception ignored) {}
            paused = false; badItems = 0;
            if (d < 0 && pos > 3000) goItem(li);
            else if (!goItem(li + d)) { if (d > 0) { stopAll(); return; } goItem(0); }
            if (mp != null) js("window.onQState&&onQState('play')");
            return;
        }
        if (single != null) { try { if (mp != null && prepared) mp.seekTo(Math.max(0, mp.getCurrentPosition() + d * 15000)); } catch (Exception ignored) {} return; }
        bas = false; repLeft = rep;
        if (d > 0) { a++; if (s >= 1 && s <= counts.length && a > counts[s - 1]) { s++; a = 1; } if (s > 114) { stopAll(); return; } }
        else { a--; if (a < 1) { s--; if (s < 1) { s = 1; a = 1; } else a = s <= counts.length ? counts[s - 1] : 1; } }
        paused = false;
        startAyah();
    }

    void togglePause() {
        if (mp == null) return;
        paused = !paused;
        try {
            if (paused) { if (mp.isPlaying()) mp.pause(); wifiLock(false); }
            else { wifiLock(list != null || single == null || single.startsWith("http")); am.requestAudioFocus(this, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN); if (prepared) mp.start(); }
        } catch (Exception ignored) {}
        js("window.onQState&&onQState('" + (paused ? "pause" : "play") + "')");
        refresh();
    }

    @Override public void onAudioFocusChange(int f) {
        if (f == AudioManager.AUDIOFOCUS_LOSS) { if (!paused) togglePause(); }
        else if (f == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) { if (!paused) { transientLoss = true; togglePause(); } }
        else if (f == AudioManager.AUDIOFOCUS_GAIN) { if (paused && transientLoss) { transientLoss = false; togglePause(); } }
    }

    void stopAll() {
        h.removeCallbacksAndMessages(null);
        wifiLock(false); wifi = null;
        Vol.release(le); le = null;
        try { if (mp != null) { mp.release(); } } catch (Exception ignored) {}
        mp = null;
        try { if (am != null) am.abandonAudioFocus(this); } catch (Exception ignored) {}
        try { unregisterReceiver(noisy); } catch (Exception ignored) {}
        am = null;
        try { if (ms != null) { ms.setActive(false); ms.release(); } } catch (Exception ignored) {}
        ms = null;
        try { stopForeground(true); } catch (Exception ignored) {}
        inst = null;
        js("window.onQState&&onQState('stop')");
        stopSelf();
    }

    @Override public void onDestroy() { if (inst == this) stopAll(); super.onDestroy(); }

    // ---------- notification + lock screen ----------
    PendingIntent act(String a2, int code) {
        Intent i = new Intent(this, AudioService.class).setAction(a2);
        return PendingIntent.getService(this, code, i, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
    }

    Notification build() {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel ch = new NotificationChannel("play", "تلاوة القرآن", NotificationManager.IMPORTANCE_LOW);
            ch.setShowBadge(false);
            nm.createNotificationChannel(ch);
            b = new Notification.Builder(this, "play");
        } else b = new Notification.Builder(this);
        String title = single != null ? title1 : ((s >= 1 && s <= names.length) ? "سورة " + names[s - 1] : "القرآن الكريم");
        String text = single != null ? recName : "آية " + a + (recName.isEmpty() ? "" : " · " + recName);
        if (sleepSurahEnd) text += " · ⏲ نهاية السورة";
        else if (sleepAt > 0) text += " · ⏲ " + Math.max(1, (sleepAt - System.currentTimeMillis()) / 60000 + 1) + " د";
        Intent open = new Intent().setClassName(getPackageName(), "com.zad.app.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent pi = PendingIntent.getActivity(this, 80, open, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
        int icon = getResources().getIdentifier("ic_stat", "drawable", getPackageName());
        b.setSmallIcon(icon).setContentTitle(title).setContentText(text).setContentIntent(pi)
         .setOngoing(!paused).setShowWhen(false).setVisibility(Notification.VISIBILITY_PUBLIC)
         .addAction(new Notification.Action(android.R.drawable.ic_media_previous, "السابقة", act("prev", 81)))
         .addAction(new Notification.Action(paused ? android.R.drawable.ic_media_play : android.R.drawable.ic_media_pause, paused ? "تشغيل" : "إيقاف مؤقت", act("toggle", 82)))
         .addAction(new Notification.Action(android.R.drawable.ic_media_next, "التالية", act("next", 83)))
         .addAction(new Notification.Action(android.R.drawable.ic_menu_close_clear_cancel, "إغلاق", act("stop", 84)));
        Notification.MediaStyle st = new Notification.MediaStyle().setShowActionsInCompactView(0, 1, 2);
        if (ms != null) st.setMediaSession(ms.getSessionToken());
        b.setStyle(st);
        return b.build();
    }

    void foreground() {
        Notification n = build();
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                Service.class.getMethod("startForeground", int.class, Notification.class, int.class).invoke(this, 4242, n, 2 /* MEDIA_PLAYBACK */);
            } else startForeground(4242, n);
        } catch (Throwable t) {
            try { startForeground(4242, n); } catch (Throwable ignored) {}
        }
    }

    void refresh() {
        if (ms != null) {
            try {
                String title = single != null ? title1 : ((s >= 1 && s <= names.length) ? "سورة " + names[s - 1] + " — آية " + a : "القرآن الكريم");
                ms.setMetadata(new MediaMetadata.Builder().putString(MediaMetadata.METADATA_KEY_TITLE, title)
                        .putString(MediaMetadata.METADATA_KEY_ARTIST, recName).build());
                ms.setPlaybackState(new PlaybackState.Builder()
                        .setActions(PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_PLAY_PAUSE
                                | PlaybackState.ACTION_SKIP_TO_NEXT | PlaybackState.ACTION_SKIP_TO_PREVIOUS | PlaybackState.ACTION_STOP)
                        .setState(paused ? PlaybackState.STATE_PAUSED : PlaybackState.STATE_PLAYING, PlaybackState.PLAYBACK_POSITION_UNKNOWN, spd).build());
            } catch (Exception ignored) {}
        }
        try { ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).notify(4242, build()); } catch (Exception ignored) {}
    }
}
