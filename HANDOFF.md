# Zad (زاد) — Shia religious app (Android)
Package `com.zad.app`, v1.0 (versionCode 1). Same toolchain as Hassala: apktool + uber-apk-signer debug key, smali shell, UI in one file `app/assets/index.html`.
- Data: `mafatih.js` (Mafatih al-Jinan + al-Baqiyat al-Salihat, from github.com/WWGTX/mafatih SQLite, cleaned by `build_data.py`), `quran.js` (Tanzil Uthmani), `qsearch.js` (Tanzil simple-clean for search). Fonts: Amiri / Amiri Quran (OFL).
- Prayer times: Jafari (Fajr 16°, Maghrib 4°, Isha 14°, midnight sunset→fajr), per-prayer minute adjust, Imsak.
- Notifications: JS builds 10 days of alarms → `ZadApp.setReminders(json)` → `Alarm` (exact alarms, channel "adhan", high importance).
- Location: `ZadApp.loc()` (last known location; "perm" → `askLoc()` → `onLocPerm()`), WebView geolocation fallback, city list.
- Hijri: Intl islamic-umalqura with ±2 day offset; Shia occasions list `EV`.
- Audio: streams surah MP3s from mp3quran.net.
- Tests: `tests/smoke.py`, `tests/native_mock.py` (Playwright, /opt/google/chrome/chrome).
