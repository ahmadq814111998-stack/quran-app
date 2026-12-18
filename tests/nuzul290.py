# v2.90: 🕊️ أسباب النزول — surah header chip, ayah-sheet tile (only where there is one), sheet grouped by ayat
import asyncio
from playwright.async_api import async_playwright
MOCK="window.ZadApp={setReminders:function(j){},askNotif:function(){}}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK)
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#s/5/55'); await pg.wait_for_timeout(1500)
        await pg.click('#mus .a[data-k="5:55"]'); await pg.wait_for_timeout(1500)
        n=await pg.locator('#sheet [data-as=nz]').count();print('tile',n);assert n==1
        await pg.click('#sheet [data-as=nz]'); await pg.wait_for_timeout(800)
        print('me group', await pg.locator('#nzMe .nzH').inner_text())
        await pg.locator('#nzMe [data-nzx]').first.click(); await pg.wait_for_timeout(200)
        await pg.screenshot(path='/home/claude/zad-work/shots/nz.png')
        await pg.click('#sheet .shx')
        await pg.click('#mus .a[data-k="5:56"]'); await pg.wait_for_timeout(800)
        print('tile on 5:56', await pg.locator('#sheet [data-as=nz]').count())
        await pg.click('#sheet .shx')
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#s/112/1'); await pg.wait_for_timeout(1500)
        await pg.click('[data-nzs="112"]'); await pg.wait_for_timeout(800)
        print('112:', (await pg.inner_text('#sheet'))[:150].replace('\n',' '))
        await pg.click('[data-nzgo]'); await pg.wait_for_timeout(500); print('hash', await pg.evaluate('location.hash'))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#s/103/1'); await pg.wait_for_timeout(1200)
        print('no chip for 103', await pg.locator('[data-nzs="103"]').count())
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
