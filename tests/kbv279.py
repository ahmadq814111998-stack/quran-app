# v2.79 🎬 video mode of «الذنوب الكبيرة»
import asyncio,re,sys
sys.path.insert(0,'/home/claude/quran-app/tests')
from playwright.async_api import async_playwright
SRC=open('/home/claude/quran-app/tests/kab277.py',encoding='utf-8').read();MOCK=re.search(r'MOCK="""(.*?)"""',SRC,re.S).group(1)+";ZadApp.openSet=function(x){calls.push(['set',x])};ZadApp.qState=function(){return JSON.stringify(Object.assign({pos:window.__p||0,dur:10000},__q))}"
SH='/home/claude/zad-work/shots/';U='file:///home/claude/quran-app/app/assets/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');ok=lambda c,m:print(('PASS ' if c else 'FAIL ')+m)
        pg=await b.new_page(viewport={'width':390,'height':844});await pg.add_init_script(MOCK);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''));E=pg.evaluate
        await pg.goto(U+'#bk/kb/35');await pg.wait_for_timeout(1500)
        await pg.click('text=🎬 فيديو');await pg.wait_for_timeout(700)
        ok(await E("location.hash")=='#kbv/35' and await E("calls.some(function(c){return c[0]==='play'})"),'opens and plays');ok(await E("calls.some(function(c){return c[1]==='awake1'})"),'screen stays on')
        await pg.screenshot(path=SH+'kv_title.png');await pg.wait_for_timeout(2600)
        kinds={}
        n=await E("zadTest.kbAll().filter(function(x){return x.i===35}).length")
        for j in range(n):
            k=await E("zadTest.kbAll()[zadTest.KB.k].q.k");await E("window.__p=4200");await pg.wait_for_timeout(1100)
            if k not in kinds: kinds[k]=1;await pg.screenshot(path=SH+'kv_%s.png'%k)
            if k=='d': ok(await pg.locator('#kvTx s.p').count()>0 and await pg.locator('#kvTx s.c').count()==1,'words follow the voice')
            if k=='v': ok(await pg.locator('#kvTx s').count()==0,'verse has no word-follow')
            fit=await E("(function(){var r=document.querySelector('#kvMid').getBoundingClientRect(),a=document.querySelector('#kvLab').getBoundingClientRect(),z=document.querySelector('#kvRf').getBoundingClientRect();return a.top>=r.top-2&&z.bottom<=r.bottom+2})()");ok(fit,'fits '+k)
            await E("window.__p=0");
            if j<n-1: await E("ZadApp.qCtl('next')");await pg.wait_for_timeout(200)
        ok(set(kinds)==set('dvhexr'),'all scenes %s'%kinds)
        await E("ZadApp.qCtl('next')");await pg.wait_for_timeout(300);ok(await E("location.hash")=='#kbv/36','next chapter')
        # every page of every section fits (portrait + landscape)
        for w,h in ((360,640),(800,360)):
            await pg.set_viewport_size({'width':w,'height':h});await pg.wait_for_timeout(100)
            bad=await E("""(function(){var T=document.querySelector('#kvTx'),M=document.querySelector('#kvMid').clientHeight,o=[];zadTest.kbAll().forEach(function(x){T.className=x.q.k==='v'?'v':'';document.querySelector('#kvRf').textContent=x.q.rf||'';document.querySelector('#kvLab').textContent=x.q.l;zadTest.kvPages(x.q).forEach(function(g,i){T.textContent=g.map(function(z){return z.w}).join(' ');var H=T.offsetHeight+document.querySelector('#kvRf').offsetHeight+document.querySelector('#kvLab').offsetHeight+26;if(H>M)o.push([x.t,x.q.k,i,H,M])})});return o})()""");ok(not bad,'all pages fit %dx%d %s %s'%(w,h,len(bad),bad[:3]))
        await pg.screenshot(path=SH+'kv_land.png');await pg.set_viewport_size({'width':390,'height':844})
        await E("document.querySelector('#v-kbv').classList.remove('hid')");await pg.click('[data-kv="tog"]');ok(await E("zadTest.KB.paused"),'pause')
        await pg.click('[data-kv="x"]');await pg.wait_for_timeout(500);ok(await E("location.hash")=='#bk/kb/36' and await E("calls.some(function(c){return c[1]==='awake0'})") and not await E("zadTest.KV.on") and await E("zadTest.KB.on"),'close keeps the audio')
        ok(not errs,'no errors %s'%errs);await b.close()
asyncio.run(main())
