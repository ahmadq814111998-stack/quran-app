package com.zad.app;
// 3.9 soft-light sajda detection. Run: see tests/dim390.sh. Simulated light levels, not recordings from a phone.
public class DimTest {
    static int bad = 0; static float lean = 1, cal = 0;
    /** One rak'a ×n: levels are fractions of the room light. hz = sensor rate; onlyChange = report changes only. */
    static int run(float stand, float room, float ruku, float sit, float saj, int hz, boolean onlyChange, int mode, int n, boolean cloud) {
        Dim d = new Dim(mode, cal); long t = 0; int c = 0; long pend = 0; boolean was = false; float lv = 1, sent = -1; long lastC = -9999;
        java.util.Random r = new java.util.Random(7);
        float[][] seg = {{.8f, 1500}, {stand, 15000}, {ruku, 1200}, {ruku, 6000}, {stand, 1500}, {stand, 2000},
                {saj, 1800}, {saj, 7000}, {sit, 1000}, {sit, 3000}, {saj, 1000}, {saj, 7000}, {sit, 1000}, {lean, 1200}, {stand, 1000}};
        for (int k = 0; k < n; k++) for (float[] s : seg) {
            float a = lv; int m = Math.max(1, (int) (s[1] * hz / 1000));
            for (int i = 1; i <= m; i++) {
                t += 1000 / hz; lv = a + (s[0] - a) * i / m;
                float v = room * lv * (1 + .04f * (r.nextFloat() - .5f)) * (cloud ? (float) (1 + .25 * Math.sin(t / 15000.0)) : 1);
                if (room < 100) v = Math.round(v);
                if (onlyChange && Math.abs(v - sent) < Math.max(1, sent * .05f)) v = sent;
                sent = v;
                boolean x = d.feed(v, t);
                if (x && !was && t - lastC > 1500) { c++; lastC = t; if (c % 2 == 0) pend = c % 4 == 0 ? 25000 : 10000; }
                if (!x && pend > 0) { d.lock(pend, t); pend = 0; }
                was = x;
            }
        }
        return c;
    }
    /** After a sajda (.15 of 40 lux, daytime) and its lock: how many more are counted? */
    static int seq(long lock, float[][] s) {
        Dim d = new Dim(1, 0); long t = 0; float lv = 1; int c = 0; boolean w = false;
        for (; t < 5000; t += 100) d.feed(40, t);
        for (; t < 9000; t += 100) d.feed(6, t);
        while (d.feed(40, t)) t += 100;
        d.lock(lock, t);
        for (float[] g : s) { float a = lv; int m = (int) (g[1] / 100); for (int i = 1; i <= m; i++) { t += 100; lv = a + (g[0] - a) * i / m; boolean x = d.feed(40 * lv, t); if (x && !w) c++; w = x; } }
        return c;
    }
    /** 4.1 dark room, screen lit. Levels = lux the face sends back; leak = screen light the sensor sees anyway. */
    static int dark(float leak, float saj, float ruku, float sit, int hz, boolean ch, float cal, int n) {
        Glow d = new Glow(0, cal, 0); long t = 0; int c = 0; boolean was = false; float lv = 0, sent = 0; long pend = 0, lastC = -9999;
        java.util.Random r = new java.util.Random(3);
        float[][] seg = {{0, 2500}, {0, 12000}, {ruku, 1200}, {ruku, 6000}, {0, 1500}, {0, 2000}, {saj, 1800}, {saj, 7000}, {sit, 1000}, {sit, 3000}, {saj, 1000}, {saj, 7000}, {sit * 1.5f, 1200}, {0, 1000}};
        for (int k = 0; k < n; k++) for (float[] g : seg) {
            float a = lv; int m = Math.max(1, (int) (g[1] * hz / 1000));
            for (int i = 1; i <= m; i++) {
                t += 1000 / hz; lv = a + (g[0] - a) * i / m;
                float v = Math.max(0, Math.round((leak + lv) * (1 + .1f * (r.nextFloat() - .5f))));
                if (ch && Math.abs(v - sent) < 1) v = sent; sent = v;
                boolean x = d.feed(v, t);
                if (x && !was && t - lastC > 1500) { c++; lastC = t; if (c % 2 == 0) pend = c % 4 == 0 ? 25000 : 10000; }
                if (!x && pend > 0) { d.lock(pend, t); pend = 0; }
                was = x;
            }
        }
        return c;
    }
    static void ok(String m, int got, int want) { boolean o = got == want; if (!o) bad++; System.out.println((o ? "PASS " : "FAIL ") + m + ": " + got + "/" + want); }
    public static void main(String[] a) {
        for (int hz : new int[]{5, 50}) for (boolean ch : new boolean[]{false, true}) {
            String q = " (" + hz + "Hz" + (ch ? ",on-change" : "") + ")";
            ok("lamp 300 lux" + q, run(1f, 300, .6f, .85f, .10f, hz, ch, 1, 4, false), 8);
            ok("lamp, deep ruku shadow 0.4 not counted" + q, run(1f, 300, .4f, .85f, .10f, hz, ch, 1, 4, false), 8);
            ok("window 100 lux, face cuts to .33" + q, run(1f, 100, .75f, .8f, .33f, hz, ch, 1, 4, false), 8);
            ok("window 40 lux, face cuts to .37" + q, run(1f, 40, .75f, .8f, .37f, hz, ch, 1, 4, false), 8);
            ok("window 40 lux + clouds" + q, run(1f, 40, .8f, .85f, .35f, hz, ch, 1, 4, true), 8);
            ok("very dim 6 lux" + q, run(1f, 6, .8f, .9f, .3f, hz, ch, 1, 4, false), 8);
            ok("side light 200 lux .35, sun-only mode" + q, run(1f, 200, .75f, .85f, .35f, hz, ch, 2, 4, false), 8);
            ok("night dim lamp 40 lux, ruku .4 not counted" + q, run(1f, 40, .42f, .85f, .12f, hz, ch, 0, 4, false), 8);
            ok("sun-only 40 lux .44" + q, run(1f, 40, .8f, .88f, .44f, hz, ch, 2, 4, false), 8);
            lean = .3f;
            ok("4.0 dark lean while rising not counted" + q, run(1f, 40, .75f, .85f, .33f, hz, ch, 1, 4, false), 8);
            ok("4.0 standing shades to .45 for long, sun-only" + q, run(.45f, 40, .5f, .8f, .15f, hz, ch, 2, 4, false), 8);
            cal = .74f; lean = .55f;
            ok("4.0 calibrated: sajda .42, standing/ruku .64" + q, run(.7f, 60, .64f, .75f, .42f, hz, ch, 1, 4, false), 8);
            cal = -1; ok("4.0 unusable sensor never counts" + q, run(1f, 300, .6f, .8f, .1f, hz, ch, 0, 4, false), 0);
            cal = 0; lean = 1;
            ok("no sajda: ruku only" + q, run(1f, 40, .7f, .8f, .75f, hz, ch, 1, 4, false), 0);
        }
        ok("4.0 stand up after 12 s tashahhud, dark lean", seq(25000, new float[][]{{1,12000},{.3f,300},{.3f,1200},{1,300},{1,20000}}), 0);
        ok("4.0 long steady shadow after standing", seq(10000, new float[][]{{1,2000},{.4f,800},{.4f,15000}}), 0);
        ok("4.0 very fast rak'a: sajda 7 s after the last", seq(10000, new float[][]{{1,7000},{.15f,700},{.15f,4000},{1,500}}), 1);
        ok("4.0 sajda right after the lock", seq(10000, new float[][]{{1,11000},{.3f,700},{.3f,2500},{1,500}}), 1);
        for (int hz : new int[]{5, 50}) for (boolean ch : new boolean[]{false, true}) {
            String q = " (" + hz + "Hz" + (ch ? ",on-change" : "") + ")";
            ok("4.1 dark, strong reflection" + q, dark(0, 70, 1, 2, hz, ch, 0, 4), 8);
            ok("4.1 dark, weak reflection 9 lux" + q, dark(0, 9, .6f, 1.5f, hz, ch, 0, 4), 8);
            ok("4.1 dark, screen leaks 30 lux" + q, dark(30, 40, 1, 3, hz, ch, 0, 4), 8);
            ok("4.1 dark, ruku/sitting only" + q, dark(0, 3, 2, 3, hz, ch, 0, 4), 0);
            ok("4.1 dark, calibrated 3 lux: sajda 6" + q, dark(0, 6, 1, 1, hz, ch, 3, 4), 8);
            ok("4.1 dark, unusable sensor" + q, dark(0, 70, 1, 2, hz, ch, -1, 2), 0);
        }
        Glow g = new Glow(0, 0, 0); long gt = 0; int gc = 0; boolean gw = false, lamp = false;
        for (; gt < 5000; gt += 200) g.feed(0, gt);
        for (; gt < 200000 && !lamp; gt += 200) { boolean x = g.feed(120, gt); if (x && !gw) gc++; gw = x; lamp = g.lamp(gt); }
        ok("4.1 lamp switched on: one count at most, then glow ends", gc == 1 && lamp ? 1 : 0, 1);
        Glow h = new Glow(0, 0, 0); int hc = 0; long ht = 0; boolean hl = false;
        for (; ht < 5000; ht += 200) h.feed(0, ht);
        for (; ht < 9000; ht += 200) { if (h.feed(300, ht)) hc++; hl |= h.lamp(ht); }
        ok("4.1 bright lamp on / hand uncovers sensor: no count, glow ends", hc == 0 && hl ? 1 : 0, 1);
        Glow w = new Glow(0, 0, 0); long wt = 0; int wc = 0; boolean ww = false;
        for (; wt < 100000; wt += 200) { boolean x = w.feed(wt > 5000 && wt < 90000 ? 40 : 0, wt); if (x && !ww) wc++; ww = x; }
        ok("4.1 sajda of 85 s counts once", wc, 1);
        Dim d = new Dim(0, 0); d.feed(200, 0); d.feed(200, 5000); d.feed(10, 5100); boolean n1 = d.tick(5900); d.feed(11, 200000); 
        ok("lamp switched off: recovers", (n1 && !d.near && d.base < 20) ? 1 : 0, 1);
        System.exit(bad > 0 ? 1 : 0);
    }
}
