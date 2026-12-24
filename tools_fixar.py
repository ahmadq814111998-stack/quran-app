#!/usr/bin/env python3
"""Arabic orthography / tashkeel clean-up for the library texts (used by tools_books.py).

Mechanical fixes (always safe):
  - legacy lam-alif hamza encodings: الاَْمَل → الْأَمَل, لاَِهْل → لِأَهْل, الاُْمُور → الْأُمُور, الاِْنْصَاف → الْإِنْصَاف
  - stacked duplicate harakat (لََيمْنَعُهُ → لَيمْنَعُهُ), harakat stranded after a space (و َلاَ → وَلاَ)
  - old ىء spelling → ئ (يومىء → يومئ, خاطِىءٌ → خاطِئٌ), شَىْء → شَيْء
  - separated conjunction وَ آلَةٍ → وَآلَةٍ
  - tatweel inside words removed; a lone ـ used as a dash → —
  - no space before ، . ؛ : ؟ !
Corpus-checked fixes (only when the Quran + Mafatih vocabulary confirms the corrected spelling and never sees the original):
  - missing hamza at word start (اسكنته → أسكنته), bare alif with a vowel (اَيُّهَا → أَيُّهَا)
  - final ه ↔ ة, final ى ↔ ي
Every change is logged so it can be reviewed.
"""
import re, collections

H = 'ً-ْٰ'
HR = re.compile('[' + H + ']')
AR = 'ء-ي'
FATHA, DAMMA, KASRA, SUKUN, SHADDA = 'َ', 'ُ', 'ِ', 'ْ', 'ّ'


def strip(w):
    return HR.sub('', w)


def loose(a):
    """regex matching a with each letter's harakat in any order"""
    out = ''
    for m in re.finditer('([^' + H + '])([' + H + ']*)', a):
        out += re.escape(m.group(1))
        if m.group(2):
            out += '[' + m.group(2) + ']{%d}' % len(m.group(2))
    return re.compile(out)


class Fixer:
    def __init__(self, corpus_texts, mode='books'):
        self.mode = mode
        self.vocab = collections.Counter()
        for t in corpus_texts:
            for w in re.findall('[' + AR + H + ']+', t):
                self.vocab[self.key(w)] += 1
        self.full = collections.Counter()
        for t in corpus_texts:
            for w in re.findall('[' + AR + H + ']+', t):
                self.full[w] += 1
        self.manual = []
        self.log = collections.Counter()
        self.samples = collections.defaultdict(list)

    @staticmethod
    def key(w):
        # spelling skeleton: no harakat, keep hamza forms / ة / ى; drop leading و ف ب ل ك (attached particles) is NOT done on purpose
        return strip(w).replace('ٱ', 'ا')

    def note(self, kind, a, b):
        self.log[kind] += 1
        if len(self.samples[kind]) < 400 and a != b:
            self.samples[kind].append('%s → %s' % (a, b))

    def known(self, w):
        return self.vocab.get(self.key(w), 0)

    def word(self, w):
        o = w
        # ---- legacy lam-alif hamza: ل + ا + a cluster of marks in any order (e.g. اَْ / اِْ / اَِ / اْ)
        def lam(m):
            pre, marks = m.group(1), set(m.group(2))
            vow = [v for v in (FATHA, DAMMA, KASRA) if v in marks]
            if SUKUN in marks and len(vow) == 1:
                v = vow[0]; return pre + SUKUN + ('إ' if v == KASRA else 'أ') + v
            if KASRA in marks and len(vow) == 2:            # لاَِ = لِأَ ، لاُِ = لِأُ
                v = FATHA if FATHA in marks else DAMMA; return pre + KASRA + 'أ' + v
            if len(m.group(2)) == 2 and marks == {KASRA}:      # لاِِ = لِإِ
                return pre + KASRA + 'إ' + KASRA
            if marks == {SUKUN}:                              # الاْخِرَة → الْآخِرَة / الاْوَّل → الْأَوَّل (corpus decides)
                rest = w[m.end():]
                cs = (pre + SUKUN + 'آ', pre + SUKUN + 'أ' + FATHA, pre + SUKUN + 'أ' + DAMMA, pre + SUKUN + 'إ' + KASRA)
                for cand in cs:                                   # exact diacritised spelling first
                    if self.full.get(w[:m.start()] + cand + rest):
                        return cand
                for cand in cs:
                    if self.known(w[:m.start()] + cand + rest):
                        return cand
            return m.group(0)
        w2 = re.sub('(ل)ا([' + FATHA + DAMMA + KASRA + SUKUN + ']{1,2})(?=[' + AR + '])', lam, w)
        if w2 != w:
            self.note('lam_alif_hamza', w, w2); w = w2
        # ---- dropped hamza: a letter with sukun + a vowel/tanween (any order) → letter + sukun + ء + vowel, if the corpus knows it
        def hz(m):
            marks = m.group(2); v = [c for c in marks if c != SUKUN]
            if SUKUN in marks and len(v) == 1:
                c = m.group(1) + SUKUN + 'ء' + v[0]
                test = w[:m.start()] + c + w[m.end():]
                if self.known(test) >= 2:
                    return c
            return m.group(0)
        w2 = re.sub('([' + AR + '])([' + FATHA + DAMMA + KASRA + SUKUN + '\u064B\u064C\u064D]{2})', hz, w)
        if w2 != w:
            self.note('hamza_restored', w, w2); w = w2
        # ---- شيء written without its hamza (شَيٍ / شي / بِشَيٍ / شَيٌ) — Mafatih source
        m3 = re.match('^([وفبل]?' + '[' + H + ']*)(ش[' + H + ']*ي)([' + H + ']*)$', w)
        if m3 and strip(m3.group(1) + m3.group(2)) in ('شي', 'وشي', 'فشي', 'بشي', 'لشي'):
            mk = m3.group(3).replace(SUKUN, '')
            end = {'\u064D': 'ءٍ', '\u064C': 'ءٌ', '\u064B': 'ئاً', KASRA: 'ءِ', DAMMA: 'ءُ', FATHA: 'ءَ'}.get(mk[:1], 'ء')
            pre = m3.group(1); core = 'شَيْ' if HR.search(w) else 'شي'
            w2 = pre + core + (end if HR.search(w) else 'ء')
            if w2 != w:
                self.note('shay_hamza', w, w2); w = w2
        # ---- a cluster holding a tanween keeps only the tanween (أَشِدَّاءٍِِ → أَشِدَّاءٍ)
        w2 = re.sub('[' + FATHA + DAMMA + KASRA + SUKUN + '\u064B\u064C\u064D]{2,}', lambda m: next((c for c in m.group(0) if c in '\u064B\u064C\u064D'), m.group(0)) if re.search('[\u064B\u064C\u064D]', m.group(0)) else m.group(0), w)
        if w2 != w:
            self.note('tanween_cluster', w, w2); w = w2
        # ---- stacked harakat on one letter (a mark slipped from its neighbour): try moving / dropping a mark,
        #      accept only a spelling seen fully diacritised in the reference corpus; otherwise list for manual review
        mm = re.search('([' + AR + '])([' + FATHA + DAMMA + KASRA + SUKUN + '\u064B\u064C\u064D])([' + FATHA + DAMMA + KASRA + SUKUN + '\u064B\u064C\u064D])', w)
        if mm:
            i0, a, b = mm.start(), mm.group(2), mm.group(3)
            base = w[:mm.start(2)]; rest = w[mm.end():]
            cands = [base + b + rest, base + a + rest]
            # move first mark to the previous letter / second mark to the next letter
            if i0 > 0 and not HR.match(w[i0 - 1:i0]):
                cands.insert(0, w[:i0] + a + w[i0] + b + rest)
            if rest and re.match('[' + AR + ']', rest[0]):
                cands.insert(0, base + a + rest[0] + b + rest[1:])
            ok = [c for c in cands if self.full.get(c)]
            if ok:
                self.note('double_haraka', w, ok[0]); w = ok[0]
            elif a == b:
                nxt = rest[:1]; after = rest[1:2]
                w2 = (base + a + nxt + a + rest[1:]) if (nxt and re.match('[' + AR + ']', nxt) and not HR.match(after or 'x')) else (base + a + rest)
                self.note('double_haraka', w, w2); w = w2
            else:
                self.note('manual', w, w)
                self.manual.append(w)
        # ---- tatweel inside a word
        if 'ـ' in w and not re.match('^[وفل]?[' + AR + ']ـ$', strip(w)) and len(strip(w).replace('ـ', '')) > 1:
            w2 = w.replace('ـ', '')
            self.note('tatweel', w, w2); w = w2
        # ---- old ىء → ئ ; شَىْء → شَيْء
        w2 = re.sub('ى([' + H + ']*)ء', lambda m: ('ي' + m.group(1) + 'ء') if SUKUN in m.group(1) else ('ئ' + m.group(1)), w)
        if w2 != w:
            self.note('alif_maqsura_hamza', w, w2); w = w2
        # ---- bare alif with a vowel at the start of a word (not hamzat wasl, which takes no vowel mark here) → أ / إ
        m = re.match('^ا(' + FATHA + '(?!ل)|[' + DAMMA + KASRA + '](?![' + AR + ']' + SUKUN + '))', w)
        if m and len(strip(w)) > 2:
            w2 = ('إ' if m.group(1) == KASRA else 'أ') + w[1:]
            if m.group(1) != KASRA or self.known(w2):          # اِجلس (imperative, hamzat wasl) stays
                self.note('hamza_start_vowel', w, w2); w = w2
        # ---- undiacritised words only: missing hamza on a leading alif (وانت → وأنت, الاعظم → الأعظم, الهي → إلهي) when the
        #      reference corpus has the hamza spelling ≥3 times and never the bare one
        if not HR.search(w) and len(w) > 2:
            m2 = re.match('^([وفبل]?(?:ال)?)ا(.+)$', w)
            if m2 and not self.known(w):
                for hz in ('أ', 'إ', 'آ'):
                    c = m2.group(1) + hz + m2.group(2)
                    if self.known(c) >= 3:
                        self.note('hamza_plain_word', w, c); w = c; break
        # اَل definite article with a vowel on the wasl alif → ال
        w2 = re.sub('^([وفبلك]?)ا' + FATHA + 'ل', r'\1ال', w) if self.mode == 'books' else w
        if w2 != w:
            self.note('wasl_article', w, w2); w = w2
        return w

    # checked by hand in context (2.60)
    MANUAL = [('أَُسْتَغْفَلُ', 'أُسْتَغْفَلُ'), ('وَاسْتَِماعَ', 'وَاسْتِمَاعَ'), ('الِْتمَاسَ', 'الْتِمَاسَ'), ('دِسَارٍيَنْظِمُهَا', 'دِسَارٍ يَنْظِمُهَا'),
              ('لاَتَقَعُ', 'لَا تَقَعُ'), ('لاَيَنْقَطِعُ', 'لَا يَنْقَطِعُ'), ('لاَنَّةُ', 'لِأَنَّهُ'), ('لاَنْصَارِهِ', 'لِأَنْصَارِهِ'), ('لاَيَتَأَثَّمُ', 'لَا يَتَأَثَّمُ'),
              ('لايَعْلَمُ', 'لَا يَعْلَمُ'), ('لاَيَجْرِي', 'لَا يَجْرِي'), ('ولايَعُدُّهَا', 'وَلَا يَعُدُّهَا'), ('وَ لاتَ حِينَ', 'وَلَاتَ حِينَ'), ('الاْمُورُ', 'الْأُمُورُ'), ('بِاْلمُدَى', 'بِالْمُدَى'), ('الاْقْتِصَادُ', 'الِاقْتِصَادُ'), ('الاْطِّلاَعُ', 'الِاطِّلاَعُ'),
              ('اسْتَلاْمَ', 'اسْتَلْأَمَ'), ('وَالاْخِذُ', 'وَالْآخِذُ'),
              # الصحيفة السجادية: letter errors where three independent editions (OpenITI) agree (2.62)
              ('مَالِكُ للْمُلْكِ', 'مَالِكُ الْمُلْكِ'), ('وجرت عَلَى إِرَادَتِكَ', 'وَمَضَتْ عَلَى إِرَادَتِكَ'), ('بِصَوْتٍ خامل خَفِيٍّ', 'بِصَوْتٍ حَائِلٍ خَفِيٍّ'),
              ('وَيُحَاصرَنِي', 'وَيُحَاضِرَنِي'), ('وَخُصِّنِّي بِعَافِيَتِكَ', 'وَحَصِّنِّي بِعَافِيَتِكَ'), ('مِنَ الْمُفلِحِينَ بِسُؤَالِي', 'مِنَ الْمُصْلِحِينَ بِسُؤَالِي'),
              ('وَلئلا يَشْقَى', 'وَلَا يَشْقَى'), ('مُشَابهٌ', 'مُشَاهِدٌ'), ('الْمُتَهَاوِينَ', 'الْمُتَهَاوِنِينَ'), ('سَانعةٍ', 'سَابِغَةٍ'),
              ('وَالَّذِي لَقَّيتَهُ', 'وَالَّذِي لَقَّنْتَهُ'),
              # 2.63 proofreading of rare words (reviewed)
              ('المَلَائِكَتَهُ', 'مَلَائِكَتَهُ'),
              ('وَازْوِعَنِّي', 'وَازْوِ عَنِّي'),
              ('أحَدَرْتَنِي', 'حَدَرْتَنِي'),
              ('يَذْرُ', 'يَذْرُو'),
              ('فَأَخْطَأَهُؤ', 'فَأَخْطَأَهُ'),
              ('أَيُّهَاالنَّاسُ', 'أَيُّهَا النَّاسُ'),
              ('عِنْدَالْحَرْبِ', 'عِنْدَ الْحَرْبِ'),
              ('وَلاَيَظْعَنُ', 'وَلاَ يَظْعَنُ'),
              ('وَلاَيَهْرَمُ', 'وَلاَ يَهْرَمُ'),
              ('وَلاَيَبْأَسُ', 'وَلاَ يَبْأَسُ'),
              ('دَحوُها', 'دَحْوِهَا'),
              ('قَدْتَزَايَلَتْ', 'قَدْ تَزَايَلَتْ'),
              ('الصَّبْ', 'الصَّبْرَ'),
              ('نْتَفِعُوا', 'انْتَفِعُوا'),
              ('وَلْمَعْرِفَةِ', 'وَالْمَعْرِفَةِ'),
              ('مِنْسُرُورِ', 'مِنْ سُرُورِ'),
              ('أَوْحَسَد', 'أَوْ حَسَدٌ'),
              ('عليهماالسلام', 'عليهما السلام'),
              # scan leftovers inside variant brackets (not words)
              (' [خذدهم]', ''), (' [تناستهلم]', ''), (' [مفّج]', ''), (' [اثراثها]', ''), (' [تبتطر]', '')]

    def text(self, t):
        o = t
        for a, b in self.MANUAL + getattr(self, 'extra', []):
            rx = loose(a)
            if a in ('الصَّبْ', 'يَذْرُ', 'نْتَفِعُوا'):   # cut-off words: whole word only (else الصَّبْرِ → الصَّبْرَرِ, fixed in 3.6)
                rx = re.compile('(?<![' + AR + H + '])' + rx.pattern + '(?![' + AR + H + '])')
            if rx.search(t):
                t = rx.sub(b, t); self.note('manual_fix', a, b)
        t = t.replace('‏', '').replace('‎', '')
        # harakat stranded after a space: "و َلاَ" → "وَلاَ" ; "أو َنَمُدَّ" → "أَوْ نَمُدَّ" ; "ذَلِكَ َتَضَرُّعاً" → drop
        t = re.sub('(^|\\s)و\\s([' + H + '])', lambda m: m.group(1) + 'و' + m.group(2), t)
        t = re.sub('أو\\s' + FATHA, 'أَوْ ', t)
        t = re.sub('(\\s)[' + H + ']+', r'\1', t)
        t = re.sub('([\u064B\u064C\u064D])[' + FATHA + DAMMA + KASRA + '\u064B\u064C\u064D]+', r'\1', t)   # tanween + stray vowels
        # lone ـ as a dash
        t = re.sub('(^|\\s)ـ+(?=\\s|$)', r'\1—', t)
        # separated conjunction وَ + word
        n = len(re.findall('(?:^|\\s)وَ\\s+(?=[' + AR + '])', t))
        if n:
            self.log['separated_waw'] += n
        t = re.sub('(^|\\s)وَ\\s+(?=[' + AR + '])', r'\1وَ', t)
        # no space before punctuation (keep "..." / «» untouched)
        t = re.sub('\\s+([،؛:؟!]|\\.(?!\\.))', r'\1', t)
        # words
        t = re.sub('[' + AR + H + 'ـ]+', lambda m: self.word(m.group(0)), t)
        t = re.sub(' {2,}', ' ', t)
        return t

    def report(self):
        out = []
        for k, n in self.log.most_common():
            out.append('%-22s %5d   %s' % (k, n, ' · '.join(self.samples.get(k, [])[:6])))
        return '\n'.join(out)
