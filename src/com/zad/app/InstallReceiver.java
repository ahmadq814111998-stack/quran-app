package com.zad.app;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.widget.Toast;

public class InstallReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        int st = i.getIntExtra(PackageInstaller.EXTRA_STATUS, -999);
        if (st == PackageInstaller.STATUS_PENDING_USER_ACTION) {
            Intent confirm = i.getParcelableExtra(Intent.EXTRA_INTENT);
            if (confirm != null) {
                confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                try { c.startActivity(confirm); } catch (Throwable t) { Updater.state = "error"; Updater.err = "افتح التطبيق واضغط حدّث مرة ثانية"; }
                // Android 10+ silently blocks activity starts from the background → also offer it as a notification
                try {
                    android.app.NotificationManager nm = (android.app.NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
                    android.app.Notification.Builder b;
                    if (android.os.Build.VERSION.SDK_INT >= 26) { nm.createNotificationChannel(new android.app.NotificationChannel("upd", "التحديثات", android.app.NotificationManager.IMPORTANCE_HIGH)); b = new android.app.Notification.Builder(c, "upd"); }
                    else b = new android.app.Notification.Builder(c);
                    android.app.PendingIntent pi = android.app.PendingIntent.getActivity(c, 79, confirm, android.app.PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000);
                    b.setSmallIcon(c.getResources().getIdentifier("ic_stat", "drawable", c.getPackageName())).setContentTitle("🔄 تحديث زاد جاهز").setContentText("اضغط هني وكمّل التثبيت").setAutoCancel(true).setContentIntent(pi);
                    if (android.os.Build.VERSION.SDK_INT >= 26) b.setTimeoutAfter(15 * 60000L);
                    nm.notify(9002, b.build());
                } catch (Throwable ignored) {}
            }
        } else if (st == PackageInstaller.STATUS_SUCCESS) {
            try { ((android.app.NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE)).cancel(9002); } catch (Throwable ignored) {}
        } else {
            // self-update blocked (e.g. Android 17 «Self update is blocked by unknown source package») → system installer from now on
            String m = String.valueOf(i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE)).toLowerCase();
            if (st == PackageInstaller.STATUS_FAILURE_BLOCKED || m.contains("self update") || m.contains("unknown source")) {
                c.getSharedPreferences("upd", 0).edit().putBoolean("viewInstall", true).apply();
                if (Updater.viewInstall(c)) return;
            }
            Updater.state = "error";
            Updater.err = String.valueOf(i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE));
            Toast.makeText(c, "ما تم التحديث: " + i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE), Toast.LENGTH_LONG).show();
        }
    }
}
