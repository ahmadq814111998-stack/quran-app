package com.zad.app;

/**
 * One light sensor → "face over the phone?" (3.9, 4.0). No Android imports: tests/DimTest.java runs it on the desktop.
 * Under a lamp a face cuts the light to under 30%; in soft daylight it comes from the side and the face cuts it less.
 * Threshold by room (≥150 lux … ≤50 lux) and mode: 0 night 0.30…0.36 · 1 daytime 0.30…0.46 · 2 «بس نور شمس» 0.40…0.50,
 * or `cal` measured in his room (docs/specs/v400-sajda-calibrate.md).
 * Dark must last HOLD ms. `lock` = he is probably just standing up: darkness that starts then is his shadow, unless it lasts
 * HOLD_LOCK and is about as deep as the previous sajda (a very fast rak'a).
 */
public class Dim {
    static final long HOLD = 700, HOLD_LOCK = 2500;
    final int mode;
    final float cal;            // calibrated threshold, 0 = none, <0 = sensor can't tell (ignored)
    boolean near;
    float base, last = -1, min;
    long t, tNear, tDark = -1, lockUntil;   // ms
    boolean inLock;             // the current darkness started during the lock
    float deep = -1;            // darkest level of the previous sajda

    Dim(int mode, float cal) { this.mode = mode; this.cal = cal; }

    float thr() {
        if (cal > 0) return cal;
        float k = base >= 150 ? 0f : base <= 50 ? 1f : (150 - base) / 100f;
        return mode == 2 ? 0.40f + 0.10f * k : 0.30f + (mode == 1 ? 0.16f : 0.06f) * k;
    }

    /** Level at which the face is gone: part of the way back from the darkest point, never close to the near level. */
    float rel() {
        if (cal > 0) return base * cal * 1.06f;
        return base * Math.max(thr() + 0.12f, Math.min(0.80f, min / base + 0.35f * (1 - min / base)));
    }

    void lock(long ms, long now) { lockUntil = now + ms; if (ms == 0) inLock = false; }

    boolean tick(long now) { return last < 0 ? near : feed(last, now); }

    boolean feed(float v, long now) {
        if (last < 0) { base = v; last = v; t = now; return near = false; }
        float dt = Math.max(0, now - t);
        t = now;
        if (near) {
            min = Math.min(min, v);
            boolean dark = now - tNear > 180000;                         // the room itself got darker (lamp off)
            if (v > rel() || dark) {
                near = false; tDark = -1; deep = min;
                if (dark) base = v;
            }
        } else {
            // room brightness: `last` was the level during dt (sensors only report changes). Up in ~0.4 s, down slowly —
            // by TIME, not per event, so fast sensors don't forget the room while the head is still coming down
            if (tDark < 0) base += (last - base) * (1 - (float) Math.exp(-dt / (last > base ? 400f : 20000f)));
            boolean low = cal >= 0 && base >= 2f && base - v >= 1f && v < base * thr();
            if (!low) tDark = -1;
            else if (tDark < 0) { tDark = now; min = v; inLock = now < lockUntil; }
            else {
                min = Math.min(min, v);
                if (now - tDark >= (inLock ? HOLD_LOCK : HOLD)) {
                    if (!inLock || (deep >= 0 && v <= deep * 1.3f + 0.5f)) { near = true; tNear = now; }
                    else { tDark = -1; base = v; }                       // his steady shadow = the new room level
                }
            }
        }
        last = v;
        return near;
    }

    // ---- calibration: called every 200 ms ----
    final java.util.ArrayList<Float> stand = new java.util.ArrayList<Float>();
    float sLo = -1, oLo = -1, h1 = -1, h2 = -1;
    void sample(int step) {
        if (last < 0) return;
        if (step == 2) stand.add(last);
        float held = h1 < 0 || h2 < 0 ? -1 : Math.max(last, Math.max(h1, h2));   // darkest level that lasted ~0.5 s
        h2 = h1; h1 = last;
        if (held < 0) return;
        if (step == 1) sLo = sLo < 0 ? held : Math.min(sLo, held);
        else if (step == 2) oLo = oLo < 0 ? held : Math.min(oLo, held);
    }
    /** Usual level while he stands there (70th percentile: ruku is part of step 2) = what `base` will be in the prayer. */
    float room() {
        if (stand.isEmpty()) return 0;
        java.util.ArrayList<Float> a = new java.util.ArrayList<Float>(stand); java.util.Collections.sort(a);
        return a.get((int) (a.size() * 0.7f));
    }
    void gap() { h1 = h2 = -1; }
}
