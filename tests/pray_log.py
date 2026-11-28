import asyncio, datetime
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
        await pg.clock.install(time=datetime.datetime.fromisoformat('2026-11-28T17:00:00+03:00'))
        await pg.add_init_script("""localStorage.setItem('zad.v1',JSON.stringify({notif:{f:2,d:2,a:1,m:2,i:1}}));window.__r=[];
          window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return JSON.stringify({n:'',f:'',playing:false,bat:true,done:['f|2026-11-28','d|2026-11-27']})},openBattery:function(){},adhanStop:function(){}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(800)
        r=await pg.evaluate('__r[__r.length-1]')
        tm=[x for x in r if x['kind']=='time']; ad=[x for x in r if x['kind']=='adhan']
        print('time items',len(tm),tm[0]); print('adhan item',{k:ad[0][k] for k in ('pk','dk','fade')})
        assert len(tm)>=45 and ad[0]['fade'] is True and ad[0]['pk']
        await pg.evaluate("location.hash='pray'"); await pg.wait_for_timeout(300)
        await pg.click('[data-pl="m"]'); await pg.wait_for_timeout(100)
        await pg.click('[data-qd="f:1"]'); await pg.click('[data-qd="f:1"]'); await pg.click('[data-qd="f:-1"]'); await pg.wait_for_timeout(100)
        st=await pg.evaluate('JSON.stringify([zadTest.S.pl,zadTest.S.qd])'); print(st)
        assert '"2026-11-28":{"f":1,"m":1}' in st and '"f":1,"d":0' in st
        el=await pg.query_selector('text=صلواتي اليوم'); await el.scroll_into_view_if_needed()
        await pg.screenshot(path='/home/claude/zad-work/shots/praylog.png')
        await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(300); await pg.click('#fadeT'); await pg.wait_for_timeout(100)
        r=await pg.evaluate('__r[__r.length-1]'); print('fade off', [x for x in r if x['kind']=='adhan'][0]['fade'])
        print('errs',errs); assert not errs; await b.close()
asyncio.run(main())
