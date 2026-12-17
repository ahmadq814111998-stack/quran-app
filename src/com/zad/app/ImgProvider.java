package com.zad.app;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.File;

/** Read-only provider for shared ayah images in cacheDir/share/ (content://com.zad.app.img/<name>.png). */
public class ImgProvider extends ContentProvider {
    File file(Uri u) {
        String n = u.getLastPathSegment();
        if (n == null || n.contains("/") || n.contains("..")) return null;
        if ("update.apk".equals(n)) return new File(getContext().getCacheDir(), "update.apk");   // updater fallback (system installer)
        return new File(new File(getContext().getCacheDir(), "share"), n);
    }
    @Override public boolean onCreate() { return true; }
    @Override public String getType(Uri u) {
        String n = u.getLastPathSegment();
        if ("update.apk".equals(n)) return "application/vnd.android.package-archive";
        return mime(n);
    }
    static String mime(String n) {
        if (n == null) return "application/octet-stream";
        if (n.endsWith(".mp3")) return "audio/mpeg";
        if (n.endsWith(".wav")) return "audio/wav";
        if (n.endsWith(".json")) return "application/json";
        return "image/png";
    }
    @Override public ParcelFileDescriptor openFile(Uri u, String mode) throws java.io.FileNotFoundException {
        File f = file(u); if (f == null || !f.exists()) throw new java.io.FileNotFoundException();
        return ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY);
    }
    @Override public Cursor query(Uri u, String[] proj, String sel, String[] args, String sort) {
        File f = file(u); if (f == null) return null;
        MatrixCursor c = new MatrixCursor(new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE});
        c.addRow(new Object[]{f.getName(), f.length()});
        return c;
    }
    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String s, String[] a) { return 0; }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
