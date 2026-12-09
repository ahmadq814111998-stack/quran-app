package com.zad.app;

import android.app.Activity;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Full-screen adhan screen (over the lock screen): any volume key or the big button stops the adhan. */
public class AdhanActivity extends Activity {
    static volatile AdhanActivity cur;

    static void close() {
        final AdhanActivity a = cur;
        if (a != null) a.runOnUiThread(new Runnable() { public void run() { try { a.finish(); } catch (Throwable ignored) {} } });
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (!AdhanService.playing()) { finish(); return; }
        cur = this;
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        Window w = getWindow();
        if (Build.VERSION.SDK_INT >= 27) { setShowWhenLocked(true); setTurnScreenOn(true); }
        else w.addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED | WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        float d = getResources().getDisplayMetrics().density;
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(Gravity.CENTER);
        l.setBackgroundColor(Color.rgb(14, 61, 46));
        l.setPadding((int) (24 * d), (int) (24 * d), (int) (24 * d), (int) (24 * d));
        l.setLayoutDirection(View.LAYOUT_DIRECTION_RTL);

        String title = getIntent().getStringExtra("title"), text = getIntent().getStringExtra("text");
        l.addView(tv("🕌", 64, Color.WHITE, d));
        l.addView(tv(title == null ? "حان وقت الصلاة" : title, 26, Color.WHITE, d));
        if (text != null && !text.isEmpty()) l.addView(tv(text, 17, Color.rgb(230, 210, 150), d));

        Button stop = new Button(this);
        stop.setText("⏹ إيقاف الأذان");
        stop.setTextSize(22);
        stop.setTextColor(Color.rgb(14, 61, 46));
        stop.setAllCaps(false);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.rgb(230, 210, 150)); bg.setCornerRadius(40 * d);
        stop.setBackground(bg);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, (int) (72 * d));
        lp.topMargin = (int) (48 * d);
        stop.setLayoutParams(lp);
        stop.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { stopAdhan(); } });
        l.addView(stop);
        l.addView(tv("زر الصوت (فوق أو تحت) أو زر الطاقة يوقف الأذان", 15, Color.rgb(200, 220, 210), d));
        setContentView(l);
    }

    TextView tv(String s, int sp, int c, float d) {
        TextView t = new TextView(this);
        t.setText(s); t.setTextSize(sp); t.setTextColor(c); t.setGravity(Gravity.CENTER);
        t.setPadding(0, (int) (10 * d), 0, (int) (10 * d));
        return t;
    }

    void stopAdhan() { AdhanService.stop(this); finish(); }

    static boolean isStopKey(int k) {
        return k == KeyEvent.KEYCODE_VOLUME_UP || k == KeyEvent.KEYCODE_VOLUME_DOWN || k == KeyEvent.KEYCODE_VOLUME_MUTE
            || k == KeyEvent.KEYCODE_HEADSETHOOK || k == KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE;
    }

    @Override public boolean onKeyDown(int k, KeyEvent e) { if (isStopKey(k)) { stopAdhan(); return true; } return super.onKeyDown(k, e); }
    @Override public boolean onKeyUp(int k, KeyEvent e) { if (isStopKey(k)) return true; return super.onKeyUp(k, e); }

    @Override public void onBackPressed() { stopAdhan(); }
    @Override protected void onResume() { super.onResume(); if (!AdhanService.playing()) finish(); }
    @Override protected void onDestroy() { if (cur == this) cur = null; super.onDestroy(); }
}
