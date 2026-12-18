# v2.91 — النص يتبع صوت القارئ (dua read-along)

## Goal
User: «ابي صوت القارئ يتبع الدعاء». While a dua/ziyara recording plays in the reader (#t/…), the line being recited is highlighted and kept on screen automatically. No timing data exists for the ~280 recordings, so the position is estimated from text length and corrected by the user with one tap; corrections are remembered per recording.

## UX (Arabic)
- Player bar (#daBar, only on the dua that is playing, `mine`): new toggle button `🔦` (title «النص يتبع الصوت»), on = `.on` style. `S.daFol` default 1.
- When on and playing: the estimated current line (`.dua span`) gets class `.daNow` (tinted band + gold right border). Auto-scroll keeps it ~35% from the top (smooth), but not for 6 s after the user scrolls/touches the page himself (`DF.hold`).
- First time per session a toast: «🔦 النص يمشي مع الصوت — إذا سبق أو تأخر دوس على السطر اللي يقراه القارئ».
- Tapping a dua line while this dua is playing opens a small sheet: «🎯 القارئ يقرا هني» (sync: anchor now→this line) · «⏩ شغّل من هني» (seek to the estimated time of this line) · «↺ رجّع التتبّع تلقائي» (only if anchors exist; clears them). Tap when nothing plays → nothing new (old behaviour).
- When follow is off: no highlight, no scroll, line taps do nothing new.

## Model
- Lines = all `.dua span` elements from paragraph `curT.p` to the end of the item, in DOM order. Weight of a line = number of Arabic letters (`[ء-ي]` after stripping tashkeel), min 1. `F[i]` = cumulative start (0..C).
- Mapping time→char: piecewise linear through anchors sorted by time: implicit start (0, 0) and implicit end (dur, C) plus user anchors `[ms, char]`. Before the first user anchor the implicit start is used; after the last, the implicit end. If dur unknown (0) → no highlight.
- Adding an anchor (t, c): remove existing anchors that would break monotonicity (t' ≤ t with c' ≥ c, or t' ≥ t with c' ≤ c), also any within 3 s; keep ≤ 20.
- Inverse (char→time) for «شغّل من هني» uses the same piecewise curve.
- Parts recordings (`tr.parts`, e.g. Ramadan days) and the user's own recording: same model (anchors fix them).
- Storage: `S.daSync[trackPath] = {a:[[ms,char],…], n:C, t:Date}` keyed by the played track path (track[0]); if the stored `n` differs from the current C (text regenerated or different start paragraph) anchors are ignored. Keep newest 80 entries.

## State / code
- `DA.tp` = track path being played, set in `daPlay`. `DF = {lines, F, C, key, hold, last}` rebuilt by `dfBuild()` after the reader renders (R.text) and lazily in `dfTick`.
- `daTick` runs every 1 s already; it calls `dfTick(pos,dur)` when `mine` and `S.daFol`. Poll interval becomes 500 ms while follow is active.
- Seek: native `qCtl('seek:'+ms)` (exists in AudioService); browser `<audio>.currentTime`.
- No native / bridge changes. No new permissions.

## Test plan (`tests/dua_follow291.py`, mocked ZadApp with controllable pos/dur)
1. Open Kumayl, play: at pos = dur/2 the `.daNow` line is near the middle of the letter count; page scrolled so it is visible.
2. Tap a line → sheet → «القارئ يقرا هني» → that line becomes `.daNow` at the same pos; later pos moves forward from it; anchor saved in `S.daSync`.
3. «شغّل من هني» on another line sends `seek:<ms>` within the anchored curve.
4. Toggle 🔦 off → no `.daNow`.
5. Reopen the dua → anchors reused; «رجّع تلقائي» clears.
6. No page errors; dua_audio.py / dua_audio275.py still pass.
