# Louder audio (v2.56) — «الصوت واطي»

## Goal
User: adhan, Quran and dua audio are all too quiet. Make every in-app playback louder without bundling anything.

## Causes found
- Adhan: `S.fade` defaults ON → starts at 15 % volume for ~25 s; plays on the ALARM stream, so a low phone alarm volume = quiet adhan.
- Quran/duas: MediaPlayer on STREAM_MUSIC at the recording's own loudness (many duas.org/Rafed recordings are mastered quietly). No gain stage.

## Design
1. **Gain boost** for every native player: `android.media.audiofx.LoudnessEnhancer` on the MediaPlayer's audio session (AudioService + AdhanService). Level `boost` in prefs "zad" (int 0–3 → 0 / 500 / 900 / 1200 mB; default 1 when missing — higher gain pumps/distorts already-loud recordings). Applied live to the running players when changed.
2. **Adhan at max volume** (pref `amax`, default true): on start, if ALARM stream volume < max−1, remember it (memory + prefs `aSave`/`aTo`) and set it to max−1 (one step below, so volume-up still produces VOLUME_CHANGED and stops the adhan); restore it in stopAll (only if still at our level). `Vol.recover` restores a level left by a killed process on the next adhan start / every `Alarm.setRem` (app open). Also applies to «▶︎ جرّب». Done in onStartCommand before `armKeys()`. The volume-key stop receiver ignores the VOLUME_CHANGED broadcast that our own change produces (stream ALARM, value == our max, within 3 s of start).
3. **Fade gentler**: ramp starts at 40 % (was 15 %) and reaches 100 % in ~9 s (+0.1 every 1.5 s). Text in UI updated.
4. **Low media volume hint**: when the user starts Quran/dua playback natively and STREAM_MUSIC < 35 % of max, toast once per app session «🔈 صوت الجوال واطي» and the new card offers «🔊 ارفع صوت الجوال».

## Native API (new `Vol.java`, all static, try/catch everywhere)
- `attach(Context, MediaPlayer)` → LoudnessEnhancer or null (setTargetGain(level mB), setEnabled(level>0)).
- `info(Context)` → JSON `{boost, amax, mc, mm, ac, am}` (music cur/max, alarm cur/max).
- `set(Context, String json)` → `{boost:n}` saves + applies live to `AudioService.inst.le` / `AdhanService.inst.le`; `{amax:0|1}` saves; `{up:'m'}` sets STREAM_MUSIC to 85 % of max with FLAG_SHOW_UI.
- AudioService: field `le`; attach when its MediaPlayer is created (reset() keeps the session), release in stopAll. AdhanService: attach per `play()`, release when mp is released.
- Bridge smali: `volInfo()String`, `volSet(String)V` (static calls, registers like `diag`/`dProbe`).

## UI (Arabic) — card «🔊 قوة الصوت» in Settings (#set) and in #notif under «صوت الأذان»
- Segmented: «عادي · عالي · أعلى · أقصى» → boost 0..3 (default «عالي»).
- Toggle «📢 الأذان على أعلى صوت» (mu: «يرفع صوت المنبه وقت الأذان ويرجعه بعده»).
- Button «🔊 ارفع صوت الجوال» (visible when music < 50 %).
- Hidden when `NATIVE.volInfo` is missing (browser).

## State
prefs "zad": `boost` int, `amax` bool. No new localStorage keys.

## Tests
`tests/loud256.py` (Playwright, mocked ZadApp with volInfo/volSet): card renders, seg sends `{boost:n}`, toggle sends `{amax}`, low-volume toast fires once on dua/Quran play, button sends `{up:'m'}`; reruns smoke/notif/audio/dua_audio2. `check_smali.py`. Not verifiable here: actual loudness on device.

## Review (Goldfish, 1 fresh reviewer)
Fixed: volume-up couldn't stop an adhan at max (→ max−1); raised alarm stuck after process death (→ prefs + recover); +10 dB default risked distortion (→ +5 dB default, max +12 dB). Toast 35 % vs button 50 % kept on purpose (hint only when really low).
