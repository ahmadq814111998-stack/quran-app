package com.zad.app;

/**
 * One light sensor → "face over the phone?" (3.9). No Android imports: tests/DimTest.java runs it on the desktop.
 * Under a lamp a face cuts the light to under 30%. In soft daylight (window, lamps off) light comes from the side and the
 * same face only cuts it to 35–50%. The threshold follows the room between ≥150 lux and ≤50 lux, by mode:
 * 0 night (lamps) 0.30…0.36 · 1 daytime 0.30…0.50 · 2 «بس نور شمس» chosen by the user 0.46…0.60.
 * Night stays strict because under a lamp the ruku shadow alone can reach ~0.4.
 */
public class Dim {
    final int mode;
    boolean near;
    float base, last = -1, min;
    long t, tNear;              // ms

    Dim(int mode) { this.mode = mode; }

    float thr() {
        float k = base >= 150 ? 0f : base <= 50 ? 1f : (150 - base) / 100f;
        return mode == 2 ? 0.46f + 0.14f * k : 0.30f + (mode == 1 ? 0.20f : 0.06f) * k;
    }

    /** Level at which the face is gone: part of the way back from the darkest point, never close to the near level. */
    float rel() { return base * Math.max(thr() + 0.12f, Math.min(0.80f, min / base + 0.35f * (1 - min / base))); }

    boolean feed(float v, long now) {
        if (last < 0) { base = v; last = v; t = now; return near = false; }
        float dt = Math.max(0, now - t);
        t = now;
        if (near) {
            min = Math.min(min, v);
            if (v > rel()) near = false;
            else if (now - tNear > 180000) { near = false; base = v; }   // the room itself got darker (lamp off)
        } else {
            // room brightness: `last` was the level during dt (sensors only report changes). Up in ~0.4 s, down in ~20 s —
            // by TIME, not per event, so fast sensors don't forget the room while the head is still coming down
            base += (last - base) * (1 - (float) Math.exp(-dt / (last > base ? 400f : 20000f)));
            if (base >= 2f && base - v >= 1f && v < base * thr()) { near = true; tNear = now; min = v; }
        }
        last = v;
        return near;
    }
}
