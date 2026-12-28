package com.zad.app;

import java.util.ArrayList;
import java.util.Collections;

/**
 * Dark room (4.1): the white screen is the lamp and a face close above it reflects light back, so "near" = the light sensor goes UP.
 * No Android imports (tests/DimTest.java). Spec: docs/specs/v410-dark-glow.md
 */
public class Glow {
    static final long SETTLE = 1500, HOLD = 500, HOLD_LOCK = 1500, STUCK = 60000;
    static final float LAMP = 200;     // our screen's reflection can't reach this: the room is lit
    final float cal;                 // calibrated rise in lux, 0 = none, <0 = sensor can't tell (ignored)
    boolean near;
    float base = -1, base0 = -1, last;
    long t, t0, tNear, tUp = -1, tDown = -1, tLamp = -1, lockUntil;

    Glow(float v, float cal, long now) { last = v; this.cal = cal; t = t0 = now; }

    float rise() { return cal > 0 ? cal : Math.max(6f, base * 0.3f); }
    void lock(long ms, long now) { lockUntil = now + ms; }
    boolean settled() { return base >= 0; }
    boolean tick(long now) { return feed(last, now); }

    boolean feed(float v, long now) {
        if (v >= LAMP) { if (tLamp < 0) tLamp = now; near = false; tUp = -1; last = v; t = now; return false; }
        if (last >= LAMP) tLamp = -1;
        if (now - t0 < SETTLE) { last = v; t = now; return false; }
        if (base < 0) { base = base0 = v; last = v; t = now; return false; }
        float dt = Math.max(0, now - t);
        t = now;
        if (near) {
            if (v < base + rise() * 0.6f) { if (tDown < 0) tDown = now; } else tDown = -1;
            if (now - tNear > STUCK) { base = v; near = false; tUp = -1; }          // a lamp was switched on
            else if (tDown >= 0 && now - tDown >= HOLD) { near = false; tUp = -1; }
        } else {
            if (tUp < 0) base += (last - base) * (1 - (float) Math.exp(-dt / (last < base ? 400f : 20000f)));
            if (base < base0) base0 = base;
            if (cal < 0 || v < base + rise()) tUp = -1;
            else if (tUp < 0) tUp = now;
            else if (now - tUp >= (tUp < lockUntil ? HOLD_LOCK : HOLD)) { near = true; tNear = now; tDown = -1; }
        }
        last = v;
        return near;
    }

    /** The room itself is lit now (not just our screen) for 5 s. */
    boolean lamp(long now) {
        if (last >= LAMP) return tLamp >= 0 && now - tLamp >= 1000;
        if (near || base < 0 || base < base0 + 25) { tLamp = -1; return false; }
        if (tLamp < 0) tLamp = now;
        return now - tLamp >= 5000;
    }

    // ---- calibration: called every 200 ms ----
    final ArrayList<Float> saj = new ArrayList<Float>(), oth = new ArrayList<Float>();
    float hi = -1, h1 = -1, h2 = -1;
    void sample(int step) {
        if (!settled()) return;
        if (step == 1) saj.add(last);
        else if (step == 2) {
            oth.add(last);
            if (h1 >= 0 && h2 >= 0) hi = Math.max(hi, Math.min(last, Math.min(h1, h2)));
            h2 = h1; h1 = last;
        }
    }
    static float pct(ArrayList<Float> l, float p) {
        if (l.size() < 10) return -1;                                               // under 2 s: not enough
        ArrayList<Float> a = new ArrayList<Float>(l); Collections.sort(a);
        return a.get((int) (a.size() * p));
    }
    String result() { return pct(oth, .3f) + "," + pct(saj, .5f) + "," + hi; }
}
