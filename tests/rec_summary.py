# v2.9: stop تسميع → marks cleared + summary of mistakes (+ saved log in Hifz tab)
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2)
        await pg.add_init_script("""window.__n=0;window.__q=['الحمد لله رب العالمين الرحمن الرحيم','مالك يونس الدين اياك نعبد'];
          window.ZadApp={setReminders:function(){},askNotif:function(){},recStop:function(){},
          recStart:function(){__n++;var t=__q.shift();setTimeout(function(){onSpeechReady();if(t===undefined){return}onSpeech(t)},30)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/1'); await pg.wait_for_timeout(1200)
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(1000)
        print('during: ok',await pg.locator('#mus .w.ok').count(),'err',await pg.locator('#mus .w.er').count())
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(400)
        print('after stop: ok',await pg.locator('#mus .w.ok').count(),'err',await pg.locator('#mus .w.er').count())
        print('summary:', (await pg.inner_text('#sheet')).replace('\n',' | '))
        await pg.screenshot(path='/home/claude/zad-work/shots/recsum.png')
        await pg.click('#sheet [data-sheet-close].btn')
        await pg.evaluate("location.hash='qt/hifz'"); await pg.wait_for_timeout(800)
        print('log card:', (await pg.inner_text('#v-quran .card:has-text("أخطائي")')).replace('\n',' | '))
        await pg.click('[data-rlog="0"]'); await pg.wait_for_timeout(200)
        print('log sheet has error:', 'يَوْمِ' in await pg.inner_text('#sheet'))
        print('errors', errs); await b.close()
asyncio.run(main())
