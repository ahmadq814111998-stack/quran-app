import sqlite3, re, json

DB = '/home/claude/src/WWGTX_mafatih/مفاتيح_الجنان.db'
OUT = '/home/claude/quran-app/app/assets/'
c = sqlite3.connect(DB)

H = re.compile('[ً-ْٰـ‌‏]')
def norm(s):
    s = H.sub('', s)
    s = re.sub(r'\s+', ' ', s)
    s = re.sub('[أإآٱ]', 'ا', s)
    return s.replace('ى', 'ي').replace('ة', 'ه')

FOOT = re.compile(r'^\s*\d+\s*[-–]\s')
END = re.compile(r'[.:!؟؛»)\]]\s*$')
HARAKA = re.compile('[ً-ْ]')
LETTER = re.compile('[ء-ي]')

def clean(text, keep_nums=False):
    paras = re.split(r'\n\s*\n', text.replace('\r', ''))
    out = []
    for p in paras:
        if FOOT.match(p):
            continue
        p = p.replace('\\', '')
        p = re.sub(r'\s*\n\s*', ' ', p).strip()
        if not keep_nums:
            p = re.sub(r'\s*\(\d{1,3}\)', '', p)
        p = re.sub(r'\s+', ' ', p).strip()
        if not p:
            continue
        if out and not END.search(out[-1]):
            out[-1] = out[-1] + ' ' + p
        else:
            out.append(p)
    res = []
    for p in out:
        L = len(LETTER.findall(p)) or 1
        r = len(HARAKA.findall(p)) / L
        res.append(('*' if r > 0.45 else '') + p)
    return res

secs = list(c.execute('select الترتيب,العنوان,المجموعة from الأقسام where الترتيب<17 order by الترتيب'))
heads = list(c.execute('select الترتيب,القسم_الترتيب,العنوان from العناوين where القسم_الترتيب<17 order by الترتيب'))
texts = list(c.execute('select الترتيب,العنوان_الترتيب,العنوان,النوع,النص from النصوص where القسم_الترتيب<17 order by الترتيب'))

def short(t):
    return re.sub(r'\s+', ' ', t.replace('‌', ' ')).strip()

S = [[short(s[1]), s[2]] for s in secs]
sidx = {s[0]: i for i, s in enumerate(secs)}
Hd = [[sidx[h[1]], short(h[2])] for h in heads]
hidx = {h[0]: i for i, h in enumerate(heads)}
X = []
xid = {}
for t in texts:
    paras = clean(t[4], keep_nums=(t[3] == 'سورة'))
    if not paras:
        continue
    xid[t[0]] = len(X)
    X.append([hidx[t[1]], short(t[2]), t[3], paras])

# curated favourites: (label, group, text id, opening words or None)
FAV = [
    ('دعاء كميل', 'أدعية', 50, None),
    ('دعاء التوسل', 'أدعية', 60, 'اللهم اني اسالك واتوجه اليك بنبيك'),
    ('دعاء الصباح', 'أدعية', 49, 'يا من دلع لسان الصباح'),
    ('دعاء العهد', 'أدعية', 273, 'اللهم رب النور العظيم'),
    ('دعاء الندبة', 'أدعية', 273, 'الحمد لله رب العالمين وصلى الله على سيدنا محمد نبيه'),
    ('دعاء الفرج (إلهي عظم البلاء)', 'أدعية', 69, 'الهي عظم البلاء'),
    ('دعاء السمات', 'أدعية', 52, None),
    ('دعاء الافتتاح', 'أدعية', 103, 'اللهم اني افتتح الثناء'),
    ('دعاء أبي حمزة الثمالي', 'أدعية', 104, 'تؤدبني'),
    ('دعاء الجوشن الكبير', 'أدعية', 57, None),
    ('دعاء الجوشن الصغير', 'أدعية', 58, None),
    ('دعاء المجير', 'أدعية', 55, None),
    ('دعاء العديلة', 'أدعية', 56, None),
    ('دعاء يستشير', 'أدعية', 54, None),
    ('دعاء يا عدتي', 'أدعية', 105, None),
    ('دعاء مكارم الأخلاق', 'أدعية', 310, None),
    ('دعاء الإمام في زمن الغيبة', 'أدعية', 304, 'اللهم عرفني نفسك'),
    ('حديث الكساء', 'أدعية', 311, None),
    ('زيارة عاشوراء', 'زيارات', 256, 'السلام عليك يا ابا عبد الله'),
    ('الزيارة الجامعة الكبيرة', 'زيارات', 275, 'السلام عليكم يا اهل بيت النبوه وموضع الرساله'),
    ('زيارة أمين الله', 'زيارات', 226, 'السلام عليك يا امين الله في ارضه'),
    ('زيارة وارث', 'زيارات', 248, 'السلام عليك يا وارث آدم'),
    ('زيارة الأربعين', 'زيارات', 257, None),
    ('زيارة آل يس', 'زيارات', 272, 'سلام على آل يس'),
    ('زيارة النبي ﷺ من بعيد', 'زيارات', 213, None),
    ('زيارة أئمة البقيع', 'زيارات', 214, None),
    ('زيارة الإمام الحسن العسكري', 'زيارات', 268, None),
    ('تعقيب صلاة الصبح', 'تعقيبات', 27, None),
    ('التعقيبات العامة', 'تعقيبات', 22, None),
]
F = []
for label, grp, tid, start in FAV:
    i = xid[tid]
    pi = 0
    if start:
        q = norm(start)
        for k, p in enumerate(X[i][3]):
            if q in norm(p):
                pi = k
                break
        else:
            print('NOT FOUND', label)
    F.append([label, grp, i, pi])

# weekday duas (section 2, heading "الفصل الثالث — دعوات أيام الأسبوع")
wk = [k for k, x in enumerate(X) if Hd[x[0]][1].startswith('الفصل الثالث — في دعوات أيام')]
print('weekday texts', [(k, X[k][1]) for k in wk])

json_s = json.dumps({'s': S, 'h': Hd, 'x': X, 'f': F, 'wk': wk}, ensure_ascii=False, separators=(',', ':'))
open(OUT + 'mafatih.js', 'w').write('window.MAF=' + json_s + ';')
print('mafatih.js', len(json_s.encode()) // 1024, 'KB', len(X), 'texts')

# Quran (Tanzil Uthmani)
q = json.load(open('/home/claude/src/quran-json/data/tanzil/uthmani.json'))
ch = json.load(open('/home/claude/src/quran-json/data/tanzil/chapters.json'))['chapters']
B = 'بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ'
Q = []
for c_ in ch:
    vs = [v['text'] for v in q[str(c_['id'])]]
    if c_['id'] not in (1, 9) and vs[0].startswith('بِسْمِ'):
        vs[0] = ' '.join(vs[0].split(' ')[4:])
    Q.append([c_['name'], c_['type'][0], vs])
js = json.dumps(Q, ensure_ascii=False, separators=(',', ':'))
IX = json.load(open('/home/claude/src/quran-json/data/tanzil/chapters.json'))['indexes']
meta = {k: [[x['sura'], x['aya']] for x in IX[n]] for k, n in (('p', 'pages'), ('j', 'juzs'), ('h', 'hizbs'), ('sj', 'sajdas'))}
open(OUT + 'quran.js', 'w').write('window.QURAN=' + js + ';window.QMETA=' + json.dumps(meta, separators=(',', ':')) + ';')
print('quran.js', len(js.encode()) // 1024, 'KB', sum(len(x[2]) for x in Q), 'ayat')

sc = json.load(open('/home/claude/src/quran-json/data/tanzil/simple-clean.json'))
QS = [[v['text'] for v in sc[str(i)]] for i in range(1, 115)]
for i in range(1, 114):
    if i != 9 and QS[i][0].startswith('بسم الله الرحمن الرحيم '):
        QS[i][0] = QS[i][0][len('بسم الله الرحمن الرحيم '):]
js = json.dumps(QS, ensure_ascii=False, separators=(',', ':'))
open(OUT + 'qsearch.js', 'w').write('window.QS=' + js + ';')
print('qsearch.js', len(js.encode()) // 1024, 'KB', QS[1][0], QS[0][0])
