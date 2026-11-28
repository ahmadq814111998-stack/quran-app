import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(timezone_id='Asia/Kuwait')
        await pg.add_init_script("window.__r=[];window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},loc:function(){return '32.6160,44.0322'},askLoc:function(){}}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(500)
        r=await pg.evaluate("__r[__r.length-1]")
        print(len(r), r[0], r[-1]['title'])
        await pg.evaluate("location.hash='set'"); await pg.wait_for_timeout(300)
        await pg.click('#gpsB'); await pg.wait_for_timeout(300)
        print(await pg.evaluate("JSON.stringify(zadTest.S.city)"), errs)
        await b.close()
asyncio.run(main())
