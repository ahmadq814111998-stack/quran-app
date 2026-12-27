# 4.0 sajda counter: no count when standing up + «عاير»
Goal: 3.9 made light detection too eager: the shadow of the body while rising/standing counts as a sajda.
1. Hold: a dark level counts only after it lasted 700 ms (Rak ticks every 200 ms, sensors may be silent when steady).
2. Lock (`openSet('rakk:<ms>')`): 10 s after the 2nd sajda of a rak'a, 25 s after rak'a 2 (tashahhud), 6 s after «ابدأ الصلاة», 0 on «−». Starts when the face leaves ALL sensors. Darkness that begins inside it counts only if it lasts 2.5 s and is as deep as the previous sajda; otherwise it becomes the new room level. Touch/proximity not locked.
3. Lower automatic thresholds: day 0.30–0.46, sun-only 0.40–0.50, night unchanged 0.30–0.36.
4. «🎯 عاير على غرفتي» (setup card): step 1 (12 s) prostrate until the vibration; step 2 (20 s) sit, stand, ruku, stand. Per light sensor: room = usual level while standing (70th percentile of step 2), s = darkest held in step 1, o = darkest held in step 2 (first 3 s skipped). Usable when s < 0.7·o; threshold = min(0.8, sqrt(s·o)/room). State `S.rak.cal={t:[thr per light sensor, 0 = ignore],d:day flag}`; used only while the day/night flag matches. JS `rakcal:1|2|0` → `onRakCal("room,s,o;…")`; `rakc:<thr,…>` (empty = off) before `rakah(true)`.
Tests: tests/dim390.sh (simulated), tests/rakah.py (mock bridge). Real phone: only the user can check.
