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
Every release: bump `versionCode`/`versionName` in `app/apktool.yml` AND `APP_VC`/`APP_VN` in index.html → `./build.sh` → copy `out/Zad.apk` to `apk/Zad.apk` → update `version.json` (versionCode, versionName, notes) → commit + push to main.
- 1.0 (1): first release. 1.1 (2): in-app updater. 1.2 (3): fix launch crash (MainActivity.onCreate .registers 5→6; p0 was overwritten). Run tests/check_smali.py before every build.
