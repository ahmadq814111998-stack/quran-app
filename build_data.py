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


# ---------- duas by day (weekday / night / hijri month / hijri date) ----------
def fav(label):
    for f in F:
        if f[0] == label: return [f[2], f[3]]
    raise SystemExit('no fav ' + label)
def tid(dbid, start=None):
    i = xid[dbid]; pi = 0
    if start:
        q = norm(start)
        for k, p_ in enumerate(X[i][3]):
            if q in norm(p_): pi = k; break
        else: raise SystemExit('not found %s %s' % (dbid, start))
    return [i, pi]
def it(label, ref, note=''):
    return [label] + ref + [note]
WDN = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت']
DAY = {'daily': [
    it('دعاء العهد', fav('دعاء العهد'), 'بعد صلاة الصبح'),
    it('دعاء الصباح', fav('دعاء الصباح'), 'بعد صلاة الصبح'),
    it('تعقيب صلاة الصبح', [xid[27], 0], 'بعد الصبح'),
    it('تعقيب صلاة الظهر والعصر', [xid[24], 0], 'بعد العصر'),
    it('تعقيب صلاة المغرب', [xid[25], 0], 'بعد المغرب'),
    it('تعقيب صلاة العشاء', [xid[26], 0], 'بعد العشاء'),
    it('التعقيبات العامة', fav('التعقيبات العامة'), 'بعد كل صلاة'),
    it('زيارة عاشوراء', fav('زيارة عاشوراء'), 'كل يوم'),
    it('زيارة آل يس', fav('زيارة آل يس'), 'زيارة الإمام المهدي (عج)'),
    it('دعاء العشرات', [xid[51], 0], 'الصبح والمساء'),
    it('دعاء الفرج', fav('دعاء الفرج (إلهي عظم البلاء)'), ''),
    it('الدعاء في زمن الغيبة', fav('دعاء الإمام في زمن الغيبة'), ''),
  ],
  'wd': {}, 'night': {}, 'month': {}, 'date': {}}
WZ = {0: [('زيارة أمير المؤمنين (ع)', 40), ('زيارة السيدة الزهراء (ع)', 41)], 1: [('زيارة الإمام الحسن (ع)', 42), ('زيارة الإمام الحسين (ع)', 43)],
      2: [('زيارة السجاد والباقر والصادق (ع)', 44)], 3: [('زيارة الكاظم والرضا والجواد والهادي (ع)', 45)], 4: [('زيارة الإمام العسكري (ع)', 46)],
      5: [('زيارة الإمام صاحب الزمان (عج)', 47)], 6: [('زيارة النبي (ص)', 39)]}
for d in range(7):
    L = [it('دعاء يوم ' + WDN[d] + ' (الصحيفة السجادية)', [wk[d], 0], 'دعاء اليوم')]
    L += [it(n, [xid[i], 0], 'زيارة المعصوم في هذا اليوم') for n, i in WZ[d]]
    DAY['wd'][d] = L
DAY['wd'][5] += [it('دعاء الندبة', fav('دعاء الندبة'), 'صباح الجمعة'), it('أعمال يوم الجمعة', [xid[37], 0], ''),
                 it('دعاء السمات', fav('دعاء السمات'), 'آخر ساعة من نهار الجمعة'), it('زيارة أمين الله', fav('زيارة أمين الله'), '')]
DAY['night'][2] = [it('دعاء التوسل', fav('دعاء التوسل'), 'ليلة الأربعاء')]
DAY['night'][4] = [it('دعاء كميل', fav('دعاء كميل'), 'ليلة الجمعة'), it('أعمال ليلة الجمعة', [xid[36], 0], ''),
                   it('زيارة وارث (الإمام الحسين)', fav('زيارة وارث'), 'يستحب ليلة الجمعة')]
M_ = DAY['month']
M_[1] = [it('أعمال شهر محرم', [xid[152], 0], ''), it('زيارة عاشوراء', fav('زيارة عاشوراء'), 'أيام العشرة')]
M_[2] = [it('أعمال شهر صفر', [xid[156], 0], '')]
M_[3] = [it('أعمال شهر ربيع الأول', [xid[157], 0], '')]
M_[4] = M_[5] = M_[6] = [it('أعمال ربيع الثاني وجمادى', [xid[164], 0], '')]
M_[7] = [it('دعاء «يا من أرجوه لكل خير»', tid(91, 'يا من ارجوه لكل خير'), 'كل يوم في رجب'), it('أعمال شهر رجب', [xid[91], 0], '')]
M_[8] = [it('الصلوات الشعبانية', tid(96, 'شجره النبوه'), 'كل يوم عند الزوال'), it('المناجاة الشعبانية', tid(96, 'واسمع دعائي اذا دعوتك'), ''),
         it('أعمال شهر شعبان', [xid[96], 0], '')]
M_[9] = [it('دعاء الافتتاح', fav('دعاء الافتتاح'), 'كل ليلة'), it('دعاء أبي حمزة الثمالي', fav('دعاء أبي حمزة الثمالي'), 'السحر'),
         it('دعاء يا عدتي', [xid[105], 0], 'السحر'), it('أدعية أيام شهر رمضان', [xid[126], 0], 'لكل يوم دعاء'),
         it('أعمال ليالي وأيام شهر رمضان', [xid[102], 0], ''), it('أعمال أسحار شهر رمضان', [xid[104], 0], '')]
M_[10] = [it('أعمال شهر شوال', [xid[127], 0], '')]
M_[11] = [it('أعمال شهر ذي القعدة', [xid[146], 0], '')]
M_[12] = [it('أعمال شهر ذي الحجة', [xid[149], 0], '')]
D_ = DAY['date']
def ad(m, d, *items): D_.setdefault('%d-%d' % (m, d), []).extend(items)
ad(1, 9, it('أعمال ليلة عاشوراء', [xid[155], 0], 'الليلة'))
ad(1, 10, it('أعمال يوم عاشوراء', [xid[155], 0], ''), it('زيارة عاشوراء', fav('زيارة عاشوراء'), 'يوم عاشوراء'))
ad(2, 20, it('زيارة الأربعين', fav('زيارة الأربعين'), 'يوم الأربعين'))
ad(3, 17, it('زيارة النبي (ص) من بعيد', fav('زيارة النبي ﷺ من بعيد'), 'يوم المولد'))
ad(7, 1, it('أعمال اليوم الأول من رجب', [xid[92], 0], ''))
ad(7, 14, it('أعمال ليلة النصف من رجب', [xid[93], 0], 'الليلة'))
ad(7, 15, it('أعمال يوم النصف من رجب', [xid[94], 0], ''))
ad(7, 26, it('أعمال ليلة المبعث', [xid[95], 0], 'الليلة'))
ad(7, 27, it('أعمال يوم المبعث', [xid[95], 0], ''))
ad(8, 14, it('أعمال ليلة النصف من شعبان', [xid[98], 0], 'الليلة'), it('دعاء كميل', fav('دعاء كميل'), 'ليلة النصف من شعبان'))
ad(8, 15, it('مولد الإمام المهدي — زيارة آل يس', fav('زيارة آل يس'), ''))
ad(8, 30, it('أعمال الليلة الأولى من رمضان', [xid[107], 0], 'الليلة'))
ad(9, 1, it('أعمال اليوم الأول من رمضان', [xid[108], 0], ''))
ad(9, 18, it('أعمال ليلة القدر الأولى (١٩)', [xid[109], 0], 'الليلة'), it('دعاء الجوشن الكبير', fav('دعاء الجوشن الكبير'), 'ليلة القدر'))
ad(9, 20, it('أعمال ليلة القدر الثانية (٢١)', [xid[110], 0], 'الليلة'), it('بقية أعمال الليلة ٢١', [xid[120], 0], ''), it('دعاء الجوشن الكبير', fav('دعاء الجوشن الكبير'), 'ليلة القدر'))
ad(9, 22, it('أعمال ليلة القدر الثالثة (٢٣)', [xid[121], 0], 'الليلة'), it('دعاء الجوشن الكبير', fav('دعاء الجوشن الكبير'), 'ليلة القدر'))
for n, dbid in zip(range(22, 31), [111, 112, 113, 114, 115, 116, 117, 118, 119]):
    ad(9, n - 1, it('دعاء الليلة ' + str(n) + ' من رمضان', [xid[dbid], 0], 'الليلة'))
ad(9, 26, it('أعمال ليلة ٢٧ من رمضان', [xid[122], 0], 'الليلة'))
ad(9, 29, it('أعمال آخر ليلة من رمضان', [xid[123], 0], 'الليلة'))
ad(9, 30, it('أعمال اليوم الأخير من رمضان', [xid[124], 0], ''))
ad(12, 9, it('دعاء يوم عرفة (الإمام الحسين)', tid(149, 'ليس لقضائه دافع'), 'يوم عرفة'), it('زيارة الحسين (ع) يوم عرفة', [xid[255], 0], ''))
ad(12, 18, it('أعمال يوم الغدير', tid(149, 'يوم الغدير'), 'عيد الغدير'), it('زيارة أمين الله', fav('زيارة أمين الله'), 'يوم الغدير'))
ad(12, 24, it('دعاء يوم المباهلة', [xid[150], 0], ''))
ad(12, 29, it('أعمال اليوم الأخير من ذي الحجة', [xid[151], 0], ''))

json_s = json.dumps({'s': S, 'h': Hd, 'x': X, 'f': F, 'wk': wk, 'day': DAY}, ensure_ascii=False, separators=(',', ':'))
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

# 2.60: orthography clean-up of the Mafatih text (dropped hamzas, legacy lam-alif hamza, stray harakat)
import tools_fixmaf
tools_fixmaf.run()
