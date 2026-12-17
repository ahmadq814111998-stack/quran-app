# 2.80 — backup, adhan during a call, remote Shia calendar

## 1. 💾 نسخة احتياطية
Goal: the user's progress (khatma, hifz, prayer log, khums, settings = state `S`, localStorage `zad.v1`) survives a lost/wiped phone.
- Settings card `#bkCard`: «احفظها بالجوال» (ACTION_CREATE_DOCUMENT), «أرسلها» (share sheet), «استرجع نسخة» (ACTION_OPEN_DOCUMENT). Shows the date of the last backup (`S.bkAt`; `S.bkW`='s' when only the share sheet was opened, because Android doesn't tell whether it was sent).
- File `zad-backup-YYYY-MM-DD.json`: `{app:'zad',v:1,vc,vn,t,s:S}`. Contains location + khums numbers → the card says so.
- Not in the file: downloaded audio, chosen adhan sound, own dua recordings (`S.myAud`: URIs valid only on this install; the phone's current ones are kept on restore).
- Restore: ≤8 MB, must be app 'zad', v 1, `s` object; a file from a newer app version is refused («حدّث زاد أول»); `bkClean` strips `< >` from strings/keys (many views build innerHTML) and drops `__proto__`; confirm sheet with a summary; then old state → `zad.bak`, `zad.rst`='1', reload. Boot guard: first boot sets '2', end of boot removes it; if '2' is found at boot the restored state crashed the app → `zad.bak` is put back.
- Bridge: no new smali. `shareBegin/shareChunk` write cache/share/<name>.json, then `shareEnd()` (share) or `openSet('bksave')`; `openSet('bkpick')`. Results 0x36 (create) / 0x37 (open) in `Adhan.onResult`.
- Android's own cloud backup failed once recitations/Tarteel model exceeded its 25 MB quota: `q/` and `tq/` are now excluded (`res/xml/bk_rules*.xml`).

## 2. 📵 Adhan during a call
`Alarm.fire`: item kind adhan with `cq` (JS `S.callQ`, default 1; missing = on) and AudioManager mode RINGTONE / IN_CALL / IN_COMMUNICATION → normal «prayer» notification + vibration, text says why. Toggle in «🔊 صوت الأذان» because some apps leave the mode stuck. «تجربة الأذان» is not affected.

## 3. 🌙 Remote Shia calendar
`updates/hijri.json` `{v:1,months:[[y,m,'YYYY-MM-DD'],…]}` fetched from raw.githubusercontent at most every 12 h (retry 1 h after a failure), stored in localStorage `zad.hc`. `hcMerge`: remote overrides built-in `SHC0` per month; the merged table must be consecutive months of 29/30 days, else the built-in table is used. When today is outside the table the calendar shows a note that Umm al-Qura is used.

Tests: `tests/v280.py` (exit code ≠ 0 on failure).

Review fixes: pending result kept in `Adhan.bkPend` until JS acks (`bkack`), resent on `bkpend` at boot; "wt" when overwriting; failed save deletes the empty document; undo button while `zad.bak` exists; current `plSeen` merged into the restored state.
