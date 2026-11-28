import asyncio, datetime
from playwright.async_api import async_playwright
INIT="""localStorage.setItem('zad.v1',JSON.stringify({notif:{f:2,d:2,a:1,m:2,i:1}}));window.__r=[];
 window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return '{"n":"","f":"","playing":false}'},openBattery:function(){},adhanStop:function(){}}"""
async def run(b, when):
    pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
    await pg.clock.install(time=datetime.datetime.fromisoformat(when))
    await pg.add_init_script(INIT); errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
    await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(800)
    return pg, errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg,errs=await run(b,'2026-11-28T17:00:00+03:00')
        await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(300)
        await pg.click('[data-dr="layl"]'); await pg.wait_for_timeout(100)
        await pg.select_option('[data-drl]','90'); await pg.wait_for_timeout(100)
        r=await pg.evaluate('__r[__r.length-1]')
        T=lambda w:[x for x in r if w in x.get('title','')]
        print('adua',len(T('بعد أذان')),T('بعد أذان')[0]['go'],'layl',len(T('صلاة الليل')),T('صلاة الليل')[0]['text'],'ghusl',[x['t'] for x in T('غسل')][:1],'bid',len(T('البيض')),'imsak',len(T('الإمساك')))
        assert len(T('بعد أذان'))>=40 and len(T('صلاة الليل'))>=9 and T('غسل')
        ids=[x['id'] for x in r]; assert len(ids)==len(set(ids))
        await pg.evaluate("location.hash='adua/m'"); await pg.wait_for_timeout(400)
        txt=await pg.inner_text('#sheet'); assert 'بإقْبالِ لَيْلِكَ' in txt and 'قَلْبي بارّاً' in txt; print('sheet ok')
        await pg.screenshot(path='/home/claude/zad-work/shots/adua.png')
        print('errs',errs); assert not errs
        pg,errs=await run(b,'2026-12-20T17:00:00+03:00')
        r=await pg.evaluate('__r[__r.length-1]'); print('dec20 bid',[x.get('title','') for x in r if 'البيض' in x.get('title','')])
        pg,errs=await run(b,'2027-02-15T17:00:00+03:00')
        r=await pg.evaluate('__r[__r.length-1]'); print('feb15 imsak',len([x for x in r if 'الإمساك' in x.get('title','')]),'bid',len([x for x in r if 'البيض' in x.get('title','')]))
        assert not errs; await b.close()
asyncio.run(main())
