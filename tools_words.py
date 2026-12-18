# Builds app/assets/w_roots.js (WR[s-1][a-1] = "id,id,…" Raghib entry per word of our quran.js text, -1 = none)
# and app/assets/mufradat.js (MF[id] = [headword, text]) for «📝 معاني الكلمات».
# Sources: Quranic Arabic Corpus morphology (github.com/mustafa0x/quran-morphology, GPL; word roots) and
# al-Raghib al-Isfahani, «مفردات ألفاظ القرآن», Arabic text from github.com/app-furqan/quran-app-data
# (raghib_mufradat.db, CC BY-ND 4.0 — text unchanged). Usage: python3 tools_words.py <quran-morphology.txt> <raghib.db>
import sys,re,json,sqlite3,subprocess
morph,db=sys.argv[1],sys.argv[2]
def norm(r): return r.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ؤ','و').replace('ئ','ي').replace('ى','ي').replace('ء','ا').replace('ة','ه')
c=sqlite3.connect(db)
rows=c.execute('select id,root,root_normalized,content from mufradat order by id').fetchall()
idx={};MF=[]
for i,(id_,root,rn,ct) in enumerate(rows):
    MF.append([root,ct.strip()])
    for k in {norm(rn),norm(root)}: idx.setdefault(k,i)
QR=set()
for _l in open(morph,encoding='utf-8'):
    _m=re.search(r'ROOT:([^|]+)',_l)
    if _m: QR.add(norm(_m.group(1)))
def find(r):
    n=norm(r)
    cands=[n]
    if len(n)==3 and n[1]==n[2]: cands.append(n[:2])          # مدد → مد
    if len(n)==3 and n[2] in 'وي': cands+= [n[:2]+'ي',n[:2]+'و',n[:2]+'ا']
    if len(n)==3 and n[1] in 'وي': cands+= [n[0]+'و'+n[2],n[0]+'ي'+n[2],n[0]+'ا'+n[2]]
    if n.startswith('ا'): cands.append('ء'+n[1:])
    for j,k in enumerate(cands):
        if j and len(k)==3 and k in QR and k!=n: continue   # a different Quranic root (أود ≠ أيد): no entry rather than a wrong one
        if k in idx: return idx[k]
    return -1
W={}
for line in open(morph,encoding='utf-8'):
    p=line.rstrip('\n').split('\t')
    if len(p)<4: continue
    s,a,w,_=map(int,p[0].split(':'))
    m=re.search(r'ROOT:([^|]+)',p[3]);l=re.search(r'LEM:([^|]+)',p[3])
    key=(s,a,w)
    W.setdefault(key,-2)
    if W[key]<0 and 'PREF' not in p[3] and 'SUFF' not in p[3]:
        r=find(m.group(1)) if m else -1
        if r<0 and l:                                   # fall back to the lemma (يد، أخ، ماء، ساعة، لو، إذا …)
            lm=norm(re.sub('[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]','',l.group(1)).replace('ٱ','ا'))
            r=idx.get(lm,-1)
        if r>=0 or W[key]==-2: W[key]=r
# our words (quran.js split on spaces) → morphology word, aligned by letters (2:181 «بعد ما» vs «بعدما», 37:130 «إل ياسين»)
q=subprocess.run(['node','-e',"global.window=global;require('vm').runInThisContext(require('fs').readFileSync('app/assets/quran.js','utf8'));console.log(JSON.stringify(QURAN.map(function(x){return x[2]})))"],capture_output=True,text=True).stdout
QT=json.loads(q)
MW={}
for line in open(morph,encoding='utf-8'):
    p=line.rstrip('\n').split('\t')
    if len(p)<4: continue
    s,a,w,_=map(int,p[0].split(':'));MW.setdefault((s,a),{});MW[(s,a)][w]=MW[(s,a)].get(w,'')+p[1]
L=lambda x:re.sub('[^\u0621-\u064A\u0671]','',x)
out=[];mis=0;cov=tot=0
for s in range(1,115):
    sa=[]
    for a,txt in enumerate(QT[s-1],1):
        ours=txt.split();mw=MW[(s,a)];spans=[];pos=0
        for w in sorted(mw): n=len(L(mw[w]));spans.append((pos,pos+n,w));pos+=n
        if len(ours)!=len(mw): mis+=1
        ids=[];pos=0
        for o in ours:
            w=next((w for st,en,w in spans if st<=pos<en),None)
            ids.append(W.get((s,a,w),-1) if w else -1);pos+=len(L(o))
        ids=[-1 if x<0 else x for x in ids]
        tot+=len(ours);cov+=sum(1 for x in ids if x>=0)
        sa.append(','.join(map(str,ids)))
    out.append(sa)
print('ayat with word-count mismatch',mis,'words',tot,'with entry',cov)
open('app/assets/w_roots.js','w').write('window.WR='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';')
open('app/assets/mufradat.js','w').write('window.MF='+json.dumps(MF,ensure_ascii=False,separators=(',',':'))+';')
