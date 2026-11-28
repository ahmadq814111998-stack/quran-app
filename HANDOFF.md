# Zad (زاد) — Shia religious app (Android)
Package `com.zad.app`, v1.0 (versionCode 1). Same toolchain as Hassala: apktool + uber-apk-signer debug key, smali shell, UI in one file `app/assets/index.html`.
- Data: `mafatih.js` (Mafatih al-Jinan + al-Baqiyat al-Salihat, from github.com/WWGTX/mafatih SQLite, cleaned by `build_data.py`), `quran.js` (Tanzil Uthmani), `qsearch.js` (Tanzil simple-clean for search). Fonts: Amiri / Amiri Quran (OFL).
- Prayer times: Jafari (Fajr 16°, Maghrib 4°, Isha 14°, midnight sunset→fajr), per-prayer minute adjust, Imsak.
- Notifications: JS builds 10 days of alarms → `ZadApp.setReminders(json)` → `Alarm` (exact alarms, channel "adhan", high importance).
- Location: `ZadApp.loc()` (last known location; "perm" → `askLoc()` → `onLocPerm()`), WebView geolocation fallback, city list.
- Hijri: Intl islamic-umalqura with ±2 day offset; Shia occasions list `EV`.
- Audio: streams surah MP3s from mp3quran.net.
- Tests: `tests/smoke.py`, `tests/native_mock.py` (Playwright, /opt/google/chrome/chrome).

## Releases & in-app update (since 1.1)
The app checks `version.json` (repo root, public raw URL) on start and every hour; if `versionCode` > `APP_VC` it shows a Home banner + card in «المزيد» → «حدّث الحين» opens the APK URL in the browser → user taps Install (data kept, same debug key).
Every release: bump `versionCode`/`versionName` in `app/apktool.yml` and `APP_VC`/`APP_VN` in index.html (browser fallback only) → `./build.sh` → copy `out/Zad.apk` to `updates/Zad.apk` → update `updates/version.json` AND root `version.json` → commit + push.
- 1.0 (1): first release. 1.1 (2): in-app updater. 1.2 (3): fix launch crash (MainActivity.onCreate .registers 5→6; p0 was overwritten). Run tests/check_smali.py before every build.
- 1.3 (4): Tarteel-style Quran. Route `#p/<page>/<s:a>` (view `v-page`, old `#s/<s>/<a>` redirects). `quran.js` now also sets `QMETA` {p:604 page starts, j:juz, h:240 hizb quarters, sj:sajdas} (Tanzil indexes); basmala stripped from first ayah (was duplicated before 1.3).
  - Per-ayah audio from everyayah.com (`QR` reciters, repeat/speed/range, basmala 001001 before ayah 1).
  - تسميع: `ZadApp.listen(prompt)` → Task op 5 → `Native.listen` (RecognizerIntent ar-SA, 5 results, request 0x32) → `MainActivity.onActivityResult` → `Native.speechResult` → `window.onSpeech("alt1\u0001alt2…"|null|'ERR')`. JS `align()` = word DP (fuzzy `sim()`≥0.6, 2→1 merge, free target end, ≤8 free leading skips); results in `RC.res["s:a"][wordIdx]` 1 ok / 2 error; continuous mode re-listens.
  - Hifz: `S.q.hide` blurs words (tap reveals); fully-correct ayah in hide mode → `S.q.hz["s:a"]=1`.
  - Progress: `S.q.days[date]=[pages]` (page counted after 8 s), streak, khatma bitstring `S.q.kh.p`, daily goal `S.q.goal`, bookmarks `S.q.bm`.
  - Test: `tests/quran.py` (mocked speech).
- 1.4 (5): continuous تسميع via `SpeechRecognizer` (no popup): `ZadApp.recStart()/recStop()` → Task ops 6/7 → `Native.recStart/recStop` (RECORD_AUDIO runtime request code 9 → `onMicPerm(0|1)`), `Listener.smali` (RecognitionListener) → `onSpeechReady/onSpeechPart/onSpeech/onSpeechEnd/onSpeechErr(code)`; `MainActivity.onPause` cancels → `onSpeechPause`. JS restarts listening after each result; errors 6/7 retry ≤8, -1 (no service) falls back to the RecognizerIntent dialog (`RC.dialog`). Manifest: RECORD_AUDIO + `<queries>` RecognitionService. Fixed: sheets never closed (close handler was after the `[data-qb]` early return); no more `prompt()/confirm()` (WebView); number inputs are `type=text inputmode=numeric` (Arabic digits). Test: `tests/quran2.py`.
- 1.5 (6): updater rebuilt like Mane3. Java sources in `src/com/zad/app/` (Updater, InstallReceiver, UpdReceiver) are compiled by `build.sh` (javac → dx → `classes2.dex`, zipped into the apktool APK; smali stays in classes.dex). JS bridge: `ZadApp.updState()` JSON {state,name,notes,progress,canInstall,my}, `updCheck(force)`, `updInstall()` (asks «install unknown apps» first time, then downloads in-app with progress → PackageInstaller session → system confirm). `UpdReceiver` checks every ~12 h (AlarmManager inexact) and notifies once per new version; re-scheduled on boot/package replaced. Manifest: REQUEST_INSTALL_PACKAGES.
  Release files now in `updates/` (`updates/Zad.apk`, `updates/version.json`). Root `version.json` is kept (same content) only for ≤1.4 installs — update both every release.
