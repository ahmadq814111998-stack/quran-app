# 2.65 — 🎙️ استوديو التلاوة (route `#studio`, tile in «المزيد»)

Goal: the user records his own Quran recitation inside Zad; the app analyses the voice and sets EQ, compressor and a mosque reverb automatically; he can tweak, compare before/after, copy the settings as text (for other apps), and share/save the processed file (MP3 or WAV).

## UX (Kuwaiti Arabic)
1. **سجّل**: big 🎙️ button → «⏹ وقّف». Timer, live level meter (green/amber/red), max 10 min (auto-stop). Hint: «اقرأ مقطع هادي ومقطع تعلّي فيه صوتك، والجوال على بعد شبر من فمك». getUserMedia `{echoCancellation:false,noiseSuppression:false,autoGainControl:false}` (WebView grants via `Tq.grant`). Capture PCM with a ScriptProcessor (4096) into Float32 chunks; sample rate = AudioContext rate. Under 3 s → «التسجيل قصير، سجّل على الأقل ١٠ ثواني».
2. **تحليل صوتك** (runs on stop, <2 s for 1 min): frames of 2048 (hop 1024).
   - level: peak dBFS, RMS per frame; voiced frames = RMS > noise floor + 12 dB; noise floor = 10th percentile frame RMS.
   - loudness ≈ mean RMS of voiced frames (dBFS); dynamic range = p95 − p20 of voiced frame RMS (dB).
   - pitch: autocorrelation on voiced frames (70–400 Hz), median f0 → «طبقة صوتك»: <140 عميق، 140–220 متوسط، >220 حاد.
   - spectrum: averaged magnitude (FFT 2048, Hann) of voiced frames, band levels relative to the 500–2000 Hz mean: mud 200–450, presence 2.5–5 k, sibilance 5.5–9 k, air 10–14 k.
   - room echo: median energy drop in the 150 ms after voiced→silent transitions (dB per 100 ms); slow decay ⇒ room already echoey.
   - clipping: % samples ≥ 0.99.
   Report card lines with emoji, e.g. «🎚️ مستوى التسجيل: واطي/زين/عالي (−٢٣ dBFS)», «🗣️ طبقة صوتك: متوسطة (~١٥٥ هرتز)», «🌫️ كتمة: خفيفة», «🐍 صفير السين: عالي», «📈 الفرق بين الهادي والعالي: كبير»، «🏛️ صدى المكان: قليل», «🔇 الضوضاء: منخفضة», «⚠️ فيه تشويش (Clipping) — بعّد الجوال شوي».
3. **الإعدادات التلقائية** (all editable sliders, values shown in Arabic digits):
   - Noise gate (expander) on if noise floor > −55 dBFS: threshold = noise + 8 dB, range −15 dB.
   - EQ: high-pass = clamp(round5(f0×0.65), 60, 120) Hz; warmth +0…+2 dB @150 Hz (more for حاد); mud cut = −clamp(mudExcess, 0, 4) @300 Hz Q 1.2; presence +clamp(target−presence, 0, 4) @3.5 kHz Q 1; de-ess −clamp(sibExcess, 0, 5) @7 kHz Q 2; air +clamp(…,0,3) high-shelf 11 kHz.
   - Compressor: ratio 2 (DR<12), 3 (12–18), 4 (>18); threshold = voiced p70 dBFS; attack 12 ms; release 150 ms; knee 6.
   - Reverb preset by room echo: «مسجد» (decay 2.2 s, pre-delay 30 ms, mix 18 %) default; «حرم كبير» (3.2 s, 40 ms, 22 %); «غرفة» (0.9 s, 15 ms, 12 %); if room already echoey → mix −6 % and decay −0.5 s. Reverb return low-cut 200 Hz, high-cut 8 kHz. IR synthesised (stereo exponential noise + early reflections), deterministic seed.
   - Output: normalise to −16 LUFS-ish (voiced RMS target −18 dBFS after processing) with a limiter at −1 dBFS.
   - Buttons: «↺ رجّع التلقائي», preset chips (خفيف/متوسط/قوي changes all amounts ×0.6/1/1.4).
4. **اسمع**: ▶️ play processed (real-time Web Audio graph = same nodes as the render), toggle «قبل / بعد», seek bar.
5. **احفظ وشارك**: «📤 MP3» (lamejs 128 kbps, stereo) and «📤 WAV» (16-bit) → `NATIVE.shareFile(b64, 'tilawa_<date>.mp3')` → system share sheet (WhatsApp, Files…). Browser fallback: `<a download>` blob.
   «📋 انسخ الإعدادات» → text of all values (for BandLab/FL Studio etc.).
State: `S.studio={amt:1,last:{…settings}}` (settings only; audio is not persisted). Leaving the page stops recording/playback and releases the mic.

## Native (small)
- `Bridge.shareFile(String b64, String name)V` (.registers 4, like `shareImage`) → `Adhan.shareFile(Activity,b64,name)`: writes `cacheDir/share/<name>` (clears old), ACTION_SEND with mime from extension, `content://com.zad.app.img/<name>`.
- `ImgProvider.getType`: by extension (png → image/png, mp3 → audio/mpeg, wav → audio/wav, apk as before).
## Data/libs
- `app/assets/lame.min.js` from npm `lamejs` 1.2.1 (LGPL-3.0, unmodified, lazy-loaded with `need`).
## Tests (tests/studio265.py)
- Mock getUserMedia with an OscillatorNode-based MediaStream (or inject a synthetic Float32 buffer via `zadTest.studioLoad(buf, sr)`): analysis on a synthetic voice-like signal (150 Hz harmonics + noise + 7 kHz hiss) → f0 ≈ 150, sibilance high, noise gate off; settings within ranges; render via OfflineAudioContext returns same length + reverb tail, peak ≤ −1 dBFS; WAV header valid; MP3 bytes start with ID3/0xFFFB; `shareFile` mock receives b64 + .mp3 name; leaving route stops; check_smali passes.
