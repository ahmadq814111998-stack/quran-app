# Builds app/assets/tafsir_mz/NNN.js from Tafsir al-Mizan (Allamah Tabatabai), original Arabic text from
# github.com/app-furqan/quran-app-data (data/tafsir_almizan_ar.db, CC BY-ND 4.0 — text unchanged; only
# whitespace normalised). Usage: python3 tools_mizan.py /path/tafsir_almizan_ar.db
import sqlite3,sys,json,re,os
c=sqlite3.connect(sys.argv[1])
rows=c.execute("select m.surah_number,m.ayah_number,m.content_id,c.content from ayah_mapping m join content c using(content_id) order by m.surah_number,m.ayah_number,m.id").fetchall()
def clean(t):
    # ayah code blocks: join the PDF line wraps inside them
    t=re.sub(r'```arabic\s*([\s\S]*?)```',lambda m:'```arabic\n'+re.sub(r'\s+',' ',m.group(1)).strip()+'\n```',t)
    t=re.sub(r'[ \t]+',' ',t)
    t=re.sub(r' *\n *','\n',t)
    t=re.sub(r'\n{3,}','\n\n',t)
    return t.strip()
by={}
for s,a,cid,t in rows:
    d=by.setdefault(s,{'b':[],'ids':{},'m':{}})
    if cid not in d['ids']:
        d['ids'][cid]=len(d['b']);d['b'].append(clean(t))
    d['m'].setdefault(a,d['ids'][cid])
os.makedirs('app/assets/tafsir_mz',exist_ok=True)
tot=0
for s,d in by.items():
    n=max(d['m']);m=[d['m'].get(a,-1) for a in range(1,n+1)]
    js='window.TAFZ=window.TAFZ||{};TAFZ[%d]=%s;'%(s,json.dumps({'b':d['b'],'m':m},ensure_ascii=False,separators=(',',':')))
    open('app/assets/tafsir_mz/%03d.js'%s,'w').write(js);tot+=len(js.encode())
print(len(by),'surahs',tot,'bytes')
