"""tools_data/istikhara.txt (page|g/p/m/n|meaning; written for Zad from the apparent sense of the page's first ayah) -> app/assets/ist.js: window.ISTQ={page:[verdict,meaning]}"""
import json
o={}
for l in open('tools_data/istikhara.txt',encoding='utf-8'):
    if l.strip(): p,v,t=l.rstrip('\n').split('|'); assert v in 'gpmn' and t; o[int(p)]=[v,t]
assert sorted(o)==list(range(1,604,2))
open('app/assets/ist.js','w',encoding='utf-8').write('window.ISTQ='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+';')
