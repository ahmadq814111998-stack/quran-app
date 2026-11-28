import asyncio
from playwright.async_api import async_playwright
SH='/home/claude/zad-work/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2)
        await pg.add_init_script("""window.__said=[];window.__q=[
          'الحمد لله رب العالمين الرحمن الرحيم مالك يوم الدين',
          ];
          window.ZadApp={setReminders:function(){},askNotif:function(){},loc:function(){return ''},askLoc:function(){},
          listen:function(p){__said.push(p);var t=__q.shift();setTimeout(function(){onSpeech(t===undefined?null:t+'\\u0001'+'كلام ثاني')},50)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(500)
        await pg.evaluate("location.hash='quran'"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=SH+'q_home.png')
        await pg.evaluate("location.hash='p/1'"); await pg.wait_for_timeout(600)
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(1500)
        print('prompts', await pg.evaluate("__said"))
        print('ok words', await pg.locator('#mus .w.ok').count(), 'err', await pg.locator('#mus .w.er').count(), await pg.inner_text('#mus .w.er') if await pg.locator('#mus .w.er').count() else '')
        await pg.screenshot(path=SH+'q_fatiha.png')
        # page 2/3, swipe & hide mode
        await pg.evaluate("location.hash='p/2'"); await pg.wait_for_timeout(500)
        await pg.click('[data-qb=hide]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=SH+'q_hide.png')
        await pg.click('[data-qb=hide]'); await pg.click('#mus .a[data-k="2:3"]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=SH+'q_sheet.png')
        await pg.click('.shbg',position={'x':10,'y':10})
        print('juz label', await pg.inner_text('.mhead'))
        await pg.evaluate("location.hash='s/36/1'"); await pg.wait_for_timeout(600)
        print('redirect', await pg.evaluate("location.hash"))
        await pg.evaluate("location.hash='home'"); await pg.wait_for_timeout(300)
        print('bar hidden', await pg.evaluate("getComputedStyle(document.querySelector('#qbar')).display"))
        print('ERR', errs); await b.close()
asyncio.run(main())
