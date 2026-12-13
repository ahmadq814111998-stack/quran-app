# 2.75: new Mafatih audio (Uhud, Amir special ziyarat, Jamia, Dahw al-Ardh) + «أعمال» items linked to the duas they contain
import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    ok=True
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(viewport={'width':400,'height':800})
        await pg.add_init_script("window.ZadApp={setReminders:function(){}}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#duas'); await pg.wait_for_timeout(1500)
        exp={218:1,232:2,147:1,148:1,274:4,35:3,36:6,97:5,106:1,108:3,120:3,249:2,91:2}
        for x,n in exp.items():
            r=await pg.evaluate("(function(x){var a=zadTest.duaAudio(MAF.x[x][1],x);return a?a.map(function(t){return [t[0],t[1],t[2]||0,t[3]||'']}):null})(%d)"%x)
            good=r and len(r)>=n and all(isinstance(t[0],str) and t[0] and t[2]==0 for t in r)
            ok&=bool(good); print('PASS' if good else 'FAIL',x,len(r or []),(r or [['','']])[0][1])
        # links reuse existing tracks with «الدعاء · القارئ» labels
        lab=await pg.evaluate("zadTest.duaAudio(MAF.x[97][1],97).map(function(t){return t[1]}).join(' | ')")
        good='زيارة الحسين' in lab and 'دعاء كميل · ' in lab; ok&=good; print('PASS' if good else 'FAIL','labels',lab)
        # reader bar for a linked «أعمال» item shows the select with labels
        await pg.evaluate("location.hash='t/35/0/'+encodeURIComponent('أعمال ليلة الجمعة')"); await pg.wait_for_timeout(900)
        sel=await pg.evaluate("(function(){var s=document.getElementById('daSel');return s?[].map.call(s.options,function(o){return o.textContent}).join(' | '):''})()")
        good='كميل' in sel; ok&=good; print('PASS' if good else 'FAIL','bar',sel)
        await pg.screenshot(path='/tmp/dua275.png')
        ok&=not errs; print('errors',errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
asyncio.run(main())
