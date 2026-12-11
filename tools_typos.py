#!/usr/bin/env python3
"""Find likely letter typos in Zad texts: rare words one letter away from a frequent word."""
import json, re, subprocess, collections, sys
H = re.compile('[ً-ْٰـ]')
A = '/home/claude/quran-app/app/assets/'
def node(js):
    return json.loads(subprocess.run(['node', '-e', "global.window=global;const fs=require('fs');" + js], capture_output=True, text=True, check=True).stdout)
src = node("eval(fs.readFileSync('%squran.js','utf8'));eval(fs.readFileSync('%smafatih.js','utf8'));eval(fs.readFileSync('%sb_nahj.js','utf8'));eval(fs.readFileSync('%sb_sajj.js','utf8'));"
           "const o={quran:[],maf:[],nahj:[],sajj:[],huq:[]};QURAN.forEach(s=>s[2].forEach(t=>o.quran.push(t)));MAF.x.forEach((x,i)=>x[3].forEach(p=>o.maf.push(i+'|'+p)));"
           "BK.nahj.k.forEach((x,i)=>o.nahj.push('k'+i+'|'+x[1]));BK.nahj.t.forEach((x,i)=>o.nahj.push('t'+i+'|'+x[1]));BK.nahj.h.forEach((x,i)=>o.nahj.push('h'+i+'|'+x));"
           "BK.sajj.forEach((x,i)=>o.sajj.push(i+'|'+x[2]));BK.huq.forEach((x,i)=>o.huq.push(i+'|'+x[2]));process.stdout.write(JSON.stringify(o))" % (A, A, A, A))
def sk(w):
    w = H.sub('', w)
    return w.replace('ٱ', 'ا')
def words(t):
    return re.findall('[ء-يً-ْٰـ]+', t)
freq = collections.Counter()
for k, arr in src.items():
    for t in arr:
        for w in words(t.split('|', 1)[-1] if k != 'quran' else t):
            freq[sk(w)] += 1
quran = set(sk(w) for t in src['quran'] for w in words(t))
letters = 'ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىي'
AFF = re.compile('^(و|ف|ب|ل|ك|ال|وال|بال|فال|لل|ول|وب|فب)')
def neighbours(w):
    out = set()
    for i in range(len(w)):
        out.add(w[:i] + w[i + 1:])                       # deletion
        for c in letters:
            out.add(w[:i] + c + w[i + 1:])               # substitution
    for i in range(len(w) + 1):
        for c in letters:
            out.add(w[:i] + c + w[i:])                   # insertion
    for i in range(len(w) - 1):
        out.add(w[:i] + w[i + 1] + w[i] + w[i + 2:])     # swap
    out.discard(w)
    return out
SAME = [set('اأإآ'), set('ىي'), set('هة'), set('ؤو'), set('ئي')]
def trivial(a, b):
    """differences we already handle as orthography (hamza seats, ى/ي, ه/ة) or that are just a particle"""
    if len(a) == len(b):
        d = [(x, y) for x, y in zip(a, b) if x != y]
        if len(d) == 1 and any(d[0][0] in s and d[0][1] in s for s in SAME):
            return True
    return False
res = []
for book in ('nahj', 'sajj', 'huq', 'maf'):
    seen = set()
    for t in src[book]:
        ref, body = t.split('|', 1)
        for w in words(body):
            s = sk(w)
            if len(s) < 4 or s in seen or freq[s] > 1 or s in quran:
                continue
            seen.add(s)
            best = max(((freq[n], n) for n in neighbours(s) if freq[n] >= 6 and not trivial(s, n)), default=None)
            if best:
                i = body.find(w)
                res.append((book, ref, w, best[1], best[0], body[max(0, i - 30):i + len(w) + 30].replace('\n', ' ')))
print(len(res))
json.dump(res, open('/home/claude/typo_cands.json', 'w'), ensure_ascii=False, indent=0)
for r in res[:400]:
    print('%s|%s  %s → %s(%d)  :: %s' % r)
