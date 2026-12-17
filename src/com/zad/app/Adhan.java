package com.zad.app;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.net.Uri;
import android.provider.OpenableColumns;
import android.provider.Settings;

import org.json.JSONObject;

/** Adhan sound choice (user's own audio file), notification deep links, battery settings. */
public class Adhan {
    static SharedPreferences p(Context c) { return c.getSharedPreferences("zad", 0); }

    public static Uri soundUri(Context c, boolean fajr) {
        String u = fajr ? p(c).getString("adhanF", null) : null;
        if (u == null) u = p(c).getString("adhanN", null);
        if (u != null) return Uri.parse(u);
        Uri d = android.media.RingtoneManager.getDefaultUri(android.media.RingtoneManager.TYPE_ALARM);
        return d != null ? d : android.media.RingtoneManager.getDefaultUri(android.media.RingtoneManager.TYPE_NOTIFICATION);
    }

    public static void pick(final Activity a, final String kind) {
        a.runOnUiThread(new Runnable() { public void run() {
            try {
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("audio/*")
                        .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
                a.startActivityForResult(i, "f".equals(kind) ? 0x34 : 0x33);
            } catch (Throwable t) { js(a, "window.onAdhanPicked&&onAdhanPicked('" + kind + "',null)"); }
        } });
    }

    static volatile String pendingDua = null;
    /** Share plain text (WhatsApp etc.) through the system chooser. */
    public static void share(final Activity a, final String text) {
        a.runOnUiThread(new Runnable() { public void run() {
            try {
                Intent i = new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text);
                a.startActivity(Intent.createChooser(i, "مشاركة"));
            } catch (Throwable t) { }
        } });
    }

    /** Share a PNG (base64, no data: prefix) through the system chooser via ImgProvider. */
    public static void shareImage(final Activity a, final String b64, final String text) {
        new Thread(new Runnable() { public void run() {
            try {
                byte[] png = android.util.Base64.decode(b64, android.util.Base64.DEFAULT);
                java.io.File dir = new java.io.File(a.getCacheDir(), "share"); dir.mkdirs();
                java.io.File[] old = dir.listFiles(); if (old != null) for (java.io.File o : old) o.delete();
                final String name = "zad_" + System.currentTimeMillis() + ".png";
                java.io.FileOutputStream os = new java.io.FileOutputStream(new java.io.File(dir, name)); os.write(png); os.close();
                a.runOnUiThread(new Runnable() { public void run() {
                    try {
                        Uri u = Uri.parse("content://com.zad.app.img/" + name);
                        Intent i = new Intent(Intent.ACTION_SEND).setType("image/png").putExtra(Intent.EXTRA_STREAM, u)
                                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        if (text != null && text.length() > 0) i.putExtra(Intent.EXTRA_TEXT, text);
                        i.setClipData(android.content.ClipData.newRawUri("", u));
                        Intent ch = Intent.createChooser(i, "مشاركة"); ch.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        a.startActivity(ch);
                    } catch (Throwable t) { }
                } });
            } catch (Throwable t) { }
        } }).start();
    }

    /** استوديو التلاوة (2.65): big files come in base64 chunks (shareBegin → shareChunk… → shareEnd), then the share sheet. */
    static java.io.FileOutputStream shOut; static String shName;
    public static synchronized void shareBegin(Activity a, String fname) {
        try {
            if (shOut != null) try { shOut.close(); } catch (Throwable ignored) {}
            String n = fname == null ? "zad.mp3" : fname.replaceAll("[^A-Za-z0-9._-]", "_");
            if (!(n.endsWith(".mp3") || n.endsWith(".wav") || n.endsWith(".json"))) n = n + ".mp3";
            java.io.File dir = new java.io.File(a.getCacheDir(), "share"); dir.mkdirs();
            java.io.File[] old = dir.listFiles(); if (old != null) for (java.io.File o : old) o.delete();
            shName = n; shOut = new java.io.FileOutputStream(new java.io.File(dir, n));
        } catch (Throwable t) { shOut = null; }
    }
    public static synchronized void shareChunk(String b64) {
        try { if (shOut != null) shOut.write(android.util.Base64.decode(b64, android.util.Base64.DEFAULT)); } catch (Throwable t) { try { shOut.close(); } catch (Throwable ignored) {} shOut = null; }
    }
    public static synchronized void shareEnd(final Activity a) {
        boolean ok = shOut != null;
        try { if (shOut != null) shOut.close(); } catch (Throwable t) { ok = false; }
        shOut = null;
        if (!ok) { AudioService.js("window.onShareFile&&onShareFile(0)"); return; }
        final String name = shName;
        a.runOnUiThread(new Runnable() { public void run() {
            try {
                Uri u = Uri.parse("content://com.zad.app.img/" + name);
                Intent i = new Intent(Intent.ACTION_SEND).setType(ImgProvider.mime(name)).putExtra(Intent.EXTRA_STREAM, u)
                        .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                i.setClipData(android.content.ClipData.newRawUri("", u));
                Intent ch = Intent.createChooser(i, name.endsWith(".json") ? "نسخة زاد الاحتياطية" : "مشاركة التلاوة"); ch.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                a.startActivity(ch);
                AudioService.js("window.onShareFile&&onShareFile(1)");
            } catch (Throwable t) { AudioService.js("window.onShareFile&&onShareFile(0)"); }
        } });
    }

    /** (2.65) single-call variant for small files. */
    public static void shareFile(final Activity a, final String b64, final String fname) {
        new Thread(new Runnable() { public void run() {
            try {
                String n = fname == null ? "zad.mp3" : fname.replaceAll("[^A-Za-z0-9._-]", "_");
                if (!(n.endsWith(".mp3") || n.endsWith(".wav"))) n = n + ".mp3";
                byte[] data = android.util.Base64.decode(b64, android.util.Base64.DEFAULT);
                java.io.File dir = new java.io.File(a.getCacheDir(), "share"); dir.mkdirs();
                java.io.File[] old = dir.listFiles(); if (old != null) for (java.io.File o : old) o.delete();
                java.io.FileOutputStream os = new java.io.FileOutputStream(new java.io.File(dir, n)); os.write(data); os.close();
                final String name = n;
                a.runOnUiThread(new Runnable() { public void run() {
                    try {
                        Uri u = Uri.parse("content://com.zad.app.img/" + name);
                        Intent i = new Intent(Intent.ACTION_SEND).setType(ImgProvider.mime(name)).putExtra(Intent.EXTRA_STREAM, u)
                                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        i.setClipData(android.content.ClipData.newRawUri("", u));
                        Intent ch = Intent.createChooser(i, "مشاركة التلاوة"); ch.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        a.startActivity(ch);
                        AudioService.js("window.onShareFile&&onShareFile(1)");
                    } catch (Throwable t) { AudioService.js("window.onShareFile&&onShareFile(0)"); }
                } });
            } catch (Throwable t) { AudioService.js("window.onShareFile&&onShareFile(0)"); }
        } }).start();
    }

    public static void pickDua(final Activity a, final String key) {
        pendingDua = key;
        a.runOnUiThread(new Runnable() { public void run() {
            try {
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("audio/*")
                        .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
                a.startActivityForResult(i, 0x35);
            } catch (Throwable t) { pendingDua = null; }
        } });
    }

    // ---------- 💾 backup file (2.80): JS writes cache/share/<name>.json with shareBegin/shareChunk, then openSet('bksave') ----------
    public static synchronized void backupSave(final Activity a) {
        boolean ok = shOut != null;
        try { if (shOut != null) shOut.close(); } catch (Throwable t) { ok = false; }
        shOut = null;
        if (!ok) { bkJs("onBkSaved", "0"); return; }
        final String name = shName;
        a.runOnUiThread(new Runnable() { public void run() {
            try {
                a.startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                        .setType("application/json").putExtra(Intent.EXTRA_TITLE, name), 0x36);
            } catch (Throwable t) { bkJs("onBkSaved", "0"); }
        } });
    }

    public static void backupPick(final Activity a) {
        a.runOnUiThread(new Runnable() { public void run() {
            try { a.startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), 0x37); }
            catch (Throwable t) { bkJs("onBkFile", "null"); }
        } });
    }

    /** Result kept until the page confirms it got it: the app can be killed while the file picker is open. */
    static volatile String bkPend = null;
    static void bkJs(String fn, String arg) {
        bkPend = "if(window." + fn + "){ZadApp.openSet('bkack');" + fn + "(" + arg + ")}";
        AudioService.js(bkPend);
    }
    static void backupPending(boolean ack) {
        if (ack) { bkPend = null; return; }
        String p = bkPend; if (p != null) AudioService.js(p);
    }

    /** "wt" truncates an overwritten older backup (plain "w" may leave its tail). */
    static java.io.OutputStream bkOut(Activity a, Uri u) throws Exception {
        try { java.io.OutputStream o = a.getContentResolver().openOutputStream(u, "wt"); if (o != null) return o; } catch (Throwable ignored) {}
        return a.getContentResolver().openOutputStream(u);
    }

    static final int BK_MAX = 8 << 20;

    /** 0x36: copy the prepared file to the place the user chose; 0x37: read the chosen file and hand its text to JS. */
    static void backupResult(final Activity a, final int code, Uri u0) {
        final Uri u = u0;
        new Thread(new Runnable() { public void run() {
            byte[] buf = new byte[65536]; int n;
            if (code == 0x36) {
                boolean ok = false;
                try {
                    java.io.File f = null;   // shareBegin leaves one file there; its name (shName) is gone if the app was killed
                    java.io.File[] fs = new java.io.File(a.getCacheDir(), "share").listFiles();
                    if (fs != null) for (java.io.File x : fs) if (x.getName().endsWith(".json")) f = x;
                    if (f == null) throw new Exception("no file");
                    try (java.io.InputStream in = new java.io.FileInputStream(f); java.io.OutputStream os = bkOut(a, u)) {
                        while ((n = in.read(buf)) > 0) os.write(buf, 0, n);
                    }
                    ok = f.length() > 0;
                } catch (Throwable ignored) {}
                if (!ok) try { android.provider.DocumentsContract.deleteDocument(a.getContentResolver(), u); } catch (Throwable ignored) {}   // no empty backup left behind
                bkJs("onBkSaved", ok ? "1" : "0");
                return;
            }
            String txt = null;
            try (java.io.InputStream in = a.getContentResolver().openInputStream(u)) {
                java.io.ByteArrayOutputStream b = new java.io.ByteArrayOutputStream();
                while ((n = in.read(buf)) > 0) { b.write(buf, 0, n); if (b.size() > BK_MAX) throw new Exception("big"); }
                txt = b.toString("UTF-8");
            } catch (Throwable t) { txt = null; }
            bkJs("onBkFile", txt == null ? "null" : JSONObject.quote(txt));
        } }).start();
    }

    public static void onResult(Activity a, int code, int res, Intent data) {
        if (code == 0x36 || code == 0x37) {
            if (res == Activity.RESULT_OK && data != null && data.getData() != null) backupResult(a, code, data.getData());
            return;
        }
        if (code == 0x35) {
            String key = pendingDua; pendingDua = null;
            if (res != Activity.RESULT_OK || data == null || data.getData() == null || key == null) return;
            Uri u = data.getData();
            try { a.getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (Throwable ignored) {}
            String name = "ملف صوتي";
            try (Cursor cu = a.getContentResolver().query(u, null, null, null, null)) {
                if (cu != null && cu.moveToFirst()) { int ix = cu.getColumnIndex(OpenableColumns.DISPLAY_NAME); if (ix >= 0) name = cu.getString(ix); }
            } catch (Throwable ignored) {}
            js(a, "window.onDuaPicked&&onDuaPicked(" + JSONObject.quote(key) + "," + JSONObject.quote(name) + "," + JSONObject.quote(u.toString()) + ")");
            return;
        }
        if (code != 0x33 && code != 0x34) return;
        String kind = code == 0x34 ? "f" : "n";
        if (res != Activity.RESULT_OK || data == null || data.getData() == null) return;
        Uri u = data.getData();
        try { a.getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (Throwable ignored) {}
        String name = "ملف صوتي";
        try (Cursor cu = a.getContentResolver().query(u, null, null, null, null)) {
            if (cu != null && cu.moveToFirst()) { int ix = cu.getColumnIndex(OpenableColumns.DISPLAY_NAME); if (ix >= 0) name = cu.getString(ix); }
        } catch (Throwable ignored) {}
        p(a).edit().putString("f".equals(kind) ? "adhanF" : "adhanN", u.toString()).putString("f".equals(kind) ? "adhanFName" : "adhanNName", name).apply();
        js(a, "window.onAdhanPicked&&onAdhanPicked('" + kind + "'," + JSONObject.quote(name) + ")");
    }

    /** Download an adhan into app storage (works offline at prayer time) and use it. kind: n | f | b (both). */
    public static void download(final Context c, final String url, final String name, final String kind) {
        new Thread(new Runnable() { public void run() {
            java.io.File out = new java.io.File(c.getFilesDir(), "adhan_" + Math.abs(url.hashCode()) + ".mp3");
            try {
                if (!out.exists() || out.length() < 10000) {
                    java.net.HttpURLConnection con = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
                    con.setInstanceFollowRedirects(true); con.setConnectTimeout(15000); con.setReadTimeout(30000);
                    long total = con.getContentLength(), got = 0; int lastPct = -1;
                    java.io.File tmp = new java.io.File(out.getPath() + ".part");
                    java.io.InputStream in = new java.io.BufferedInputStream(con.getInputStream());
                    java.io.OutputStream os = new java.io.FileOutputStream(tmp);
                    byte[] buf = new byte[32768]; int n;
                    while ((n = in.read(buf)) > 0) { os.write(buf, 0, n); got += n;
                        if (total > 0) { int pct = (int) (got * 100 / total); if (pct / 10 != lastPct / 10) { lastPct = pct; AudioService.js("window.onAdhanDl&&onAdhanDl(" + pct + ")"); } } }
                    os.close(); in.close(); con.disconnect();
                    if (got < 10000) throw new Exception("small");
                    tmp.renameTo(out);
                }
                String u = Uri.fromFile(out).toString();
                SharedPreferences.Editor e = p(c).edit();
                if (!"f".equals(kind)) e.putString("adhanN", u).putString("adhanNName", name);
                if (!"n".equals(kind)) e.putString("adhanF", u).putString("adhanFName", name);
                e.apply();
                AudioService.js("window.onAdhanPicked&&onAdhanPicked(" + JSONObject.quote(kind) + "," + JSONObject.quote(name) + ")");
            } catch (Throwable t) {
                AudioService.js("window.onAdhanDl&&onAdhanDl(-1)");
            }
        } }).start();
    }

    public static void clear(Context c, String kind) {
        p(c).edit().remove("f".equals(kind) ? "adhanF" : "adhanN").remove("f".equals(kind) ? "adhanFName" : "adhanNName").apply();
    }

    public static String info(Context c) {
        try {
            JSONObject o = new JSONObject();
            o.put("n", p(c).getString("adhanNName", "")); o.put("f", p(c).getString("adhanFName", ""));
            o.put("playing", AdhanService.playing());
            o.put("bat", batOk(c));
            o.put("fsi", fsiOk(c));
            try { o.put("done", new org.json.JSONArray(c.getSharedPreferences("zad", 0).getString("done", "[]"))); } catch (Throwable ignored) {}
            return o.toString();
        } catch (Throwable t) { return "{}"; }
    }

    public static void test(Context c, String kind) {
        AdhanService.start(c, "تجربة الأذان", "اضغط «إيقاف الأذان» لإيقافه", "f".equals(kind), "notif");
    }

    public static void stop(Context c) { AdhanService.stop(c); }

    /** «Stop the adhan with the buttons» setting = first adhan item JS scheduled (default on). */
    static boolean keysPref(Context c) {
        try {
            org.json.JSONArray a = new org.json.JSONArray(c.getSharedPreferences("zad", 0).getString("rem", "[]"));
            for (int k = 0; k < a.length(); k++) { org.json.JSONObject o = a.getJSONObject(k); if ("adhan".equals(o.optString("kind"))) return o.optBoolean("keys", true); }
        } catch (Throwable ignored) {}
        return true;
    }

    /** Android 14+: may the adhan screen show over the lock screen (full-screen intent)? Older: always. */
    public static boolean fsiOk(Context c) {
        if (android.os.Build.VERSION.SDK_INT < 34) return true;
        try {
            android.app.NotificationManager nm = (android.app.NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            return (Boolean) android.app.NotificationManager.class.getMethod("canUseFullScreenIntent").invoke(nm);
        } catch (Throwable t) { return true; }
    }

    /** «اسمح بشاشة الأذان فوق القفل»: Android 14 full-screen-intent settings page, else the app's notification settings. */
    public static void openFsi(Context c) {
        Uri pkg = Uri.parse("package:" + c.getPackageName());
        if (android.os.Build.VERSION.SDK_INT >= 34) {
            try { c.startActivity(new Intent("android.settings.MANAGE_APP_USE_FULL_SCREEN_INTENT", pkg).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return; } catch (Throwable ignored) {}
        }
        try { c.startActivity(new Intent("android.settings.APP_NOTIFICATION_SETTINGS").putExtra("android.provider.extra.APP_PACKAGE", c.getPackageName()).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return; } catch (Throwable ignored) {}
        try { c.startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, pkg).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Throwable ignored) {}
    }

    public static boolean batOk(Context c) {
        try {
            if (android.os.Build.VERSION.SDK_INT < 23) return true;
            android.os.PowerManager pm = (android.os.PowerManager) c.getSystemService(Context.POWER_SERVICE);
            return pm.isIgnoringBatteryOptimizations(c.getPackageName());
        } catch (Throwable t) { return false; }
    }

    /** Not yet exempt → system popup «السماح» for this app directly; already exempt → app info page. */
    public static void battery(Context c) {
        Uri pkg = Uri.parse("package:" + c.getPackageName());
        if (!batOk(c)) {
            try { c.startActivity(new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, pkg).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return; } catch (Throwable ignored) {}
        }
        try { c.startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, pkg).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
        catch (Throwable t) {
            try { c.startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Throwable ignored) {}
        }
    }

    // ---------- deep links from notifications ----------
    static String safe(String go) { return go == null ? null : go.replaceAll("[^\\p{L}\\p{N}/:_\\- ()%.]", ""); }

    public static String startUrl(Activity a) {
        String go = safe(a.getIntent() == null ? null : a.getIntent().getStringExtra("go"));
        return "file:///android_asset/index.html" + (go == null || go.isEmpty() ? "" : "#" + go);
    }

    public static void onNewIntent(Sink s, Intent i) {
        String go = safe(i == null ? null : i.getStringExtra("go"));
        if (go != null && !go.isEmpty()) s.js("location.hash=" + JSONObject.quote(go));
    }

    static void js(Activity a, String code) { if (a instanceof Sink) ((Sink) a).js(code); }
}
