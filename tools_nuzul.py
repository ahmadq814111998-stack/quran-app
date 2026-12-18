# Builds app/assets/nuzul.js: NZ[s] = [[firstAyah,lastAyah,src,text],…]  src: 'mj' = «النزول:» section of مجمع البيان,
# 'mjm' = a paragraph of its «المعنى» that tells a reason of revelation, 'qm' = a paragraph of تفسير القمي that does.
# Reads the built app/assets/tafsir_x/{mj,qm} (run tools_openiti_tafsir.py first). Section split = secSplit() in index.html.
import json,re
LAB='المعنى|النزول|القراءة|الحجة|اللغة|الإعراب|الاعراب|النظم'
NZR=re.compile(r'نزلت|نزل في|نزلت في|سبب نزول|فأنزل الله|فنزلت|أنزلت في')
def secs(t):
    out=[];cur='';last=0
    for m in re.finditer(r'(^|[\s.:])('+LAB+r')\s*:',t):
        st=m.start()+len(m.group(1));out.append((cur,t[last:st]));cur=m.group(2);last=m.end()
    out.append((cur,t[last:]));return [x for x in out if x[1].strip()]
def paras(t):
    ps=[p.strip() for p in t.split('\n\n') if p.strip()];out=[]
    for i,p in enumerate(ps):
        if NZR.search(p):
            x=p
            if i+1<len(ps) and ps[i+1].startswith('"') and len(x)<900: x+='\n\n'+ps[i+1]   # the quoted narration that follows
            if x not in out: out.append(x[:1500]+('…' if len(x)>1500 else ''))
    return out
def L(k,s):
    t=open('app/assets/tafsir_x/%s/%03d.js'%(k,s)).read();return json.loads(t[t.index('{"b"'):].rstrip(';'))
NZ={};tot=0;n=0
for s in range(1,115):
    rows=[]
    for k in ('mj','qm'):
        d=L(k,s)
        for bi,b in enumerate(d['b']):
            ay=[i+1 for i,x in enumerate(d['m']) if x==bi]
            if not ay: continue
            if k=='mj':
                S=secs(b);tx=' '.join(x[1].strip() for x in S if x[0]=='النزول').strip()
                if len(tx)>=25: rows.append([ay[0],ay[-1],'mj',tx]);continue
                for p in paras('\n\n'.join(x[1] for x in S if x[0]=='المعنى')): rows.append([ay[0],ay[-1],'mjm',p])
            else:
                for p in paras(b): rows.append([ay[0],ay[-1],'qm',p])
    rows.sort(key=lambda r:(r[0],{'mj':0,'mjm':1,'qm':2}[r[2]]))
    if rows: NZ[s]=rows;n+=len(rows);tot+=sum(len(r[3]) for r in rows)
open('app/assets/nuzul.js','w').write('window.NZ='+json.dumps(NZ,ensure_ascii=False,separators=(',',':'))+';')
print(len(NZ),'surahs',n,'items',tot,'chars')
