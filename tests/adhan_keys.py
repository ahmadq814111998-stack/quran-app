import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
        await pg.add_init_script("""localStorage.setItem('zad.v1',JSON.stringify({notif:{f:2,d:2,a:0,m:2,i:0}}));window.__r=[];
          window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return '{"n":"","f":"","playing":false,"bat":true}'},
          adhanTest:function(){},adhanStop:function(){},adhanClear:function(){},openBattery:function(){}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(800)
        ad=lambda: pg.evaluate("__r[__r.length-1].filter(function(x){return x.kind==='adhan'}).map(function(x){return x.keys})")
        k1=await ad(); assert k1 and all(x is True for x in k1), k1
        await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(300)
        assert await pg.locator('#akeysT.on').count()==1
        await pg.click('#akeysT'); await pg.wait_for_timeout(200)
        k2=await ad(); assert k2 and all(x is False for x in k2), k2
        assert await pg.locator('#akeysT.on').count()==0
        assert await pg.evaluate('zadTest.S.akeys')==0
        assert not errs, errs
        print('adhan_keys OK', len(k1), 'adhan items')
        await b.close()
asyncio.run(main())
