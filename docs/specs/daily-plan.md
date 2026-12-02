# خطتي — ورد الأحزاب + الحفظ اليومي (v2.26)
User: «الحزب وحفظ متى اي ساعة وسو تخطيط» → chose one plan for both, time either after a prayer or a clock hour (per item).
- Quran tab «🗓️ خطتي» (`qTab='plan'`, deep link `#qt/plan`) + compact card on Quran main + Home card.
- Wird `S.q.dp.w={n:quarters/day (1,2,4,8,16), q:next quarter 0..239, at:'f|d|a|m|i|HH:MM', d:{dk:[q0,q1]}}`. Today = quarters q..q+n-1 (QMETA.h starts; end = ayah before quarter q+n start or 114:6). Buttons 📖 open page, 🎧 listen range, ✅ خلصت (advance, record d[today], undo). Finish date = ceil((240-q)/n) days. At the end → «ختمت 🎉» + restart.
- Hifz `S.q.dp.h={u:'a'|'p', v:3|5|10|0.5|1, s,a next ayah, at, log:[{d:dk,s,a,es,ea}]}`. Chunk from pointer: 'a' = v ayat within the surah (stops at surah end); 'p' = ayat until text length ≥ v×avg page chars (may cross surahs, ≥1 ayah). Buttons 🎧 (each ayah ×3, range ×2, gap 5 s), 📖 read, 🙈 سمّع مخفي, ✅ حفظت → mark S.q.hz for each ayah, advance, log. Review list = log chunks of the previous 7 days (🎧 once / 🙈 hidden).
- Reminders (schedule()): ids 7300+o*2 (wird) / +1 (hifz) for 10 days; time = prayer time +20 min or HH:MM; today's skipped if done; go `qt/plan`.
- Test `tests/daily_plan.py`.
