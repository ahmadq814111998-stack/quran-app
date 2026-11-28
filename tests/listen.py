import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("window.__u=[];window.HOpen=function(u){__u.push(decodeURIComponent(u))}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#duas'); await pg.wait_for_timeout(1500)
        for name in ['دعاء كميل','زيارة عاشوراء','حديث الكساء']:
            await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(300); await pg.click('[data-dt=fav]'); await pg.wait_for_timeout(200)
            await pg.click(f'#v-duas .li:has-text("{name}")'); await pg.wait_for_timeout(600)
            await pg.click('#lsnB'); await pg.wait_for_timeout(150); await pg.click('[data-drec="0"]'); await pg.wait_for_timeout(100)
        print(await pg.evaluate('__u')); print(errs); await b.close()
asyncio.run(main())
