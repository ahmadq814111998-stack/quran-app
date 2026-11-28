package com.zad.app;

/** Implemented by MainActivity (smali): runs JS in the WebView. */
public interface Sink {
    void js(String code);
}
