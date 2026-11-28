import asyncio, datetime
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
        await pg.clock.install(time=datetime.datetime.fromisoformat('2026-11-26T17:00:00+03:00'))
        await pg.add_init_script("""localStorage.setItem('zad.v1',JSON.stringify({notif:{f:2,d:2,a:1,m:2,i:1},pl:{'2026-11-26':{d:1}}}));window.__r=[];
          window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return JSON.stringify({bat:true,done:['f|2026-11-26']})},openBattery:function(){},adhanStop:function(){}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(2500)
        r=await pg.evaluate('__r[__r.length-1]')
        wd=[x for x in r if x['kind']=='wd']; pl=[x for x in r if x['kind']=='pl']; tk=[x for x in r if x['kind']=='tick']
        print(len(wd), wd[0]); print(pl); print(len(tk))
        assert len(wd)==10 and wd[0]['at'] and 'كميل' in wd[0]['du'] and len(tk)>=9
        await pg.evaluate("location.hash='pray'"); await pg.wait_for_timeout(300)
        r=await pg.evaluate('__r[__r.length-1]'); pl=[x for x in r if x['kind']=='pl']; print(pl[0]); assert pl[0]['v']=='fd' and pl[0]['ns']=='f|2026-11-26'
        await pg.click('[data-pl="f"]'); await pg.wait_for_timeout(200)
        r=await pg.evaluate('__r[__r.length-1]'); pl=[x for x in r if x['kind']=='pl']; print('after untick',pl[0]); assert pl[0]['v']=='d'
        await pg.reload(); await pg.wait_for_timeout(800); print('after reload', await pg.evaluate("JSON.stringify(zadTest.S.pl['2026-11-26'])"))
        print('errs',errs); assert not errs; await b.close()
asyncio.run(main())
