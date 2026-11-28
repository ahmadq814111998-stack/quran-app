import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("""window.__d=[];window.ZadApp={setReminders:function(){},askNotif:function(){},adhanInfo:function(){return '{"n":"","f":""}'},
          adhanDownload:function(u,n,k){__d.push([u,n,k]);setTimeout(function(){onAdhanDl(40)},20);setTimeout(function(){onAdhanPicked(k,n)},60)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#notif'); await pg.wait_for_timeout(800)
        print('items', await pg.locator('[data-adl]').count())
        await pg.click('[data-adl="0"]'); await pg.click('[data-adk="b"]'); await pg.wait_for_timeout(200)
        print(await pg.evaluate('__d'))
        await pg.click('[data-adl="5"]'); await pg.click('[data-adk="n"]'); await pg.wait_for_timeout(200)
        print(await pg.evaluate('__d[1]'))
        print(errs); await b.close()
asyncio.run(main())
