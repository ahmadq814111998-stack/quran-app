# v2.56 «قوة الصوت»: boost seg, adhan max toggle, raise media volume, low-volume hint once
import asyncio, json
from playwright.async_api import async_playwright
MOCK="""window.VS=[];window.VI={boost:1,amax:true,mc:3,mm:15,ac:5,am:7};
window.ZadApp={setReminders:function(){},adhanInfo:function(){return '{}'},qPlay:function(){},qCtl:function(){},qState:function(){return '{}'},
 volInfo:function(){return JSON.stringify(VI)},volSet:function(j){VS.push(j);var o=JSON.parse(j);if('boost' in o)VI.boost=o.boost;if('amax' in o)VI.amax=!!o.amax;if(o.up)VI.mc=13}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':820})
        await pg.add_init_script(MOCK)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#set'); await pg.wait_for_timeout(600)
        ok(await pg.locator('#loudC').count()==1,'card in settings')
        ok(await pg.locator('[data-vl="b:1"].on').count()==1,'default level عالي')
        await pg.screenshot(path='/home/claude/zad-work/shots/loud_set.png',full_page=True)
        await pg.click('[data-vl="b:3"]'); await pg.wait_for_timeout(400)
        vs=await pg.evaluate('VS'); ok(json.loads(vs[-1])=={'boost':3},'seg sends boost 3')
        ok(await pg.locator('[data-vl="b:3"].on').count()==1,'seg re-rendered')
        await pg.click('[data-vl="a"]'); await pg.wait_for_timeout(400)
        vs=await pg.evaluate('VS'); ok(json.loads(vs[-1])=={'amax':0},'toggle sends amax 0')
        ok(await pg.locator('[data-vl="a"].on').count()==0,'toggle off')
        ok(await pg.locator('[data-vl="up"]').count()==1,'raise button when media low')
        await pg.evaluate('lowVolHint()'); await pg.wait_for_timeout(100)
        ok('صوت الجوال واطي' in (await pg.evaluate('document.body.innerText')),'low-volume hint toast')
        await pg.click('[data-vl="up"]'); await pg.wait_for_timeout(400)
        vs=await pg.evaluate('VS'); ok(json.loads(vs[-1])=={'up':'m'},'button sends up m')
        ok(await pg.locator('[data-vl="up"]').count()==0,'button hidden after raise')
        await pg.evaluate("VI.mc=2;document.querySelectorAll('.toast,#toast').forEach(function(x){x.textContent=''});lowVolHint()"); await pg.wait_for_timeout(100)
        ok(await pg.evaluate("document.body.innerText.indexOf('صوت الجوال واطي')")<0,'hint only once per session')
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#notif'); await pg.wait_for_timeout(600)
        ok(await pg.locator('#v-notif #loudC').count()==1,'card in notifications page')
        await pg.screenshot(path='/home/claude/zad-work/shots/loud_notif.png',full_page=True)
        src=open('app/assets/index.html').read()
        ok(src.count('lowVolHint();')>=2,'hint wired to Quran + dua play')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())
