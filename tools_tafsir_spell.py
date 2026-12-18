# Spelling-slip finder for the tafsir files (see HANDOFF 2.84). Needs hunspell + hunspell-ar (ar_SA) for the second pass.
import json,re,glob,collections,sys
def blocks(g):
    for f in sorted(glob.glob(g)):
        t=open(f).read();j=t[t.index('{"b"'):].rstrip(';');yield f,json.loads(j)['b']
G={'s':'app/assets/tafsir/*.js','z':'app/assets/tafsir_mz/*.js'}
for k in ['mj','tb','qm','fr','sd']:G[k]='app/assets/tafsir_x/%s/*.js'%k
D='[\u064B-\u065F\u0670\u0640]'
W=collections.Counter();occ={}
for k,g in G.items():
    for f,bs in blocks(g):
        for b in bs:
            b=re.sub(r'```arabic[\s\S]*?```','',b)
            for m in re.finditer(r'[\u0621-\u064A\u064B-\u065F\u0670\u0640]+',b):
                w=re.sub(D,'',m.group());
                if len(w)<4: continue
                W[w]+=1
                if W[w]<=2: occ.setdefault(w,[]).append((k,f.split('/')[-1],b[max(0,m.start()-30):m.end()+30].replace('\n',' ')))
L='ابتثجحخدذرزسشصضطظعغفقكلمنهويءآأإؤئةى'
def ed1(w):
    s=set()
    for i in range(len(w)+1):
        for c in L: s.add(w[:i]+c+w[i:])
        if i<len(w):
            s.add(w[:i]+w[i+1:])
            for c in L: s.add(w[:i]+c+w[i+1:])
        if i<len(w)-1: s.add(w[:i]+w[i+1]+w[i]+w[i+2:])
    s.discard(w);return s
# common orthographic variants are not typos
def variant(a,b):
    n=lambda x:re.sub('[أإآ]','ا',x).replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي')
    return n(a)==n(b)
C=[]
for w,c in W.items():
    if c!=1: continue
    best=max(((W[x],x) for x in ed1(w) if W.get(x,0)>=300 and not variant(w,x)),default=None)
    if best: C.append((best[0],w,best[1]))
C.sort(reverse=True)
print(len(C))
json.dump([(w,b,n,occ[w][0]) for n,w,b in C],open('/tmp/cands.json','w'),ensure_ascii=False)
for n,w,b in C[:80]: print(w,'→',b,n,'|',occ[w][0][0],occ[w][0][1],occ[w][0][2])
