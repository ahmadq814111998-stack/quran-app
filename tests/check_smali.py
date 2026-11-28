# Static check: .registers must cover locals + params (a wrong count crashes the app at launch).
import re,glob,sys
bad=0
for f in glob.glob('/home/claude/quran-app/app/smali/com/zad/app/*.smali'):
    s=open(f).read()
    for m in re.finditer(r'\.method ([^\n]*)\n(.*?)\.end method',s,re.S):
        sig,body=m.group(1),m.group(2);r=re.search(r'\.registers (\d+)',body)
        if not r: continue
        toks=re.findall(r'\[*(?:L[^;]+;|[ZBSCIFJD])',re.search(r'\((.*?)\)',sig).group(1))
        pc=sum(2 if t in('J','D') else 1 for t in toks)+(0 if ' static ' in ' '+sig else 1)
        vs=[int(x) for x in re.findall(r'\bv(\d+)\b',body)];mx=max(vs)+1 if vs else 0
        for w in re.findall(r'(?:move-result-wide|const-wide[^ ]*|iget-wide) v(\d+)',body): mx=max(mx,int(w)+2)
        if mx+pc>int(r.group(1)): print('BAD',f,sig);bad=1
print('smali registers OK' if not bad else 'FIX ABOVE');sys.exit(bad)
