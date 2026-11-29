import asyncio, datetime
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(timezone_id='Asia/Kuwait')
        await pg.clock.install(time=datetime.datetime.fromisoformat('2026-11-29T20:00:00+03:00'))
        await pg.add_init_script("""if(!localStorage.getItem('zad.v1'))localStorage.setItem('zad.v1',JSON.stringify({notif:{f:2,d:2,a:1,m:2,i:1},q:{strict:3}}));window.__r=[];window.__d=['f|2026-11-29|1'];
          window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return JSON.stringify({bat:true,done:__d})},openBattery:function(){},adhanStop:function(){}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(800)
        r=await pg.evaluate('__r[__r.length-1]'); today=[x['n'] for x in r if x['kind']=='time' and x['dk']=='2026-11-29']; print('times today',today); assert len(today)==5
        print('strict3 الصلاة', await pg.evaluate("__zadSim('ٱلصَّلَوٰةَ','الصلاة')")); assert await pg.evaluate("__zadSim('ٱلصَّلَوٰةَ','الصلاة')")>=0.9
        await pg.evaluate("location.hash='pray'"); await pg.wait_for_timeout(300)
        await pg.click('[data-pl="f"]'); await pg.wait_for_timeout(100)  # untick
        assert not (await pg.evaluate("zadTest.S.pl['2026-11-29'].f"))
        await pg.evaluate("__d.push('f|2026-11-29|2');document.dispatchEvent(new Event('visibilitychange'))"); await pg.wait_for_timeout(200)
        v=await pg.evaluate("zadTest.S.pl['2026-11-29'].f"); print('re-tick from widget →',v); assert v==1
        print('errs',errs); assert not errs; await b.close()
asyncio.run(main())
