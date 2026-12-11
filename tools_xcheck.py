#!/usr/bin/env python3
"""Cross-check Zad texts word by word against independent editions (OpenITI corpus).

For every word of ours, take its two neighbours on each side. If an independent edition has the same four neighbours
around a DIFFERENT word that is one or two letters away, the word is flagged with the other edition's reading.
Spelling-only differences (hamza seats, ى/ي, ة/ه, tatweel, harakat) are ignored.
Usage: python3 tools_xcheck.py <OpenITI RELEASE data dir> > report
"""
import json, os, re, subprocess, sys, collections

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'assets')
H = re.compile('[ً-ْٰـ]')


def norm(w):
    w = H.sub('', w)
    w = re.sub('[أإآٱ]', 'ا', w).replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    return w


def toks(t):
    return [norm(w) for w in re.findall('[ء-يًٰ-ْـ]+', t) if norm(w)]


def openiti(path):
    s = open(path, encoding='utf-8').read()
    s = s.split('#META#Header#End#')[-1]
    s = re.sub(r'PageV\d+P\d+|ms\d+|~~|###? ?\|?|@\w+|\$\w*', ' ', s)
    return s


def ed1(a, b):
    if a == b or abs(len(a) - len(b)) > 2:
        return False
    # Levenshtein ≤ 2, but not just a prefix/suffix particle difference
    m, n = len(a), len(b)
    d = list(range(n + 1))
    for i in range(1, m + 1):
        p, d[0] = d[0], i
        for j in range(1, n + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] != b[j - 1]))
    if d[n] > 2:
        return False
    for af in ('و', 'ف', 'ب', 'ل', 'ك', 'ال', 'وال', 'بال', 'لل', 'ه', 'ها', 'هم', 'كم', 'ك', 'ي', 'نا', 'ا'):
        if a == af + b or b == af + a or a == b + af or b == a + af:
            return False
    return True


def contexts(stream):
    c = collections.defaultdict(collections.Counter)
    for i in range(2, len(stream) - 2):
        c[(stream[i - 2], stream[i - 1], stream[i + 1], stream[i + 2])][stream[i]] += 1
    return c


def main():
    rel = sys.argv[1]
    js = ("global.window=global;const fs=require('fs');for(const f of ['mafatih','b_nahj','b_sajj'])eval(fs.readFileSync('%s/'+f+'.js','utf8'));"
          "const o={maf:MAF.x.map((x,i)=>[i,x[1],x[3].join('\\n')]),nahj:[].concat(BK.nahj.k.map((x,i)=>['k'+(i+1),x[0],x[1]]),BK.nahj.t.map((x,i)=>['t'+(i+1),x[0],x[1]]),BK.nahj.h.map((x,i)=>['h'+(i+1),'',x])),"
          "sajj:BK.sajj.map((x,i)=>[i+1,x[0],x[2]])};process.stdout.write(JSON.stringify(o))") % A
    ours = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
    refs = {
        'maf': ['1359CabbasQummi/1359CabbasQummi.MafatihJinan/1359CabbasQummi.MafatihJinan.Zaydiyya0000236-ara1'],
        'nahj': ['0406SharifRadi/0406SharifRadi.NahjBalagha/0406SharifRadi.NahjBalagha.Shia20200618-ara1.mARkdown',
                 '0406SharifRadi/0406SharifRadi.NahjBalagha/0406SharifRadi.NahjBalagha.Zaydiyya0000009-ara2',
                 '0406SharifRadi/0406SharifRadi.NahjBalagha/0406SharifRadi.NahjBalagha.Zaydiyya0000212-ara3'],
        'sajj': ['0786ShahidAwwal/0786ShahidAwwal.SahifaSajjadiyya/0786ShahidAwwal.SahifaSajjadiyya.Shia001112-ara1.completed',
                 '0786ShahidAwwal/0786ShahidAwwal.SahifaSajjadiyya/0786ShahidAwwal.SahifaSajjadiyya.Shia001111-ara2.completed',
                 '0786ShahidAwwal/0786ShahidAwwal.SahifaSajjadiyya/0786ShahidAwwal.SahifaSajjadiyya.Zaydiyya0000014-ara1'],
    }
    out = []
    for book, files in refs.items():
        ctx = collections.defaultdict(collections.Counter)
        vocab = collections.Counter()
        for f in files:
            st = toks(openiti(os.path.join(rel, f)))
            vocab.update(st)
            for k, v in contexts(st).items():
                ctx[k].update(v)
        mine_vocab = collections.Counter()
        for ref, title, text in ours[book]:
            mine_vocab.update(toks(text))
        for ref, title, text in ours[book]:
            raw = re.findall('[ء-يًٰ-ْـ]+', text)
            pairs = [(w, norm(w)) for w in raw if norm(w)]
            st = [p[1] for p in pairs]
            for i in range(2, len(st) - 2):
                k = (st[i - 2], st[i - 1], st[i + 1], st[i + 2])
                if k not in ctx or st[i] in ctx[k]:
                    continue
                alt, n = ctx[k].most_common(1)[0]
                if ed1(st[i], alt) and vocab[st[i]] == 0:
                    out.append({'book': book, 'ref': ref, 'title': title[:40], 'ours': pairs[i][0], 'theirs': alt, 'n': n,
                                'freq_ours': mine_vocab[st[i]], 'freq_alt_ours': mine_vocab[alt],
                                'ctx': ' '.join(p[0] for p in pairs[max(0, i - 5):i + 6])})
    json.dump(out, sys.stdout, ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
