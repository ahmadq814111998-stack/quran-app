# Second spelling pass (HANDOFF 2.86): ة written as ه, words run together, words split by a space. Prints candidates to review by hand.
import json,re,glob,collections
G={k:'app/assets/tafsir_x/%s/*.js'%k for k in ['mj','tb','qm','fr','sd']}
Gall=dict(G);Gall['s']='app/assets/tafsir/*.js';Gall['z']='app/assets/tafsir_mz/*.js'
D='[\u064B-\u065F\u0670\u0640]'
W=collections.Counter();occ={};bigram=collections.Counter()
def toks(b): return [re.sub(D,'',m.group()) for m in re.finditer(r'[\u0621-\u064A\u064B-\u065F\u0670\u0640]+',b)]
for k,g in Gall.items():
    for f in sorted(glob.glob(g)):
        t=open(f).read();bs=json.loads(t[t.index('{"b"'):].rstrip(';'))['b']
        for b in bs:
            b=re.sub(r'```arabic[\s\S]*?```','',b);T=toks(b)
            for i,w in enumerate(T):
                W[w]+=1
                if k in G and W[w]<=2:
                    j=b.find(w);occ.setdefault(w,(k,b[max(0,j-30):j+len(w)+30].replace('\n',' ')))
                if k in G and i+1<len(T): bigram[(w,T[i+1])]+=1
out=[]
# 1) taa marbuta written as haa (and vice versa) at word end
for w,c in W.items():
    if c>2 or w not in occ or len(w)<4: continue
    if w.endswith('ه'):
        a=w[:-1]+'ة'
        if W[a]>=60*c: out.append(('ة',w,a,W[a],occ[w]))
# 2) joined words: w unseen-ish, = x+y with both frequent
for w,c in W.items():
    if c>1 or w not in occ or len(w)<6: continue
    best=None
    for i in range(2,len(w)-1):
        x,y=w[:i],w[i:]
        if W[x]>=500 and W[y]>=500 and len(y)>=2:
            s=min(W[x],W[y])
            if not best or s>best[0]: best=(s,x+' '+y)
    if best: out.append(('join',w,best[1],best[0],occ[w]))
# 3) split words: bigram (x,y) rare, x+y frequent, x not a word on its own
for (x,y),c in bigram.items():
    if c>1: continue
    z=x+y
    if W[z]>=200 and W[x]<5 and len(x)>=1:
        out.append(('split',x+' '+y,z,W[z],occ.get(x) or occ.get(y) or ('?','')))
json.dump(out,open('/tmp/o2.json','w'),ensure_ascii=False)
print(len(out))
for i,(t,w,a,n,o) in enumerate(out): print(i,t,w,'>',a,n,'|',o[0],o[1][5:70])
