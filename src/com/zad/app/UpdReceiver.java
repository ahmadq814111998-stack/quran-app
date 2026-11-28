package com.zad.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;

/** Periodic update check (scheduled by Updater.schedule) + re-schedule after boot / app update. */
public class UpdReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(final Context c, Intent i) {
        String a = i.getAction();
        Updater.schedule(c);
        if (!"com.zad.app.UPDCHECK".equals(a)) return;
        final PendingResult pr = goAsync();
        new Thread(new Runnable() { public void run() {
            try {
                Updater.check(c);
                SharedPreferences sp = c.getSharedPreferences("upd", 0);
                if ("available".equals(Updater.state) && !Updater.latestName.equals(sp.getString("notified", ""))) {
                    sp.edit().putString("notified", Updater.latestName).apply();
                    notifyNew(c);
                }
            } catch (Throwable ignored) {
            } finally { pr.finish(); }
        } }).start();
    }

    static void notifyNew(Context c) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            nm.createNotificationChannel(new NotificationChannel("upd", "التحديثات", NotificationManager.IMPORTANCE_DEFAULT));
            b = new Notification.Builder(c, "upd");
        } else b = new Notification.Builder(c);
        int icon = c.getResources().getIdentifier("ic_stat", "drawable", c.getPackageName());
        Intent open = new Intent().setClassName(c.getPackageName(), "com.zad.app.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent pi = PendingIntent.getActivity(c, 78, open, PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
        String text = Updater.notes.isEmpty() ? "اضغط وحدّث" : Updater.notes;
        b.setSmallIcon(icon).setContentTitle("🔄 في تحديث جديد لزاد " + Updater.latestName).setContentText(text)
         .setStyle(new Notification.BigTextStyle().bigText(text)).setAutoCancel(true).setContentIntent(pi);
        nm.notify(9001, b.build());
    }
}
