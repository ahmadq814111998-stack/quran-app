# 2.52 full-review fixes: 30-day adhan horizon, test notification keeps the list, corrupted storage, dua/Quran audio state, dua bar per dua
import asyncio, json
from playwright.async_api import async_playwright
MOCK="""window.__r=[];window.__qp=[];window.__ctl=[];window.__st={on:false};
window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},loc:function(){return ''},askLoc:function(){},
 qPlay:function(j){var o=JSON.parse(j);__qp.push(o);__st=o.url?{on:true,single:true,pos:0,dur:100000}:{on:true,s:o.s,a:o.a}},
 qCtl:function(c){__ctl.push(c);if(c==='stop'){var was=__st;__st={on:false};setTimeout(function(){onQState('stop')},30)}},
 qState:function(){return JSON.stringify(__st)},dDlList:function(){return '{"files":{},"dir":"/d"}'}};"""
async def main():
    ok=True
    def chk(c,m):
        nonlocal ok; print(('✓ ' if c else '✗ ')+m); ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        # corrupted storage
        for bad in ['5','{"adj":null,"notif":null,"city":{"n":"x","lat":"","lng":null}}','[1,2]']:
            pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.add_init_script("localStorage.setItem('zad.v1',%s)"%json.dumps(bad))
            await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
            await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(800)
            chk(not errs and await pg.locator('#v-home .pt').count()>3, 'corrupted storage %s → app works %s'%(bad[:20],errs[:1])); await pg.close()
        pg=await b.new_page(timezone_id='Asia/Kuwait'); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK); await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(1200)
        r=await pg.evaluate("__r[__r.length-1]")
        ad=[x for x in r if x.get('kind') in ('adhan','prayer')]
        import time
        span=(max(x['t'] for x in ad)-time.time()*1000)/86400000
        chk(span>27, 'adhan items reach %.1f days ahead'%span)
        ids=[x['id'] for x in r]; chk(len(ids)==len(set(ids)),'reminder ids unique (%d)'%len(ids))
        await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(500)
        n0=len(r); await pg.click('#ntTest'); await pg.wait_for_timeout(200)
        r2=await pg.evaluate("__r[__r.length-1]")
        chk(any(x['id']==9999 for x in r2) and len(r2)>=n0, 'test notification added to the full list (%d items)'%len(r2))
        # Quran playing → dua play: bar must show playing controls
        await pg.evaluate("location.hash='p/2'"); await pg.wait_for_timeout(800)
        await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(1200)
        await pg.evaluate("location.hash=('t/'+MAF.f.filter(function(f){return /كميل/.test(f[0])})[0].slice(2,4).join('/')+'/'+encodeURIComponent('دعاء كميل'))"); await pg.wait_for_timeout(900)
        await pg.evaluate("__st={on:true,s:2,a:5}")
        await pg.click('#daBar [data-da^="p"]'); await pg.wait_for_timeout(300)
        chk('stop' not in await pg.evaluate('__ctl'), 'starting a dua does not send stop to the service')
        chk(await pg.locator('#daBar [data-da="tog"]').count()==1, 'dua bar shows pause while the dua plays')
        await pg.evaluate("onQState('play')"); await pg.wait_for_timeout(100)
        await pg.evaluate("location.hash='p/300'"); await pg.wait_for_timeout(700)
        chk(not await pg.evaluate("document.querySelector('[data-qb=stop]')&&document.querySelector('[data-qb=stop]').offsetParent!==null"), 'Quran bar not in playing state while a dua plays')
        chk('p/300' in await pg.evaluate('location.hash'), 'page kept')
        await pg.evaluate("location.hash=('t/'+MAF.f.filter(function(f){return /التوسل/.test(f[0])})[0].slice(2,4).join('/')+'/'+encodeURIComponent('دعاء التوسل'))"); await pg.wait_for_timeout(900)
        t=await pg.inner_text('#daBar'); chk('يشتغل الحين' in t and 'استمع' in t, 'other dua: shows its own ▶ + «يشتغل الحين» line')
        chk(not errs,'no page errors %s'%errs[:2])
        await b.close()
    print('ALL OK' if ok else 'FAILED')
asyncio.run(main())
