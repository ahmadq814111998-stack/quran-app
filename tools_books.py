#!/usr/bin/env python3
"""Build the Ahl al-Bayt library data (2.59):
  app/assets/b_nahj.js  — نهج البلاغة: BK.nahj={k:[[title,text]×241], t:[[title,text]×79], h:[text×470]}
  app/assets/b_sajj.js  — الصحيفة السجادية + رسالة الحقوق: BK.sajj=[[title,topic,text]×58], BK.huq=[[section,title,text]×51]
Sources (classical Arabic texts, diacritised):
  github.com/WWGTX/NahjulBalaghah  nahj_khutab.json, nahj_kutub.json, nahj_hikam.json
  github.com/alialrikabi313/anwarsajadia  assets/books/sahifa_complete.json, risalat-al-huqoq.json (text only, no commentary)
Usage: python3 tools_books.py <NahjulBalaghah dir> <anwarsajadia/assets/books dir>
"""
import json, os, re, sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'assets')


def clean(t):
    t = re.sub(r'<[^>]+>', '', t).replace('‏', '').replace('\r', '')
    t = '\n'.join(' '.join(l.split()) for l in t.split('\n'))
    return re.sub(r'\n{2,}', '\n', t).strip()


def main():
    nb, sb = sys.argv[1], sys.argv[2]
    L = lambda p: json.load(open(p, encoding='utf-8'))
    kh, ku, hk = (L(os.path.join(nb, f)) for f in ('nahj_khutab.json', 'nahj_kutub.json', 'nahj_hikam.json'))
    for arr, n in ((kh, 241), (ku, 79), (hk, 470)):
        assert [int(x['number']) for x in arr] == list(range(1, n + 1))
    nahj = {'k': [[clean(x['title']), clean(x['text'])] for x in kh],
            't': [[clean(x['title']), clean(x['text'])] for x in ku],
            'h': [clean(x['text']) for x in hk]}
    sp = L(os.path.join(sb, 'sahifa_complete.json'))['prayers']
    assert [p['prayer_number'] for p in sp] == list(range(1, 59))
    sajj = []
    for p in sp:
        lines = clean(p['prayer_full_text']).split('\n')
        topic = clean(p['prayer_topic']).strip('()').strip()
        if lines and clean(lines[0]).strip('()').strip() == topic:
            lines = lines[1:]
        sajj.append([clean(p['prayer_title']), topic, '\n'.join(lines)])
    huq = []
    for sec in L(os.path.join(sb, 'risalat-al-huqoq.json')):
        for s in sec['subjects']:
            huq.append([clean(sec['title']), clean(s['title']), '\n'.join(clean(ph['content']) for ph in s['phrases'])])
    assert len(huq) == 51
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    hdr = '/* Built by tools_books.py — classical texts; see header of tools_books.py for sources */\nwindow.BK=window.BK||{};'
    open(os.path.join(OUT, 'b_nahj.js'), 'w', encoding='utf-8').write(hdr + 'BK.nahj=' + J(nahj) + ';\n')
    open(os.path.join(OUT, 'b_sajj.js'), 'w', encoding='utf-8').write(hdr + 'BK.sajj=' + J(sajj) + ';BK.huq=' + J(huq) + ';\n')
    for f in ('b_nahj.js', 'b_sajj.js'):
        print(f, os.path.getsize(os.path.join(OUT, f)))


if __name__ == '__main__':
    main()
