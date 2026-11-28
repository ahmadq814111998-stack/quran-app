# v2.7: class plan — new 3:81-85, review 3:1-80, class in 7 days
import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("window.ZadApp={setReminders:function(j){window.__rem=j},askNotif:function(){}}")
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#qt/hifz'); await pg.wait_for_timeout(1500)
        await pg.click('[data-hpa=new]'); await pg.wait_for_timeout(200)
        await pg.select_option('#hpNs','3'); await pg.select_option('#hpRs','3')
        for i,v in (('#hpN1','٨١'),('#hpN2','٨٥'),('#hpR1','١'),('#hpR2','٨٠')): await pg.fill(i,v)
        await pg.click('[data-hpd="7"]'); await pg.click('#hpGo'); await pg.wait_for_timeout(500)
        print((await pg.inner_text('#v-quran .card:has-text("خطة الحصة")'))[:600])
        await pg.click('#v-quran details summary'); await pg.wait_for_timeout(200)
        print('ALL:', (await pg.inner_text('#v-quran details')).replace('\n',' | '))
        await pg.screenshot(path='/home/claude/zad-work/shots/hplan.png',full_page=True)
        await pg.click('[data-hpa="done:0_0"]'); await pg.wait_for_timeout(300)
        print('done', await pg.evaluate("JSON.stringify(JSON.parse(localStorage.getItem('zad.v1')).q.hp.done)"))
        rem=await pg.evaluate("JSON.parse(window.__rem||'[]').filter(function(x){return x.go==='qt/hifz'}).length"); print('reminders', rem)
        await pg.click('[data-hpa=tips]'); await pg.wait_for_timeout(200); print('tips ok', 'استمع' in await pg.inner_text('#sheet')); await pg.click('#sheet .shx')
        await pg.click('[data-hpa="play:0_0"]'); await pg.wait_for_timeout(1500)
        print('hash', await pg.evaluate('location.hash'))
        await pg.evaluate("location.hash='qt/list'"); await pg.wait_for_timeout(800)
        print('compact', (await pg.inner_text('#v-quran .card[data-qt=hifz]')).replace('\n',' '))
        print('errors', errs); await b.close()
asyncio.run(main())
