package com.zad.app;
// 3.9 soft-light sajda detection. Run: see tests/dim390.sh. Simulated light levels, not recordings from a phone.
public class DimTest {
    static int bad = 0;
    /** One rak'a ×n: levels are fractions of the room light. hz = sensor rate; onlyChange = report changes only. */
    static int run(float room, float ruku, float sit, float saj, int hz, boolean onlyChange, int mode, int n, boolean cloud) {
        Dim d = new Dim(mode); long t = 0; int c = 0; boolean was = false; float lv = 1, sent = -1; long lastC = -9999;
        java.util.Random r = new java.util.Random(7);
        float[][] seg = {{.8f, 1500}, {1, 15000}, {ruku, 1200}, {ruku, 6000}, {1, 1500}, {1, 2000},
                {saj, 1800}, {saj, 7000}, {sit, 1000}, {sit, 3000}, {saj, 1000}, {saj, 7000}, {sit, 1000}, {1, 1500}};
        for (int k = 0; k < n; k++) for (float[] s : seg) {
            float a = lv; int m = Math.max(1, (int) (s[1] * hz / 1000));
            for (int i = 1; i <= m; i++) {
                t += 1000 / hz; lv = a + (s[0] - a) * i / m;
                float v = room * lv * (1 + .04f * (r.nextFloat() - .5f)) * (cloud ? (float) (1 + .25 * Math.sin(t / 15000.0)) : 1);
                if (room < 100) v = Math.round(v);
                if (onlyChange && Math.abs(v - sent) < Math.max(1, sent * .05f)) continue;
                sent = v;
                boolean x = d.feed(v, t);
                if (x && !was && t - lastC > 1500) { c++; lastC = t; }
                was = x;
            }
        }
        return c;
    }
    static void ok(String m, int got, int want) { boolean o = got == want; if (!o) bad++; System.out.println((o ? "PASS " : "FAIL ") + m + ": " + got + "/" + want); }
    public static void main(String[] a) {
        for (int hz : new int[]{5, 50}) for (boolean ch : new boolean[]{false, true}) {
            String q = " (" + hz + "Hz" + (ch ? ",on-change" : "") + ")";
            ok("lamp 300 lux" + q, run(300, .6f, .85f, .10f, hz, ch, 1, 4, false), 8);
            ok("lamp, deep ruku shadow 0.4 not counted" + q, run(300, .4f, .85f, .10f, hz, ch, 1, 4, false), 8);
            ok("window 100 lux, face cuts to .33" + q, run(100, .75f, .8f, .33f, hz, ch, 1, 4, false), 8);
            ok("window 40 lux, face cuts to .42" + q, run(40, .75f, .8f, .42f, hz, ch, 1, 4, false), 8);
            ok("window 40 lux + clouds" + q, run(40, .8f, .85f, .35f, hz, ch, 1, 4, true), 8);
            ok("very dim 6 lux" + q, run(6, .8f, .9f, .3f, hz, ch, 1, 4, false), 8);
            ok("side light 200 lux .38, sun-only mode" + q, run(200, .75f, .85f, .38f, hz, ch, 2, 4, false), 8);
            ok("night dim lamp 40 lux, ruku .4 not counted" + q, run(40, .42f, .85f, .12f, hz, ch, 0, 4, false), 8);
            ok("sun-only 40 lux .52" + q, run(40, .8f, .88f, .50f, hz, ch, 2, 4, false), 8);
            ok("no sajda: ruku only" + q, run(40, .7f, .8f, .75f, hz, ch, 1, 4, false), 0);
        }
        Dim d = new Dim(0); d.feed(200, 0); d.feed(200, 5000); boolean n1 = d.feed(10, 5100); d.feed(11, 200000); 
        ok("lamp switched off: recovers", (n1 && !d.near && d.base < 20) ? 1 : 0, 1);
        System.exit(bad > 0 ? 1 : 0);
    }
}
