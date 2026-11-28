import asyncio, sys
from playwright.async_api import async_playwright
URL='file:///home/claude/quran-app/app/assets/index.html'
SH='/home/claude/zad-work/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
        await pg.goto(URL); await pg.wait_for_timeout(800)
        await pg.screenshot(path=SH+'home.png',full_page=True)
        print(await pg.evaluate("(()=>{var T=zadTest.prayTimes(new Date(2026,10,28,12),29.3759,47.9774);var o={};for(var k in T)o[k]=T[k]&&T[k].toTimeString().slice(0,5);return JSON.stringify(o)})()"))
        print(await pg.evaluate("JSON.stringify(zadTest.hijri(new Date()))"), 'qibla', await pg.evaluate("zadTest.qiblaDir(29.3759,47.9774)"))
        for h in ['pray','quran','s/2/255','s/1','duas','t/49/0','more','qibla','cal','tasbih','set']:
            await pg.evaluate(f"location.hash='{h}'"); await pg.wait_for_timeout(1500 if h in('quran','duas','s/2/255') else 500)
            await pg.screenshot(path=SH+h.replace('/','_')+'.png')
        # search
        await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(500)
        await pg.click('[data-dt=search]'); await pg.fill('#ds','كميل'); await pg.wait_for_timeout(1200)
        print('dua search:', (await pg.inner_text('#dr'))[:200].replace('\n',' | '))
        await pg.click('[data-dt=fav]'); await pg.wait_for_timeout(300)
        await pg.click('#v-duas .li:has-text("زيارة عاشوراء")'); await pg.wait_for_timeout(900)
        await pg.screenshot(path=SH+'ashura.png')
        await pg.evaluate("location.hash='quran'"); await pg.wait_for_timeout(500)
        await pg.click('[data-qt=search]'); await pg.fill('#qs','الله نور السماوات'); await pg.wait_for_timeout(1800)
        print('q search:', (await pg.inner_text('#qr'))[:150].replace('\n',' | '))
        await pg.evaluate("location.hash='tasbih'"); await pg.wait_for_timeout(300)
        for i in range(35): await pg.click('#tbB')
        print('tasbih', await pg.evaluate("JSON.stringify(zadTest.S.tas)"))
        print('ERRORS', errs)
        await b.close()
asyncio.run(main())
