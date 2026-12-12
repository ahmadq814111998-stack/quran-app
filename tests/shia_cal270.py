# 2.70: Shia (Sistani) month starts + occasions
import asyncio
from playwright.async_api import async_playwright
URL='file:///home/claude/quran-app/app/assets/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('zad.v1',JSON.stringify({hOff:-1}))")
        await pg.goto(URL); await pg.wait_for_timeout(800)
        H=lambda y,m,d:pg.evaluate(f"(()=>{{var h=zadTest.hijri(new Date({y},{m-1},{d},12));return [h.y,h.m,h.d]}})()")
        print('migrated hOff/hCal', await pg.evaluate("[zadTest.S.hOff,zadTest.S.hCal]"))
        cases=[((2026,12,11),[1448,7,1]),((2026,12,12),[1448,7,2]),((2026,12,13),[1448,7,3]),((2027,1,9),[1448,7,30]),((2027,1,10),[1448,8,1]),
               ((2027,2,9),[1448,9,1]),((2027,3,10),[1448,10,1]),((2027,3,9),[1448,9,29]),((2027,5,8),[1448,12,1]),((2027,5,15),[1448,12,8])]
        ok=True
        for (y,m,d),exp in cases:
            r=await H(y,m,d)
            if r!=exp: ok=False; print('BAD',y,m,d,r,exp)
        print('table ok',ok)
        # outside table -> umm al-qura
        print('2028', await H(2028,1,1))
        await pg.evaluate("zadTest.S.hCal='u'")
        print('UQ 12 Dec', await H(2026,12,12))
        await pg.evaluate("zadTest.S.hCal='s'")
        await pg.evaluate("location.hash='cal'"); await pg.wait_for_timeout(500)
        t=await pg.inner_text('#v-cal')
        print('cal has Hadi on 3 Rajab:', 'الهادي' in t, '| Abu Talib:', 'أبي طالب' in t)
        await pg.select_option('#hCal2','u'); await pg.wait_for_timeout(300)
        print('switched', await pg.evaluate("zadTest.S.hCal"))
        await pg.evaluate("location.hash='set'"); await pg.wait_for_timeout(400)
        print('set has select', await pg.locator('#hCal').count())
        print('ERRORS',errs)
        await b.close()
asyncio.run(main())
# 2.71: Raghaib = Thursday before the first Friday of Rajab (2026: Thu 10 Dec, 30 Jumada II)
async def rag():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(timezone_id='Asia/Kuwait')
        await pg.goto(URL);await pg.wait_for_timeout(600)
        r=await pg.evaluate("""(()=>{var o=[];for(var i=0;i<40;i++){var d=new Date(2026,11,1+i,12);var h=zadTest.hijri(d);(zadTest.evOn(h,d)).forEach(function(e){if(e[2].indexOf('الرغائب')>=0)o.push(d.toDateString())})}return o})()""")
        print('raghaib', r, 'OK' if r==['Thu Dec 10 2026'] else 'BAD')
        await b.close()
asyncio.run(rag())
