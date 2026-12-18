# v2.89: 🌙 آية اليوم مع معناها — sheet from the home card, deep link #aod, daily notification with the meaning
import asyncio,json
from playwright.async_api import async_playwright
MOCK="window.__rem=null;window.ZadApp={setReminders:function(j){window.__rem=j},askNotif:function(){}}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK)
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#home'); await pg.wait_for_timeout(7000)
        rem=json.loads(await pg.evaluate("window.__rem")); ao=[x for x in rem if 3000<=x['id']<3200 and (x['id']-3000)%20==15]
        print('aod notes',len(ao)); print(ao[0]['title']); print(ao[0]['text'][:300]); assert len(ao)>=9 and '📖' in ao[0]['text']
        print('cache days', await pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('zad.v1')).aodM).length"))
        await pg.click('[data-aod=mn]'); await pg.wait_for_timeout(1200)
        t=await pg.inner_text('#sheet'); print('sheet:', t[:200].replace('\n',' ')); assert 'المعنى' in t
        await pg.screenshot(path='/home/claude/zad-work/shots/aod.png')
        await pg.click('[data-ad=nt]'); await pg.wait_for_timeout(300); assert await pg.locator('#ntT').count()==1
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#aod'); await pg.wait_for_timeout(2000)
        assert 'آية اليوم' in await pg.inner_text('#sheet')
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#notif'); await pg.wait_for_timeout(800)
        print('setting time input', await pg.locator('[data-drt=aod]').count())
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
