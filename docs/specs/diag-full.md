# Full on-device check (v2.68) — «فحص التطبيق … سوّ فحص شامل لأن مو مضبوط»

## Goal
The 2.53 🩺 sheet only checks notifications/alarms, 6 audio hosts and 3 short plays. The user wants one comprehensive check that finds what is wrong on his phone, shows a clear verdict, offers a fix button next to each problem, and produces a full report he can send me.

## Problems in the current sheet
- No overall verdict; problems are mixed with OK rows.
- Only battery has a fix button (no button for notifications off, silent channel, exact alarm, full-screen).
- Misses common causes: Do Not Disturb, alarm volume 0, media volume 0, data saver / background restricted, power-save, no adhan file chosen, mic/location permission, no internet / metered, low storage, update server unreachable.
- Playback test: 9 s, one sample at the end → slow start = false ❌; can't detect «يشتغل شوي ويوقف».
- Every repaint re-creates the sheet → scroll jumps to top during the test.
- Quran audio sources (everyayah + mirror) and adhan-library sources not probed; the ~400 dua links are never checked.

## Design
Sheet «🩺 الفحص الشامل», sections with rows `[state ✅/⚠️/❌/⏳, title, detail, optional fix button]`, verdict card at top: «✅ كل شي مضبوط» or «⚠️ فيه N مشاكل» listing them first. Repaint updates `#dgBody` innerHTML only (sheet stays, scroll kept).

Sections:
1. 🔔 الأذان والإشعارات — notif enabled [fix: app notif settings], prayer channel importance≥3 [fix: channel settings], exact alarms [fix: exact-alarm settings], full-screen (API34) [fix: openFsi], battery [fix: openBattery], background restricted (API28 `ActivityManager.isBackgroundRestricted`) [fix: app details], DnD (`getCurrentInterruptionFilter` > 1 → ⚠️ «وضع عدم الإزعاج شغال — الأذان يمكن ما يطلع صوته»), alarm volume (Vol.info ac/am; 0 → ❌ unless amax on → ⚠️), adhan file chosen (Adhan.info n/f names; none → ⚠️ «بيشتغل صوت المنبه العادي» [fix: go #notif]), scheduled reminders count/days, next reminder, power-save mode (⚠️ info).
2. 🕌 المواقيت — city set & finite lat/lng, today's times all non-null and ordered f<r<d<m<i (Jafari: maghrib after sunset), Hijri computed, last adhan scheduled ≥ 7 days ahead.
3. 🔊 الصوت — media volume (0 → ❌ [fix volSet up:'m'], <35% ⚠️), boost level, current player state.
4. 🌐 الإنترنت والمصادر — network (`ConnectivityManager`: connected, wifi/mobile, metered, validated, data saver status `getRestrictBackgroundStatus` = 3 enabled → ⚠️) ; probes: duas.org, imamali, rafed, sawtalhoda, archive, mp3quran, everyayah, quranicaudio mirror, adhan lib (duas.org adhan + raw.githubusercontent Kiwifu), update server (raw.githubusercontent version.json → must parse JSON: probe type `json` accepted for that id).
5. ▶︎ تجربة التشغيل — 20 s per source (duas.org, imamali, rafed, everyayah Quran), sample qState every 1 s: ok = position advanced ≥ 8 s total; records start delay (first pos>0) and stall/drop (pos not advancing ≥ 4 s while on, or stopped early) and AudioService reconnect count (`drops` in qState). Shows «بدأ بعد X ث · انقطع N مرة».
6. 🔎 فحص كل روابط الأدعية (button, optional, ~2 min) — unique DAUD http URLs → native probe with 4 worker threads, progress `onDProbeP(done,total)`; result list of broken ones with dua names; included in report.
7. 💾 التخزين والملفات — free space (<300 MB ⚠️), downloaded duas count/MB (dDlList), downloaded recitation for current reciter (qDlList), Tarteel model ready, localStorage size & write test, data files loaded (MAF count, QURAN 114 after needQ, qsearch).
8. 🎙️ الأذونات — mic (RECORD_AUDIO granted?), location permission + provider enabled (only info).
9. 📱 الجهاز — model, Android API, app version, WebView version (UA), ignore-battery, last update check (updState).

Report «📤 أرسل التقرير» = full text of every row + broken links (plain text, ASCII ids for me).

## Native changes
- `Diag.info` adds: `dnd` (interruption filter int), `bgr` (background restricted bool), `ps` (power save bool), `net` {on,type:'wifi'|'cell'|'other',metered,valid}, `ds` (restrict background status int), `mic`, `locP`, `locOn`, `adN`/`adF` (adhan names), vol fields `mc,mm,ac,am,boost,amax`, `vc`(versionCode from PackageManager), `freeInt`. All in try/catch; manifest already has ACCESS_NETWORK_STATE? (check; if missing, catch SecurityException → net unknown; do NOT add permission unless present — actually add ACCESS_NETWORK_STATE, normal permission).
- `Diag.probe`: 4 worker threads over a shared index, per-item timeout (DDl.open already has timeouts), `onDProbeP(done,total)` after each item (throttled to ≥300 ms), final `onDProbe(json)`. A second probe while one runs → ignored (static busy flag) and returns `onDProbe` later only once.
- `Diag.open(ctx, which)` bridge `openSet(String)`: 'notif' ACTION_APP_NOTIFICATION_SETTINGS, 'channel' ACTION_CHANNEL_NOTIFICATION_SETTINGS (prayer), 'exact' ACTION_REQUEST_SCHEDULE_EXACT_ALARM (API31, package uri), 'app' ACTION_APPLICATION_DETAILS_SETTINGS, 'dnd' ACTION_NOTIFICATION_POLICY_ACCESS_SETTINGS → fallback app details; FLAG_ACTIVITY_NEW_TASK, try/catch fallback to app details.
- AudioService.state adds `drops` (count of streamRetry in this play).
- Bridge.smali: `openSet(Ljava/lang/String;)V` (.registers 3 like dProbe).

## JS
`DG` rebuilt; `diagSheet()` builds the sheet once with `#dgBody`; `diagPaint()` only updates `#dgBody` if present. Fix buttons use `data-fix`. Old ids kept where tests rely (`#dgPlay`, `#dgAdhan`, `#dgShare`, `#dgBat`, `#diagB`, `#diagB2`). Arabic text short. Works without new bridge methods (older APK guard: `NATIVE.openSet` missing → fall back to openBattery/openFsi or hide button).

## Test plan
Update `tests/diag.py`: mock new fields with several problems → verdict shows count, fix buttons call openSet with right arg, play test with mocked qState advancing/stalling → ✅ / ❌ «انقطع», all-links probe progress + broken list, report contains sections, repaint keeps the sheet node (same element). Rerun smoke, dua_audio, review252, notif. `check_smali.py`.
