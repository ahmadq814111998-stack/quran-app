package com.zad.app;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;

/** Home-screen widget provider; drawing for every Zad widget lives in Widget.update. */
public class WAyah extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) { Widget.update(c); }
    @Override public void onEnabled(Context c) { Widget.update(c); }
}
