# Builds app/assets/tafsir/NNN.js from Tafsir al-Safi (al-Fayd al-Kashani), Arabic text from
# github.com/app-furqan/quran-app-data (data/tafsir_safi_ar_en_ur.db, CC BY-ND 4.0 — text unchanged,
# only line-wraps joined). Usage: python3 tools_tafsir.py /path/tafsir_safi_ar.db
import sqlite3,sys,json,re,os
c=sqlite3.connect(sys.argv[1])
rows=c.execute("select m.surah_number,m.ayah_number,m.content_id,c.content from ayah_mapping m join content c using(content_id) order by m.surah_number,m.ayah_number,m.id").fetchall()
by={}
for s,a,cid,t in rows:
    d=by.setdefault(s,{'b':[],'ids':{},'m':{}})
    if cid not in d['ids']:
        t=re.sub(r'\n(?!\n)',' ',t)            # OCR line-wraps
        t=re.sub(r'[ \t]+',' ',t).strip()
        d['ids'][cid]=len(d['b']);d['b'].append(t)
    d['m'].setdefault(a,d['ids'][cid])
tot=0
for s,d in by.items():
    n=max(d['m']);m=[d['m'].get(a,-1) for a in range(1,n+1)]
    js='window.TAF=window.TAF||{};TAF[%d]=%s;'%(s,json.dumps({'b':d['b'],'m':m},ensure_ascii=False,separators=(',',':')))
    open('app/assets/tafsir/%03d.js'%s,'w').write(js);tot+=len(js.encode())
print(len(by),'surahs',tot,'bytes')
