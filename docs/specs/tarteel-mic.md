# «🧠 مايك ترتيل» — on-device Quran speech recognition for تسميع (v2.38)

## Goal
User (Galaxy S24 Ultra, Android 17) wants a recogniser other than Google, "like the Tarteel app". Google mishears Quranic words (التوراة→«الرجل», الإنجيل→«جيد»). Use Tarteel's open Quran-finetuned Whisper (`tarteel-ai/whisper-base-ar-quran`, Apache-2.0, WER ≈5.8%) running inside the WebView with transformers.js. He chose the more accurate (base) model. Google stays the default; this is an extra listening mode.

## UX (Arabic)
- Quran settings «🎧 طريقة الاستماع بالتسميع» gets a 3rd option «🧠 مايك ترتيل (بدون نت، أدق للقرآن)». Choosing it when not downloaded opens a sheet: «ينزّل مرة وحدة تقريباً ٢٥٥ ميغا (يفضّل واي فاي)» + [⬇️ نزّل] + progress bar «٤٥٪ — ١١٥ من ٢٥٥ ميغا» + [إلغاء]; when done «✅ جاهز» and the mode is selected. If cancelled/failed the mode stays Google. Sheet also has [🗑️ احذف الموديل].
- Mic-test screen gets a chip «🧠 ترتيل» so he can compare (shows each segment's text + processing time).
- While تسميع runs in this mode: recStat shows «🎙️ يسمعك…» while recording and «🧠 يحلل…» while a segment is being transcribed. The mic stays open for the whole session (no restart gap).
- First use in a session: model load «⏳ تحميل الموديل…» (a few seconds).

## Data / files
- Native downloads into `filesDir/tq/`:
  - runtime (jsdelivr, pinned): `https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1/dist/transformers.min.js`, `…/ort-wasm-simd-threaded.jsep.mjs`, `…/ort-wasm-simd-threaded.jsep.wasm` (~22 MB)
  - model (HF `Oa-4/whisper-base-ar-quran-ONNX-tjs`, made for transformers.js; files via `https://huggingface.co/<repo>/resolve/main/<path>`): `config.json`, `generation_config.json`, `preprocessor_config.json`, `tokenizer.json`, `tokenizer_config.json`, `added_tokens.json`, `special_tokens_map.json`, `vocab.json`, `merges.txt`, `normalizer.json`, `onnx/encoder_model_quantized.onnx` (23 MB), `onnx/decoder_model_merged_quantized.onnx` (208 MB).
  - each file downloaded to `.part` with HTTP Range resume, renamed when complete; `filesDir/tq/ok` marker written when all are present.
- State: `S.q.recMode=9` = Tarteel. `S.q.tqOk` mirrors native `tqReady()`.

## Native
- `Tq.java`: `download(ctx)` (background thread, progress → JS `onTq(done,total,state,msg)` every ~500 ms; states `dl|ok|err|cancel`), `cancel()`, `delete(ctx)`, `ready(ctx)`; `serve(ctx, url)` → `WebResourceResponse` for `https://zad.local/tq/<path>` from filesDir/tq (MIME by extension: .js/.mjs `text/javascript`, .wasm `application/wasm`, .json `application/json`, else octet-stream; headers `Access-Control-Allow-Origin: *`, no path traversal (`..` rejected)).
- `Client.smali`: add `shouldInterceptRequest(WebView, WebResourceRequest)` → `Tq.serve(act, request.getUrl().toString())` (null → default).
- `Chrome.smali`: add `onPermissionRequest(PermissionRequest)` → grant only `android.webkit.resource.AUDIO_CAPTURE` (deny others) — needed for getUserMedia; the app already has RECORD_AUDIO (if not granted yet, call existing mic-permission ask first).
- Bridge: `tqDownload()V`, `tqCancel()V`, `tqDelete()V`, `tqReady()Z`.

## JS
- `TQ` module: `tqLoad()` → `import('https://zad.local/tq/transformers.min.js')`; `env.allowRemoteModels=false; env.allowLocalModels=true; env.localModelPath='https://zad.local/tq/model/'; env.useBrowserCache=false; env.backends.onnx.wasm.wasmPaths='https://zad.local/tq/'; env.backends.onnx.wasm.numThreads=1`; `pipeline('automatic-speech-recognition','m',{dtype:{encoder_model:'q8',decoder_model_merged:'q8'},device:'wasm'})` (model files under `tq/model/m/`).
- Recorder: `getUserMedia({audio:{channelCount:1,echoCancellation:false,noiseSuppression:true,autoGainControl:true}})` → `AudioContext({sampleRate:16000})` → ScriptProcessor(4096) → Float32 buffer. Energy VAD: speech when RMS > max(0.012, noise×3); segment ends after 700 ms below threshold, or at 25 s; segments < 400 ms dropped; 200 ms pre-roll kept.
- Each segment queued → `transcriber(audio,{language:'arabic',task:'transcribe',return_timestamps:false})` → text → fed into the existing pipeline exactly like a Google final result (`window.onSpeech(text)`), with `RC.seg=1` so it doesn't restart the recogniser (mic stays open). Errors → toast + fall back to Google for this session.
- `listenNow()`: mode 9 → `tqListen()` (starts recorder if not running). `recStopAll()` stops the recorder and clears the queue.

## Tests (headless Chrome, mocked)
- `tests/tq.py`: settings option opens the download sheet; `onTq` progress renders; `ok` selects mode 9; mic-test chip exists; with a fake transcriber + fake audio segments, segments are fed to onSpeech in order (RC.res filled), no recStart calls, recStopAll stops recorder; error falls back to Google (recMode stays 9 but session uses Google).
- Real model inference can only be verified on the phone.
