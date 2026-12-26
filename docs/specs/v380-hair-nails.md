# v3.8 — ✂️ أيام قص الشعر والأظافر
User: «التواريخ الهجرية لقص الشعر و الاضافر». Goal: see, with real dates, which Hijri days suit a haircut and nail trimming.
- Route `#cut` (view `v-cut`, tab more). Entry: Home card (today's verdict), More tile, button in the calendar.
- Data: `CUTM` = 30 rows [g good | m mixed | b disliked, text]: table in «ضياء الصالحين» (head + nails, attributed to Imam Ali (a)); al-Majlisi quotes a similar head-shaving list in «الاختيارات» without a chain. Where the two or their «وقيل» disagree on good/bad → `m`. `CUTW` = 7 weekdays for nails (narration in Bihar; Thu/Fri are the strongest; Saturday = `m`, the narration is quoted both ways: دفعت عنه / وقعت عليه الآكلة). Nail verdicts use the weekday only.
- UI: today card; next good dates (Hijri + Gregorian, ⭐ when also Thu/Fri); coloured month grid (prev/next, tap = details); weekday list for nails; sources note. ALWAYS keep the note: no chain → not binding, no sin.
- Hijri day = daytime of the civil date, from `hijri()` (respects S.hCal/S.hOff).
- Reminder: DREM `cut`, default OFF, Thursday 16:00, id 7600+o, go `cut`: nails + whether Thu/Fri are good hair days. No native change.
- State: only `S.dr.cut`. Test: tests/cut380.py.
