import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        async def h(route): await route.fulfill(status=200,headers={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'},body=json.dumps({'versionCode':3,'versionName':'1.2','apk':'https://example.com/Zad.apk','notes':'تحسينات'}))
        await pg.route('**/version.json*',h)
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(3500)
        print('banner:', await pg.is_visible('#updBanner'), await pg.inner_text('#updBanner'))
        await pg.screenshot(path='/home/claude/zad-work/shots/upd.png')
        await pg.evaluate("location.hash='more'"); await pg.wait_for_timeout(300)
        print('card:', (await pg.inner_text('#updCard')).replace('\n',' | '))
        print(errs); await b.close()
asyncio.run(main())
