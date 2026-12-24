#!/usr/bin/env python3
"""3.6: simple explanations written for Zad → app/assets/b_sharh.js  BK.sh={sj:[58],hq:[51],nh:[470]}.
Edit tools_data/sharh_sajj.txt (book|index|text) and tools_data/sharh_nahj.txt (number|text), then run this."""
import json, os
R = os.path.dirname(os.path.abspath(__file__))
rd = lambda f: [l.rstrip('\n').split('|') for l in open(os.path.join(R, 'tools_data', f), encoding='utf-8') if l.strip() and l[0] != '#']
sh = {'sj': [], 'hq': [], 'nh': []}
for b, i, t in rd('sharh_sajj.txt'):
    assert int(i) == len(sh[b]), (b, i)
    sh[b].append(t.strip())
for n, t in rd('sharh_nahj.txt'):
    assert int(n) == len(sh['nh']) + 1, n
    sh['nh'].append(t.strip())
assert [len(sh[k]) for k in ('sj', 'hq', 'nh')] == [58, 51, 470]
open(os.path.join(R, 'app', 'assets', 'b_sharh.js'), 'w', encoding='utf-8').write(
    '/* Built by tools_sharh.py — simple explanations written for Zad */\nwindow.BK=window.BK||{};BK.sh=' + json.dumps(sh, ensure_ascii=False, separators=(',', ':')) + ';\n')
