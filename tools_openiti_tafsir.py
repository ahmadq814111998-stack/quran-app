# Builds app/assets/tafsir_x/<id>/NNN.js (TAFX[id][s]={b:[blocks],m:[block index per ayah or -1]}) from
# OpenITI texts that came from altafsir.com (### | [surah], ### || [s.a] / [s.a-b] markers).
# Source: OpenITI corpus (github.com/OpenITI), CC BY-NC-SA 4.0 — text unchanged except removing OpenITI
# markup (line joins ~~, page markers PageV..P..., milestones ms...). Non-commercial app, same licence.
# Usage: python3 tools_openiti_tafsir.py <id> <openiti file>
import sys,re,json,os
tid,src=sys.argv[1],sys.argv[2]
NA=[7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]
txt=open(src,encoding='utf-8-sig').read()
txt=txt.split('#META#Header#End#',1)[-1]
# obvious source typos (letters split from their word), checked by hand against the context
FIX={'tb':[('كيف يبقون ال يوم القيامة','كيف يبقون إلى يوم القيامة'),('في ال أرحام','في الأرحام')]}
# spelling slips found by tools_tafsir_spell.py (unique misspelt word next to a very common word, not in the
# hunspell-ar dictionary) and kept only after reading each one in context; whole-word replace
import os as _os
SP=json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'tafsir_fixes.json'),encoding='utf-8'))
def clean(t):
    t=re.sub(r'\s*\n~~',' ',t)
    t=re.sub(r'\s*PageV\w+P\w+\s*',' ',t)
    t=re.sub(r'\s*\bms\d+\s*',' ',t)
    t=re.sub(r'^#+\s*\|+.*$','',t,flags=re.M)        # surah headers (### | [n - سورة …])
    t=re.sub(r'\s*#+\s*\|+\s*\[\d+ - [^\]]*\]','',t)  # same header glued to a line
    t=re.sub(r'^#\s?','',t,flags=re.M)                  # paragraph marks
    t=re.sub(r'\s#\s',' \n',t)                          # mid-line # = hemistich / heading separator
    for a,b in FIX.get(tid,[]): t=t.replace(a,b)
    for a,b in SP.get(tid,[]): t=re.sub(r'(?<![\u0621-\u064A])'+re.escape(a)+r'(?![\u0621-\u064A])',b,t)
    t=re.sub(r'[ \t]+',' ',t)
    t=re.sub(r' *\n *','\n',t);t=re.sub(r'\n{2,}','\n\n',t)
    return t.strip()
parts=re.split(r'^### \|\| \[(\d+)\.(\d+)(?:-(\d+))?\][^\n]*$',txt,flags=re.M)
by={}
for i in range(1,len(parts),4):
    s,a,b=int(parts[i]),int(parts[i+1]),int(parts[i+2] or parts[i+1]);body=clean(parts[i+3])
    if not body or s<1 or s>114: continue
    a=max(1,a);b=min(max(a,b),NA[s-1])
    d=by.setdefault(s,{'b':[],'m':[-1]*NA[s-1],'k':{}})
    k=(a,b)
    if k in d['k']: d['b'][d['k'][k]]+='\n\n'+body; continue
    d['k'][k]=len(d['b']);d['b'].append(body)
    for x in range(a,b+1):
        if 0<x<=NA[s-1] and d['m'][x-1]<0: d['m'][x-1]=d['k'][k]
os.makedirs('app/assets/tafsir_x/'+tid,exist_ok=True)
tot=cov=0
for s in range(1,115):
    d=by.get(s,{'b':[],'m':[-1]*NA[s-1]})
    cov+=sum(1 for x in d['m'] if x>=0)
    js='window.TAFX=window.TAFX||{};TAFX[%s]=TAFX[%s]||{};TAFX[%s][%d]=%s;'%((json.dumps(tid),)*3+(s,json.dumps({'b':d['b'],'m':d['m']},ensure_ascii=False,separators=(',',':'))))
    open('app/assets/tafsir_x/%s/%03d.js'%(tid,s),'w').write(js);tot+=len(js.encode())
print(tid,len(by),'surahs',cov,'/6236 ayat',tot,'bytes')
