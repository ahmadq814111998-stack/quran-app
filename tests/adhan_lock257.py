# v2.57 stop the adhan on a locked phone: warning + «اسمح بشاشة الأذان فوق القفل» when Android refuses the full-screen intent
import asyncio
from playwright.async_api import async_playwright
async def run(p,fsi):
    b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
    pg=await b.new_page(viewport={'width':390,'height':820})
    await pg.add_init_script("window.OF=0;window.ZadApp={setReminders:function(){},adhanInfo:function(){return JSON.stringify({bat:true,fsi:%s})},openFsi:function(){OF++},volInfo:function(){return '{}'},volSet:function(){}}"%('true' if fsi else 'false'))
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
    await pg.goto('file:///home/claude/quran-app/app/assets/index.html#notif'); await pg.wait_for_timeout(600)
    n=await pg.locator('#fsiB').count()
    if not fsi:
        await pg.screenshot(path='/home/claude/zad-work/shots/lock257.png',full_page=True)
        await pg.click('#fsiB'); await pg.wait_for_timeout(200)
    of=await pg.evaluate('OF'); await b.close(); return n,of,errs
async def main():
    ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
    async with async_playwright() as p:
        n,of,e=await run(p,False); ok(n==1,'warning shown when fsi refused'); ok(of==1,'button opens settings'); ok(not e,'no errors %s'%e)
        n,of,e=await run(p,True); ok(n==0,'no warning when allowed'); ok(not e,'no errors %s'%e)
asyncio.run(main())
