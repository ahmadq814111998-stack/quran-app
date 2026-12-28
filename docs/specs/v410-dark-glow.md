# 4.1 sajda counter in a dark room («مرات اسجد ويكون ضلمه»)
Problem: Dim.java counts when the face CUTS the room light; under ~4 lux there is nothing to cut.
Idea: in the dark the phone's own screen is the lamp. White page + full window brightness → a face a few cm above reflects light back → the light sensor goes UP. At ruku / sitting distance almost nothing comes back.
1. Rak TICK: allowed (`openSet('rakg:1')`, before `rakah(true)`), not near, every light sensor that has reported has room <5 and now <4 lux for 4 s (1 s in calibration, where proximity is ignored) → glow on: window brightness 1, JS `onRakGlow(1)` → `#v-rak.glow` (white page). Works in calibration too.
2. Glow.java (pure, one per light sensor): 1.5 s settle, then room level = screen leakage (falls fast, rises over 20 s). Near = room + max(6, 30% of room) lux — or the calibrated rise — held 0.5 s (1.5 s during the after-rak'a lock). Far = under 60% of the rise for 0.5 s. Near > 60 s = a lamp was switched on → new room level.
3. Room > 25 lux above the settled level for 5 s, not near, or ≥200 lux for 1 s (never counted as near) → glow off, back to Dim objects seeded with the current level.
4. Calibration in glow: `onRakCal("g:room,s,o;…")`, s = median in sajda, o = highest that lasted ~0.5 s in step 2. Usable when s-room > 2·(o-room)+2; rise = sqrt((s-room)·max(1,o-room)). State `S.rak.calg=[rise per sensor, 0 = ignore]` → `rakcg:<…>`. Kept apart from the lit-room `cal`.
5. Setup checkbox `S.rak.nog` (default: glow allowed). Leaving/pausing restores brightness.
Known limits: switching a lamp on mid-prayer can add one sajda (fix with «− سجدة»). If the sensor compensates or its spot is fully covered by the nose, no rise. No camera used.
Tests: tests/dim390.sh (simulated), tests/rakah.py (mock). Real phone: only the user can check.
