#!/usr/bin/env python3
"""Clean Mafatih text in app/assets/mafatih.js in place (2.60): dropped hamzas (شَيٌْ → شَيْءٌ, المَرُْ → المَرْءُ),
legacy lam-alif hamza, stacked/stranded harakat, bare alif with a vowel → أ/إ, RLM inside words. Mafatih's own style
(اَللّهُمَّ / اَلسَّلامُ at the start, ZWNJ in عليه‌السلام, Persian notes) is kept. Run after build_data.py."""
import json, os, re, subprocess
from tools_fixar import Fixer
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'assets')
# checked by hand in context (2.60)
MANUAL = [('يَنْفَعَُِني', 'يَنْفَعُنِي'), ('وَعَدْلََِكَ', 'وَعَدْلَكَ'), ('يُبْدُِ', 'يُبْدِئُ'), ('تُؤاَخِذَْنِي', 'تُؤاخِذْنِي'), ('وَأَقَْدِمِهْم', 'وَأَقْدَمِهِمْ'),
          ('لاتَشْغَِلْني', 'لا تَشْغَلْنِي'), ('وَالاَوَْجاعَ', 'وَالْأَوْجاعَ'), ('أَوَْلياَء', 'أَوْلِياءَ'), ('مَذُْوما', 'مَذْءُوماً'), ('كَثِيرًَة', 'كَثِيرَةً'),
          ('إمْرٌِ', 'امْرُؤٌ'), ('مُبْرٍِ', 'مُبْرِئٍ'), ('لَنُبوَِّنَّهُمْ', 'لَنُبَوِّئَنَّهُمْ'), ('بِحَقِِّ', 'بِحَقِّ'), ('سَيِِّ', 'سَيِّئِ'), ('لَِمخْلُوقٍ', 'لِمَخْلُوقٍ'),
          ('لَِمحْوِ', 'لِمَحْوِ'), ('ضَوُْ', 'ضَوْءُ'), ('بَدُْ', 'بَدْءُ'), ('كلاًًّ', 'كلّاً'), ('وَِلْدانٌ', 'وِلْدانٌ'), ('وَِفاقاً', 'وِفاقاً'), ('أَبْرَُ', 'أَبْرَأُ'),
          ('ماأَحْيَيْتَِني', 'ما أَحْيَيْتَنِي'), ('مُبْتَدَِ', 'مُبْتَدَإِ'), ('انُِيبُ', 'أُنِيبُ'), ('وَأَبُوُُ', 'وَأَبُوءُ'), ('نَِصيبا', 'نَصِيباً'), ('وَاََخْلَصَهُمْ', 'وَأَخْلَصَهُمْ'), ('اليَوْمَُ', 'اليَوْمُ')]


def run():
    p = os.path.join(A, 'mafatih.js'); s = open(p, encoding='utf-8').read()
    assert s.startswith('window.MAF=') and s.endswith(';')
    M = json.loads(s[len('window.MAF='):-1])
    js = ("global.window=global;const fs=require('fs');eval(fs.readFileSync('%s/quran.js','utf8'));eval(fs.readFileSync('%s/b_nahj.js','utf8'));eval(fs.readFileSync('%s/b_sajj.js','utf8'));"
          "const a=[];QURAN.forEach(s=>s[2].forEach(t=>a.push(t)));BK.nahj.k.forEach(x=>a.push(x[1]));BK.nahj.t.forEach(x=>a.push(x[1]));BK.nahj.h.forEach(x=>a.push(x));BK.sajj.forEach(x=>a.push(x[2]));process.stdout.write(JSON.stringify(a))") % (A, A, A)
    ref = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
    F = Fixer(ref + [t for x in M['x'] for t in x[3]], mode='maf')
    F.extra = MANUAL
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
            out.append(('*' if star else '') + fixed)
        x[3] = out
    open(p, 'w', encoding='utf-8').write('window.MAF=' + json.dumps(M, ensure_ascii=False, separators=(',', ':')) + ';')
    print(F.report()); print('NEEDS MANUAL REVIEW:', ' '.join(F.manual))
if __name__ == '__main__':
    run()
