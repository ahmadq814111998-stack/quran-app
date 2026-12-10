import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#duas'); await pg.wait_for_timeout(2000)
        await pg.screenshot(path='/home/claude/zad-work/shots/day0.png',full_page=True)
        for i in range(7):
            await pg.click(f'[data-dsel="{i}"]'); await pg.wait_for_timeout(150)
            hs=await pg.locator('#v-duas h2').all_inner_texts()
            print(i, (await pg.inner_text('#v-duas .hero .hd')), '|', ' / '.join(h.split(' (')[0] for h in hs), '|', await pg.locator('#v-duas .li').count())
        for i in range(7):  # the chips start from today → find the day whose list has Kumayl (Thursday night)
            await pg.click(f'[data-dsel="{i}"]'); await pg.wait_for_timeout(150)
            if await pg.locator('#v-duas .li:has-text("دعاء كميل")').count(): break
        await pg.screenshot(path='/home/claude/zad-work/shots/day5.png',full_page=True)
        await pg.click('#v-duas .li:has-text("دعاء كميل")'); await pg.wait_for_timeout(800)
        print('opened', await pg.inner_text('#v-text .ttl'))
        await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(500)
        await pg.click('[data-dt=all]'); await pg.wait_for_timeout(500)
        print('cats', (await pg.locator('#dal summary').all_inner_texts()))
        await pg.fill('#daf','زيارة'); await pg.wait_for_timeout(300)
        print('filtered', await pg.locator('#dal .li').count())
        print(errs); await b.close()
asyncio.run(main())
