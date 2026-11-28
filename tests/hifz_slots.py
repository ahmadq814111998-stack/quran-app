# v2.8: class plan split by prayer times (Kuwait); class tomorrow and in 3 days
import asyncio
from playwright.async_api import async_playwright
async def run(pg,days):
    await pg.evaluate("localStorage.removeItem('zad.v1')"); await pg.reload(); await pg.wait_for_timeout(1200)
    await pg.evaluate("location.hash='qt/hifz'"); await pg.wait_for_timeout(1200)
    await pg.click('[data-hpa=new]'); await pg.wait_for_timeout(200)
    await pg.select_option('#hpNs','3'); await pg.select_option('#hpRs','3')
    for i,v in (('#hpN1','٨١'),('#hpN2','٨٥'),('#hpR1','١'),('#hpR2','٨٠')): await pg.fill(i,v)
    await pg.click(f'[data-hpd="{days}"]'); await pg.click('#hpGo'); await pg.wait_for_timeout(500)
    print(f'--- class in {days} day(s)')
    print((await pg.inner_text('#v-quran .card:has-text("خطة الحصة")')).replace('🎧 استمع وردد\n','').replace('🎧 استمع\n','').replace('📖 اقرأ\n','').replace('📖 سمّع مخفي\n','').replace('خلصت\n','')[:900])
    await pg.click('#v-quran details summary'); await pg.wait_for_timeout(100)
    print('ALL:', (await pg.inner_text('#v-quran details')).replace('\n',' | '))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("window.ZadApp={setReminders:function(j){window.__rem=j},askNotif:function(){}}")
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#home'); await pg.wait_for_timeout(1000)
        await run(pg,1)
        await pg.screenshot(path='/home/claude/zad-work/shots/hslots.png',full_page=True)
        await run(pg,3)
        rem=await pg.evaluate("JSON.parse(window.__rem||'[]').filter(function(x){return x.go==='qt/hifz'}).map(function(x){return new Date(x.t).toLocaleString('en-GB',{timeZone:'Asia/Kuwait'})+' '+x.title})"); print('reminders', rem)
        print('errors', errs); await b.close()
asyncio.run(main())
