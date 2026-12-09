# Download all dua recordings (offline) with reciter choice

## Goal
User: «تنزيل جميع الأدعية مع قارئ». Today every dua recording in `DAUD` (index.html) streams from mp3.duas.org — no internet = no audio. He wants to download all of them into the app once, choosing the reciter, and listen offline.

## UX (Arabic)
- Duas page (#duas): a button row under the tabs «⬇️ الأدعية الصوتية بدون نت» → `ddlSheet()`.
- Dua reader player bar (`#daBar`): when the recording is downloaded, the play button shows «✅» (plays the local file); when not, a small «⬇️» button downloads just this dua.
- `ddlSheet()`:
  - Title «⬇️ الأدعية الصوتية بدون نت» + «محمّل: N تسجيل · X م.ب».
  - «القارئ»: chips `S.dRec` = «عبد الحي آل قمبر» | «أباذر الحلواجي» | «أول قارئ متوفر» (default) | «كل التسجيلات». For every DAUD entry with several tracks, the first three pick ONE track (the chosen reciter if that dua has him, else the first track); «كل التسجيلات» takes every track.
  - Groups, each a row with size + «تحميل»: «أدعية الأسبوع والمشهورة» (weekday duas, Kumayl, Tawassul, Nudba, Simat, Ahd, Ashura, Waritha, Jamia, Faraj, Sabah, Kisa), «أدعية وأعمال رمضان», «الكل (N تسجيل)».
  - Sizes: unknown at first → «جاري حساب الحجم…» while native HEADs every missing URL (`dDlSize`), cached in `S.dSz[path]=bytes` so next time it is instant. Unknown sizes fall back to 15 MB each in the estimate («تقريباً»).
  - While downloading: «⬇️ N٪ — <dua name> (i/n) · X / Y م.ب» + bar + «⏹ وقف التحميل». Closing the sheet keeps the download running; reopening shows the current state (from `dDlList`).
  - «التسجيلات المحمّلة (N)» details list: name · reciter · size · ✕ delete; «🗑️ احذف الكل».
  - Note line: «خلّ التطبيق مفتوح لين يخلص التحميل (ممكن تطفي الشاشة). إذا انقطع كمّل من نفس المكان.»

## Data / state
- `DAUD` unchanged (match → tracks [path, reciter]). Display names: `daName(entry)` = match key without '=' and with a word map restoring hamza/ta marbuta (زياره→زيارة, الجمعه→الجمعة…).
- Local file name per path: `dFile(path)` = 'd' + 8-hex djb2 hash of the path + '.mp3' (deterministic, ASCII).
- `DDL` (JS cache) = result of `NATIVE.dDlList()` = `{busy, dir, files:{fname:bytes}, bytes, i, n, cur, done, total}`; refreshed when the sheet opens, on each callback, and once at startup (lazily on first `daUrl`).
- `daUrl(path)`: if `DDL.files[dFile(path)]` → `'file://' + DDL.dir + '/' + fname` (AudioService already plays file:/content: URIs via `setDataSource(ctx, Uri)`), else the duas.org URL. User recordings `S.myAud` unchanged (already local).
- `S.dRec` ('first' default | AQ | AH | 'all'), `S.dSz` {path: bytes}.

## Native (new `src/com/zad/app/DDl.java`, modelled on `QDl.java`)
- `download(Context, String json)` json = `[[fname,url,title], …]`. One worker thread, files sequential (big files; 1 at a time is kinder to duas.org). Skips files already complete. Downloads to `filesDir/d/<fname>.part` with `Range: bytes=<partLen>-` resume (206 → append, 200 → restart), then rename. Browser User-Agent, manual redirects (like QDl.fetch). Retries a failed file once. Partial wake lock + WifiLock (WIFI_MODE_FULL_HIGH_PERF) for the job, released in finally.
- Before starting: HEAD every missing file for total size; if total > `getUsableSpace()` − 200 MB → `onDDl(-6,0,n,0,total,'')` and stop.
- Busy → `onDDl(-5,…)`. Cancel flag checked inside the read loop.
- Callbacks (always via `AudioService.js`, which posts to the main looper): `onDDl(state, i, n, doneBytes, totalBytes, fname)` — state 1 progress (throttled ≤ 2/s), 2 file done, -1 file failed, -3 job end (i = failed count), -4 cancelled, -5 busy, -6 no space.
- `size(Context, json)` (thread, HEAD only, up to 4 parallel) → `onDDlSz('{"fname":bytes,…}')`.
- `list(Context)` → JSON above (`dir` = absolute path of filesDir/d). `delete(Context, fname | "*")`. `cancel()`.
- Bridge smali (each `.registers` = 1 local + params, check_smali): `dDl(String)V`, `dDlSize(String)V`, `dDlList()String`, `dDlDel(String)V`, `dDlCancel()V`.

## Out of scope / known limits
- No foreground service: if Android kills the app in the background the job stops; reopening and pressing «تحميل» resumes (skips finished files, resumes the .part). Same behaviour as Quran downloads (QDl) and Tarteel model (Tq).
- Duas without a recording in DAUD stay without audio (user adds own with 📂).

## Test plan
- `tests/dua_offline.py` (Playwright, mocked ZadApp with dDl* methods): sheet opens from #duas; reciter chips change the planned list (AQ → Kumayl path kumayl_abdulhay.mp3 only; 'all' → both Kumayl tracks); group «الكل» calls dDl with unique fnames; `onDDlSz` fills sizes; simulated `onDDl` progress updates text/bar; after mock list contains a file, the reader's play uses `file://…/dXXXX.mp3` URL in qPlay; per-dua ⬇️ calls dDl with one item; delete calls dDlDel.
- Rerun dua_audio2.py, smoke.py. Build + check_smali + javac.

## Goldfish review (fixed before implementing)
- Truncated/HTML files saved as done → bytes checked against Content-Length, `text/*` responses rejected.
- Player bar: ✅ per track, ⬇️ downloads the track chosen by `S.dRec` (`daDlTracks`), `daPaint` re-runs on state 2; DDL loads lazily inside `daPaint` via `ddlHas`.
- Files in `getNoBackupFilesDir()/d` (not in Auto Backup). Fnames must match `d[0-9a-f]{8}\.mp3`. Delete skips the file being downloaded.
- Known sizes from `S.dSz` passed as 4th item → HEAD only unknown ones; free space vs remaining bytes.
- Up to 5 attempts per file with Range resume; >300 MB → «الأفضل على واي فاي» toast; battery-optimisation warning + «اسمح» (openBattery) in the sheet; note no longer promises screen-off downloads.
