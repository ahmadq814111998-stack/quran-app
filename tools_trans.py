#!/usr/bin/env python3
"""Build app/assets/tr_q.js (Ali Quli Qarai) and tr_p.js (M. M. Pickthall).

Source: github.com/fawazahmed0/quran-api editions/eng-aliquliqarai.min.json and
editions/eng-mohammedmarmadu.min.json (both originally from tanzil.net; non-commercial
use with attribution, text unchanged).

Usage: python3 tools_trans.py <path to quran-api/editions>
"""
import json, os, sys

SRC = {'q': 'eng-aliquliqarai.min.json', 'p': 'eng-mohammedmarmadu.min.json'}
NAMES = {'q': 'Ali Quli Qarai', 'p': 'M. M. Pickthall'}
# ayah counts per surah (Tanzil / Hafs), used to check the source is complete
COUNTS = [7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]


def main():
    ed = sys.argv[1]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'assets')
    for k, fn in SRC.items():
        q = json.load(open(os.path.join(ed, fn), encoding='utf-8'))['quran']
        su = [[] for _ in range(114)]
        for v in q:
            su[v['chapter'] - 1].append(' '.join(v['text'].split()))
        assert [len(x) for x in su] == COUNTS, k
        js = ('/* %s — English translation of the Quran, via tanzil.net (non-commercial, unchanged). Built by tools_trans.py */\n'
              'window.TRN=window.TRN||{};TRN.%s=%s;\n') % (NAMES[k], k, json.dumps(su, ensure_ascii=False, separators=(',', ':')))
        p = os.path.join(out, 'tr_%s.js' % k)
        open(p, 'w', encoding='utf-8').write(js)
        print(p, len(js))


if __name__ == '__main__':
    main()
