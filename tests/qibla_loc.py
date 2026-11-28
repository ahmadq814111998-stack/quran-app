import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
        await pg.add_init_script("""window.__c=[];window.ZadApp={setReminders:function(){},askNotif:function(){},adhanInfo:function(){return '{"bat":true}'},
          loc:function(){return '29.3,47.9'},locFresh:function(){setTimeout(function(){onLoc(29.30,47.95,800,0)},50);setTimeout(function(){onLoc(29.3375,48.0255,12,1)},150)},
          compass:function(on,la,ln){__c.push([on,la,ln]);if(on)setTimeout(function(){onHead(240.5,1)},50)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(700)
        await pg.evaluate("location.hash='qibla'"); await pg.wait_for_timeout(300)
        print(await pg.inner_text('#qcal'))
        await pg.click('#qLoc'); await pg.wait_for_timeout(500)
        city=await pg.evaluate('JSON.stringify(zadTest.S.city)'); print(city)
        assert '"acc":12' in city and '"gps":1' in city
        print(await pg.inner_text('#locSt')); print(await pg.inner_text('#qok'), await pg.evaluate('__c'))
        await pg.screenshot(path='/home/claude/zad-work/shots/qibla.png',full_page=True)
        await pg.evaluate("location.hash='home'"); await pg.wait_for_timeout(200); print('after leave',await pg.evaluate('__c[__c.length-1]'))
        print('errs',errs); assert not errs; await b.close()
asyncio.run(main())
