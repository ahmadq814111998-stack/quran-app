# Stop the adhan with the phone's buttons

## Goal
While the full adhan plays (`AdhanService`), pressing a hardware button stops it — like an alarm/ringer on Samsung or the iPhone side button. Today the only way is the notification action «⏹ إيقاف الأذان» or swiping the notification.

## UX (Arabic)
- #notif → card «🔊 صوت الأذان» gets a toggle: «🔘 أوقف الأذان بالأزرار — زر الصوت أو زر التشغيل يوقف الأذان» (default ON, `S.akeys`).
- Notification text unchanged; the test adhan («▶︎ جرّب») follows the same setting so the user can try it.
- Explain line under the toggle: «زر الصوت (فوق أو تحت) أو زر الطاقة يوقف الأذان، مثل المنبه.»

## Behaviour (rev. 2 after Goldfish review; native, only while the adhan plays and keys=true)
Review found: a remote MediaSession VolumeProvider is refused volume keys on Android 13+ (canHandleVolumeKey), and with the screen off volume keys only adjust an *active music* stream — USAGE_ALARM gets nothing. So, like AOSP DeskClock / Samsung Clock:
1. **Full-screen adhan screen** `AdhanActivity` (Java, built in code): notification `setFullScreenIntent` (manifest USE_FULL_SCREEN_INTENT). Shows over the lock screen and turns the screen on (API 27+ setShowWhenLocked/setTurnScreenOn, else window flags) + KEEP_SCREEN_ON. `onKeyDown/onKeyUp` VOLUME_UP/DOWN/MUTE, HEADSETHOOK, MEDIA_PLAY_PAUSE → `AdhanService.stop` + finish (consumed, no volume change). Big «⏹ إيقاف الأذان» button. Service `stopAll` closes it (`AdhanActivity.close()`).
2. **Power key** — dynamic receiver `ACTION_SCREEN_OFF` → stop. No SCREEN_ON stop (lift/double-tap wake would kill the adhan). A timed `SCREEN_DIM_WAKE_LOCK` (non ref-counted, acquire(7 min), always — it doesn't wake the screen) prevents the timeout from looking like a power press. Back on the adhan screen also stops. A 2nd adhan cancels notification 4343 first so the full-screen intent fires again. Known limits: Android 14 may revoke USE_FULL_SCREEN_INTENT (then heads-up only); the volume fallback can't see Up at max / Down at 0. Known: covers/double-tap-to-sleep also stop it (accepted).
3. **Volume fallback when the phone is in use** (system shows heads-up instead of the full screen): receiver `android.media.VOLUME_CHANGED_ACTION`, stop only if stream type ∈ {RING 2, MUSIC 3, ALARM 4, NOTIFICATION 5}, new value ≠ prev value, and ≥ 700 ms after start.
4. Idempotent `armKeys()/disarmKeys()`: disarm at the top of onStartCommand and in stopAll; fields nulled; `stopAll` guarded against re-entry. Receivers registered with flag 4 (RECEIVER_NOT_EXPORTED) on API 33+ (system broadcasts still arrive). All in try/catch.
5. Setting is fixed when the adhan starts; the toggle applies from the next adhan. With gradual volume on, pressing volume up also stops it (said in the explain line).

## Data / state
- JS: `S.akeys` (undefined → 1). Reminder items `kind:'adhan'` get `keys:!!S.akeys`.
- Native: `Alarm.fire` → 9-arg `AdhanService.start(..., fade, keys)`; old overloads forward with keys from `Adhan.keysPref(c)` = first `kind:"adhan"` item in prefs "zad"/"rem" `optBoolean("keys", true)` (so the test follows the toggle immediately). No smali changes.

## Out of scope
- iPhone: Zad is an Android APK only.
- Shake/flip to stop.

## Test plan
- `tests/adhan_keys.py` (Playwright, mocked ZadApp): default S.akeys=1 → adhan items have keys:true; toggle `#akeysT` off → schedule() items keys:false; toggle renders.
- Build + `check_smali.py`; javac compiles (API 28 android.jar has VolumeProvider, MediaSession).
- Device (user): play test adhan → volume up / down / power each stops it; with setting off they don't.

## v2.57 — stop on a locked phone (user: «اطفاء الاذان حتى لو كان تلفون في وضع القفل»)
- `Adhan.fsiOk` (API 34 canUseFullScreenIntent) → adhanInfo `fsi`; #notif warning + «🔓 اسمح بشاشة الأذان فوق القفل» → `ZadApp.openFsi()` (MANAGE_APP_USE_FULL_SCREEN_INTENT, fallback app notification settings / details).
- Only when Android refuses the adhan screen AND the screen was off at start: SCREEN_ON after 3 s stops the adhan (on a dark locked phone the power key only turns the screen on). Accepted trade-off (fresh review): any wake (double-tap, lift, cover) also stops it in that case — the user asked to be able to stop it while locked; said in the UI line. Lock-screen notification «⏹ إيقاف الأذان» (service PendingIntent) runs without unlocking.
