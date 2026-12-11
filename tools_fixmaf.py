#!/usr/bin/env python3
"""Clean Mafatih text in app/assets/mafatih.js in place (2.60): dropped hamzas (شَيٌْ → شَيْءٌ, المَرُْ → المَرْءُ),
legacy lam-alif hamza, stacked/stranded harakat, bare alif with a vowel → أ/إ, RLM inside words. Mafatih's own style
(اَللّهُمَّ / اَلسَّلامُ at the start, ZWNJ in عليه‌السلام, Persian notes) is kept. Run after build_data.py."""
import collections, json, os, re, subprocess
from tools_fixar import Fixer, HR
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'assets')
# checked by hand in context (2.60)
MANUAL = [('يَنْفَعَُِني', 'يَنْفَعُنِي'), ('وَعَدْلََِكَ', 'وَعَدْلَكَ'), ('يُبْدُِ', 'يُبْدِئُ'), ('تُؤاَخِذَْنِي', 'تُؤاخِذْنِي'), ('وَأَقَْدِمِهْم', 'وَأَقْدَمِهِمْ'),
          ('لاتَشْغَِلْني', 'لا تَشْغَلْنِي'), ('وَالاَوَْجاعَ', 'وَالْأَوْجاعَ'), ('أَوَْلياَء', 'أَوْلِياءَ'), ('مَذُْوما', 'مَذْءُوماً'), ('كَثِيرًَة', 'كَثِيرَةً'),
          ('إمْرٌِ', 'امْرُؤٌ'), ('مُبْرٍِ', 'مُبْرِئٍ'), ('لَنُبوَِّنَّهُمْ', 'لَنُبَوِّئَنَّهُمْ'), ('بِحَقِِّ', 'بِحَقِّ'), ('سَيِِّ', 'سَيِّئِ'), ('لَِمخْلُوقٍ', 'لِمَخْلُوقٍ'),
          ('لَِمحْوِ', 'لِمَحْوِ'), ('ضَوُْ', 'ضَوْءُ'), ('بَدُْ', 'بَدْءُ'), ('كلاًًّ', 'كلّاً'), ('وَِلْدانٌ', 'وِلْدانٌ'), ('وَِفاقاً', 'وِفاقاً'), ('أَبْرَُ', 'أَبْرَأُ'),
          ('ماأَحْيَيْتَِني', 'ما أَحْيَيْتَنِي'), ('مُبْتَدَِ', 'مُبْتَدَإِ'), ('انُِيبُ', 'أُنِيبُ'), ('وَأَبُوُُ', 'وَأَبُوءُ'), ('نَِصيبا', 'نَصِيباً'), ('وَاََخْلَصَهُمْ', 'وَأَخْلَصَهُمْ'), ('اليَوْمَُ', 'اليَوْمُ'),
          # letter typos found by the 2.61 spelling scan (checked in context)
          ('الَّتب', 'الَّتِي'), ('الشيج المفيد', 'الشيخ المفيد'), ('عيه السلام', 'عليه السلام'), ('2 / 998. أأأ', '2 / 998.'), ('اللا جِينَ', 'اللاجِينَ'),
          ('جَلاّ ها', 'جَلّاها'), ('صلاّ ها', 'صلّاها'), ('رآدَّ يُوسُفَ', 'رادَّ يُوسُفَ'), ('لاتٍ', 'لَآتٍ'), ('عَلئ', 'عَلى'), ('مانَقَّيَتَ', 'ما نَقَّيْتَ'),
          ('عندالله عزّوجلّ', 'عند الله عزّ وجلّ'), ('الله، الله اكبر.', 'الله، الله أكبر.'), ('لا بشئ', 'لا بشيء'), ('حوي علي أهمّ', 'حوى على أهمّ'), ('ومتي تُكثر', 'ومتى تُكثر'),
          # letter errors found by the 2.62 cross-check against independent editions (OpenITI), checked in context
          ('فِي الضِّلالِ المُطَهَّرِ', 'فِي الظِّلالِ المُطَهَّرِ'), ('وَأَيْقَضَنِي', 'وَأَيْقَظَنِي'), ('الحُبلاوبِ', 'الحُبُوبِ'), ('بِالامالِ', 'بِالإِهْمالِ'),
          ('شائِفَةٌ', 'شائِقَةٌ'), ('عَيْشِتي', 'عَيْشِي'), ('يا مُتَحَجِّبُ', 'يا مُتَحَبِّبُ'), ('عليمها السلام', 'عليهما السلام'), ('تتكفلون ما قد وضع', 'تتكلفون ما قد وضع'),
          ('وَكَذلِكَ تُنْجِي المُؤْمِنِينَ', 'وَكَذلِكَ نُنْجِي المُؤْمِنِينَ'), ('لا يُخْفِيهِ سائِلٌ', 'لا يُحْفِيهِ سائِلٌ'), ('وَثابَ إِلَيْكَ', 'وَتابَ إِلَيْكَ'),
          ('العلامة الجلسي', 'العلامة المجلسي'), ('أَنْفَذْتُ نَفَقَتِي', 'أَنْفَدْتُ نَفَقَتِي'), ('غَيْرَ تَخْيِيرٍ', 'غَيْرَ تَخْسِيرٍ'), ('وَيَتَأَمَّرُ غاضِباً', 'وَيَتَأَمَّرُ غاصِباً'),
          ('كتاب المزاد القديم', 'كتاب المزار القديم'), ('لِقَكْبِكُمْ', 'لِقَلْبِكُمْ'), ('بإعحازه', 'بإعجازه'), ('على البيهة', 'على البديهة'), ('يَتَّخِدْ', 'يَتَّخِذْ'),
          ('فمجوع', 'فمجموع'), ('الدليمي', 'الديلمي'), ('يا أكْرَمَاء الاكْرَمِينَ', 'يا أَكْرَمَ الأَكْرَمِينَ'), ('يَتَلاْلاُ', 'يَتَلَأْلَأُ'),
          ('يُفْثَاءُ', 'يُفْثَأُ'), ('أَدْرَاءُ بِكَ', 'أَدْرَأُ بِكَ'), ('وَتَهَيَّاءَ', 'وَتَهَيَّأَ'), ('أَبْطاء عَنِّي', 'أَبْطَأَ عَنِّي'), ('وَإخْسَاءْ', 'وَاخْسَأْ'),
          ('أَلْحَقْتِيِني', 'أَلْحَقْتِنِي'), ('خالِصاُ', 'خالِصاً'), ('مُخْلَصاُ', 'مُخْلَصاً'), ('غَضّاُ', 'غَضّاً'), ('عَلَيهاِ', 'عَلَيها'), ('عَلَيهماِ', 'عَلَيهما'),
          ('البَدِيُ', 'البَدِيءُ'), ('البَريِ', 'البَرِيءِ'), ('نَلْتَجِيُ', 'نَلْتَجِئُ'), ('لِمُسِيٍ', 'لِمُسِيءٍ'), ('هَنِيٌ', 'هَنِيءٌ'), ('الخاطِيُ', 'الخاطِئُ'),
          ('المُضِيِ', 'المُضِيءِ'), ('وَجْهِهِ المُضِي', 'وَجْهِهِ المُضِيءِ'), ('وَابْرِيْ', 'وَأَبْرِئْ'), ('وَمُنْشِيَ', 'وَمُنْشِئَ'), ('كالِيَ', 'كالِئَ'), ('وَأُسِيَ', 'وَأُسِيءَ'),
          ('بِالاِسأَةِ', 'بِالإِساءَةِ'), ('الاِسأَةُ', 'الإِساءَةُ'), ('بِالاِسائَةِ', 'بِالإِساءَةِ'), ('وَإِسائَتِي', 'وَإِساءَتِي'), ('وَإِسآَتِي', 'وَإِساءَتِي'),
          ('سأَكَ', 'ساءَكَ'), ('لِقأَكَ', 'لِقاءَكَ'), ('أَحِبَّأَهُ', 'أَحِبّاءَهُ'), ('وَأَحِبّأَهُ', 'وَأَحِبّاءَهُ'), ('جأَكُمْ', 'جاءَكُمْ'), ('جأَكَ', 'جاءَكَ'),
          ('جائكُمْ', 'جاءَكُمْ'), ('جائكَ', 'جاءَكَ'), ('وَمُسأَلَةَ القَبْرِ', 'وَمُساءَلَةَ القَبْرِ'), ('وَالاِقْتِداً', 'وَالاِقْتِداءُ'), ('حَسَنُ البَلاِ', 'حَسَنُ البَلاءِ'),
          ('واعلاِ الدِّين', 'وإعلاءِ الدِّين'), ('خالِصِ الاَخِلا', 'خالِصِ الأَخِلّاءِ'), ('أَشْلاَهُم', 'أَشْلاءَهُمْ'), ('وَبَلاَهُ', 'وَبَلاءَهُ'), ('وَأَبْرءُ', 'وَأَبْرَأُ'),
          ('النَّبِيِّنَ', 'النَّبِيِّينَ'), ('الوَصِيِّنَ', 'الوَصِيِّينَ'), ('بِالمُؤْمِنِيينَ', 'بِالمُؤْمِنِينَ'), ('رُؤُسِهِمْ', 'رُؤُوسِهِمْ'), ('يا رَؤُفُ', 'يا رَؤُوفُ'),
          ('لابَيَتْها', 'لابَتَيْها'), ('وَواآل مَنْ', 'وَوالِ مَنْ'), ('خَطَاءٍ تَسْتُرُهُ', 'خَطَإٍ تَسْتُرُهُ')]

# ---- 2.62: hamza patterns that the Mafatih source gets wrong (checked against independent editions in OpenITI)
FA, DA, KA, SU = '\u064E', '\u064F', '\u0650', '\u0652'
MK = '\u064B-\u0652'


def maf_word(w, F, NV):
    """NV: Counter of normalised words (no harakat) from the Quran, the books and Mafatih itself"""
    o = w
    def nv(x):
        return NV[re.sub('[' + MK + '\u0670]', '', x)]
    # ائَ / ائة after a long alif → اءَ / اءة (ضِيائَهُ → ضِياءَهُ، بَرائةٍ → بَراءَةٍ)
    w = re.sub('ائ(?=' + FA + ')', 'اء', w)
    w = re.sub('ائ([' + MK + ']?)ة', r'اء\1ة', w)
    # final alif carrying a damma/kasra lost its hamza (البَلاِ → البَلاءِ، الجَهْلاُ → الجَهْلاءُ)
    m = re.search('ا([' + DA + KA + '\u064C\u064D])$', w)
    if m and len(re.sub('[' + MK + ']', '', w)) >= 4 and 'لاْ' not in w:
        c = w[:m.start()] + 'اء' + m.group(1)
        if nv(c) >= 2 and nv(w) <= 1:
            w = c
    # missing alif before hamza: bare letter + أَ (قِرأَتِي → قِراءَتِي، جأَكُمْ → جاءَكُمْ) — only if the corpus knows the result
    m = re.search('([\u0628-\u064A])أ(' + FA + ')', w)
    if m and re.search('[' + MK + ']', w) and not re.match('[' + MK + ']', w[m.end(1):m.end(1) + 1]):
        c = w[:m.end(1)] + 'اء' + FA + w[m.end():]
        if nv(c) >= 2 and nv(c) > nv(w):
            w = c
    # dropped final hamza after ي (البَدِيُ → البَدِيءُ، المُسِيُ → المُسِيءُ)
    m = re.search('ي([' + DA + KA + '\u064C\u064D])$', w)
    if m and len(re.sub('[' + MK + ']', '', w)) > 3:
        c = w[:m.start()] + 'يء' + m.group(1)
        if nv(c) >= 2 and nv(w) <= 1:
            w = c
    # extra alif before a final hamza in verbs (تَمْلاءُ → تَمْلَأُ، يُطْفَاءُ → يُطْفَأُ)
    m = re.search('([\u0628-\u064A])' + FA + '?اء([' + FA + DA + ']?)$', w)
    if m and re.search('[' + MK + ']', w):
        c = w[:m.end(1)] + FA + 'أ' + m.group(2)
        if nv(c) >= 2 and nv(w) <= 1:
            w = c
    if w != o:
        F.note('hamza_pattern', o, w)
    return w



def run():
    p = os.path.join(A, 'mafatih.js'); s = open(p, encoding='utf-8').read()
    assert s.startswith('window.MAF=') and s.endswith(';')
    M = json.loads(s[len('window.MAF='):-1])
    js = ("global.window=global;const fs=require('fs');eval(fs.readFileSync('%s/quran.js','utf8'));eval(fs.readFileSync('%s/b_nahj.js','utf8'));eval(fs.readFileSync('%s/b_sajj.js','utf8'));"
          "const a=[];QURAN.forEach(s=>s[2].forEach(t=>a.push(t)));BK.nahj.k.forEach(x=>a.push(x[1]));BK.nahj.t.forEach(x=>a.push(x[1]));BK.nahj.h.forEach(x=>a.push(x));BK.sajj.forEach(x=>a.push(x[2]));process.stdout.write(JSON.stringify(a))") % (A, A, A)
    ref = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
    F = Fixer(ref + [t for x in M['x'] for t in x[3]], mode='maf')
    F.extra = MANUAL
    # لا / ما glued to the next word (لايَمُوتُ → لا يَمُوتُ): split only when the rest is a known word and the glued form is not
    QB = collections.Counter(HR.sub('', w) for t in ref for w in re.findall('[\u0621-\u064A\u064B-\u0652\u0670]+', t))
    def unglue(m):
        pre, neg, rest = m.group(1), m.group(2), m.group(3)
        whole = HR.sub('', neg + rest); r = HR.sub('', rest)
        if len(r) >= 3 and QB[whole] == 0 and F.known(rest) >= 2 and not re.match('ن[\u064B-\u0652]*\u0651', rest):
            F.note('unglue_la_ma', m.group(0), pre + neg + ' ' + rest)
            return pre + neg + ' ' + rest
        return m.group(0)
    NV = collections.Counter(re.sub('[\u064B-\u0652\u0670]', '', w) for t in ref + [t for x in M['x'] for t in x[3]] for w in re.findall('[\u0621-\u064A\u064B-\u0652\u0670]+', t))
    for x in M['x']:
        out = []
        for t in x[3]:
            star = t.startswith('*'); body = t[1:] if star else t
            body = re.sub('([ء-يً-ْ])[‏‎]+(?=[ء-ي])', r'\1', body)
            body = re.sub('(?<=[\u0621-\u064A\u064B-\u0652])\u066a(?=[\u064B-\u0652\u0621-\u064A])', '\u062a', body)   # ا٪َّخَذَ → اتَّخَذَ
            body = body.replace('\u200d', '').replace('\xad', '').replace('^', '').replace('`', ' ')
            body = re.sub('_{5,}', '', body)
            # keep line structure: Fixer.text works on the whole paragraph but must not touch Persian lines
            fixed = '\n'.join(l if re.search('[پچژگیک]', l) else F.text(l) for l in body.split('\n'))
            fixed = re.sub('[\u0621-\u064A\u064B-\u0652\u0670]+', lambda m: maf_word(m.group(0), F, NV), fixed)
            fixed = re.sub('(^|[\\s(«])((?:و|ف)?(?:ما|لا)[\u064E]?)([يتنأ][\u064B-\u0652][^\\s،.؛:؟!)»]*)', unglue, fixed)
            fixed = re.sub('(^|\\s)(و?)لا[\u064E]?ن([\u064E]?\u0651|\u0651\u064E)', lambda m: m.group(1) + m.group(2) + 'لِأَنَّ' if HR.search(m.group(0)) else m.group(1) + m.group(2) + 'لأنّ', fixed)
            out.append(('*' if star else '') + fixed)
        x[3] = out
    # 2.63: reviewed word-by-word proofreading fixes (tools_fixmaf_words.tsv): split words joined, then single-token fixes
    from tools_fixar import loose
    W = [l.rstrip('\n').split('\t') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools_fixmaf_words.tsv'), encoding='utf-8') if not l.startswith('#')]
    B = '\u0621-\u064A\u064B-\u0652\u0670'
    rx = [(re.compile(loose(o).pattern if k == 'phrase' else '(?<![' + B + '])' + loose(o).pattern + '(?![' + B + '])'), n, o) for k, o, n in W]
    hits = collections.Counter()
    for x in M['x']:
        new = []
        for t in x[3]:
            for r, n, o in rx:
                t, c = r.subn(n, t); hits[o] += c
            new.append(t)
        x[3] = new
    miss = [o for k, o, n in W if not hits[o]]
    print('proofreading fixes applied:', sum(hits.values()), 'not found:', len(miss), ' '.join(miss[:20]))
    open(p, 'w', encoding='utf-8').write('window.MAF=' + json.dumps(M, ensure_ascii=False, separators=(',', ':')) + ';')
    print(F.report()); print('NEEDS MANUAL REVIEW:', ' '.join(F.manual))
if __name__ == '__main__':
    run()
