# v3.4 — طريقة حساب المواقيت
User sent the Kuwait Shia app (ShiaPrayersQ8) and wants Zad like it. Fitted on published times (Feb–Dec 2026 + 2016) from its screen/X posts: Dhuhr, sunset, Maghrib, imsak and midnight match the printed minute (±2 s at minute edges). Its Fajr PRAYER time is sometimes 1 min earlier than dawn+15 (23 Dec: 5:28 vs our 5:29; 18 Mar: 4:49 vs 4:50) — left on the later, safe side.
- true dawn/imsak = 18°; Fajr prayer = dawn + 15 min; Dhuhrayn = zawal + 2 min; Maghrib = sunset (0.833°) + 15 min; midnight = middle of sunset → 18° dawn.
- `S.mth`: unset = auto (`kw` inside Kuwait, else `qom`), 'kw' | 'qom' (16/4/14) | 'teh' (17.7/4.5/14).
- `prayTimes` also returns `fj` = true dawn. In `kw`: `k` (imsak) = `fj`, `f` = prayer/adhan time (dawn+15). Night prayer and sahar reminders count from `fj`.
- UI: select in settings; row names on the prayer page; the imsak-minutes select only for qom/teh.
- Test: tests/method340.py (published times).
