import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
        await pg.add_init_script("""localStorage.setItem('zad.v1',JSON.stringify({notif:{f:0,d:0,a:0,m:0,i:0},dr:{nudba:0,ashura:1}}));window.__a=[];window.__r=[];
          window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return '{"n":"","f":"","playing":false}'},
          adhanDownload:function(u,n,k){__a.push('dl:'+k+':'+u)},openBattery:function(){__a.push('bat')},adhanStop:function(){}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(800)
        await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(300)
        await pg.click('#ntRec'); await pg.wait_for_timeout(900)
        S=await pg.evaluate('JSON.stringify([zadTest.S.notif,zadTest.S.pre,zadTest.S.dr.nudba,zadTest.S.dr.ashura])')
        await pg.click('#batB2'); await pg.wait_for_timeout(100)
        kinds=[x['kind'] for x in (await pg.evaluate('__r[__r.length-1]'))]
        print(S, await pg.evaluate('__a'), kinds.count('adhan'), kinds.count('prayer'))
        assert S=='[{"f":2,"d":2,"a":1,"m":2,"i":1},10,1,1]', S  # user's own ashura stays on
        print('errs',errs); assert not errs; await b.close()
asyncio.run(main())
