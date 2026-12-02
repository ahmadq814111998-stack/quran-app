# عدّاد الركعات والسجدات — «التربة» (v2.25)

## Goal
User asked: «كم ركعة و كم سجدة على شكل تربة». A prayer counter: the phone lies at the place of sujood, the screen shows a turba (تربة حسينية). Each sajda (forehead on the screen and/or face near the proximity sensor) is counted; 2 sajdas = 1 rak'a. Shows current rak'a and sajda in big Arabic digits so the worshipper who doubts can glance at it.

## UX (Arabic, RTL)
- Route `#rak`, title «عدّاد الصلاة». Entry tiles: Home grid «🟫 عدّاد الركعات» and «المزيد» grid.
- Setup card: prayer chips — الصبح ٢، الظهر ٤، العصر ٤، المغرب ٣، العشاء ٤، الآيات/حرّ (no limit). Default = the current/next prayer by time (`S.rak.p` remembered). Toggle «📳 اهتزاز» (default on). Button «ابدأ».
- Run mode (full view, dark bg, nav hidden): top strip «الركعة ٢ من ٤ · السجدة ١» in large digits; centre: a big turba drawn in CSS/SVG (rounded rectangle, clay brown gradient, engraved border + small dome/«كربلاء» style ornament text «يا حسين» faint) filling ~70% of the screen = touch target. Bottom: small buttons «−» «+» (correct a sajda), «إعادة», «إنهاء».
- Counting logic: a sajda starts on touchstart on the turba OR proximity "near"; ignored if <1.5 s since the last sajda start or if already "in sajda". Sajda ends when no touch AND proximity far (or no sensor) for ≥400 ms. Count increments at start. Short vibrate (40 ms) on sajda 1, double (60,80,60) on completing a rak'a.
- Hints under the counter: after 2nd sajda of rak'a 2 (and prayer has >2) → «التشهّد ثم قم للثالثة»; when the last sajda of the last rak'a is done → «تشهّد وسلّم — تقبّل الله ✨» + long vibrate, further touches ignored until «إعادة».
- Mid-prayer back/exit: state kept (`S.rak.run`) so returning continues; «إنهاء» clears it.
- Explanatory one-liner: «حط التلفون مكان السجود، وكل ما تسجد على التربة تنحسب السجدة. سجدتين = ركعة.»

## State
`S.rak = {p:'z'|'s'|'h'|'a'|'m'|'i'|'f', vib:1, run:null|{n:total rak'as (0=free), s:sajdas done, t0:ms}}`. Derived: rak'a = floor(s/2)+1 (capped), sajda-in-rak'a = s%2.

## Native (optional sensor + screen on)
- Bridge smali `rakah(Z)V` (.registers 3) → `Loc.rakah(Context act, boolean on)` (Java, posts to main looper): on → `act.getWindow().addFlags(FLAG_KEEP_SCREEN_ON)` and register TYPE_PROXIMITY listener → `window.onProx(1|0)` (near = value < maximumRange, i.e. < min(max,5)); no sensor → `onProx(-1)`. off → clear flag, unregister.
- JS calls `ZadApp.rakah(true)` when entering run mode, `false` when leaving the view / finishing / `visibilitychange` hidden (re-enable on visible if still on #rak run). Browser fallback: `navigator.wakeLock` if available.
- Screen-on flag must be removed on leaving to avoid battery drain.

## Tests (`tests/rakah.py`, Playwright, mocked ZadApp)
1. Open #rak, choose المغرب, start → shows «الركعة ١ من ٣».
2. Simulate 6 sajdas via touch (with time advance > 1.5 s, touchend between) → done message, further touches ignored.
3. Two touches within 1.5 s count once.
4. `onProx(1)`/`onProx(0)` counts a sajda; touch while prox near doesn't double count.
5. ZadApp.rakah called true on start, false on leaving route.
6. −/+ adjust, إعادة resets; state survives reload.
