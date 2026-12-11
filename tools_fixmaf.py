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
          ('عندالله عزّوجلّ', 'عند الله عزّ وجلّ'), ('الله، الله اكبر.', 'الله، الله أكبر.'), ('لا بشئ', 'لا بشيء'), ('حوي علي أهمّ', 'حوى على أهمّ'), ('ومتي تُكثر', 'ومتى تُكثر')]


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
            fixed = re.sub('(^|[\\s(«])((?:و|ف)?(?:ما|لا)[\u064E]?)([يتنأ][\u064B-\u0652][^\\s،.؛:؟!)»]*)', unglue, fixed)
            fixed = re.sub('(^|\\s)(و?)لا[\u064E]?ن([\u064E]?\u0651|\u0651\u064E)', lambda m: m.group(1) + m.group(2) + 'لِأَنَّ' if HR.search(m.group(0)) else m.group(1) + m.group(2) + 'لأنّ', fixed)
            out.append(('*' if star else '') + fixed)
        x[3] = out
    open(p, 'w', encoding='utf-8').write('window.MAF=' + json.dumps(M, ensure_ascii=False, separators=(',', ':')) + ';')
    print(F.report()); print('NEEDS MANUAL REVIEW:', ' '.join(F.manual))
if __name__ == '__main__':
    run()
