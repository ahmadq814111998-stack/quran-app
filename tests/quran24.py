# v2.4: wajib sajda markers, surah virtue sheet, surahs of the day, ihda khatma
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("window.__sh=[];window.ZadApp={shareText:function(t){window.__sh.push(t)},setReminders:function(j){window.__rem=j},askNotif:function(){}}")
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#home'); await pg.wait_for_timeout(1500)
        print('home card:', (await pg.locator('#v-home .card:has-text("سور اليوم")').inner_text())[:120].replace('\n',' '))
        # sajda: As-Sajda 32:15 (page 416), Fussilat 41:37
        await pg.evaluate("location.hash='p/416'"); await pg.wait_for_timeout(1500)
        print('32 wajib marks', await pg.locator('#mus .sjm.w').count())
        await pg.click('#mus .sjm.w'); await pg.wait_for_timeout(200)
        print('sheet:', (await pg.inner_text('#sheet'))[:40].replace('\n',' '))
        await pg.click('#sheet .shx')
        await pg.evaluate("location.hash='s/41/37'"); await pg.wait_for_timeout(1200)
        w=await pg.evaluate("Array.from(document.querySelectorAll('#mus .sjm')).map(function(e){return e.previousElementSibling.previousElementSibling.dataset.k+(e.classList.contains('w')?'W':'m')})")
        print('41 marks', w)
        await pg.evaluate("location.hash='s/7/206'"); await pg.wait_for_timeout(1200)
        print('7:206 mustahab', await pg.locator('#mus .sjm:not(.w)').count())
        # fadl at surah head
        await pg.evaluate("location.hash='s/36/1'"); await pg.wait_for_timeout(1200)
        print('fadl:', (await pg.inner_text('#mus .fadl'))[:60])
        await pg.click('#mus .fadl'); await pg.wait_for_timeout(200)
        await pg.screenshot(path='/home/claude/zad-work/shots/fadl.png')
        print('fadl sheet:', (await pg.inner_text('#sheet'))[:80].replace('\n',' '))
        await pg.click('#sheet .shx')
        await pg.screenshot(path='/home/claude/zad-work/shots/yasin.png')
        # surahs of the day tab via deep link
        await pg.evaluate("location.hash='qt/day'"); await pg.wait_for_timeout(1200)
        print('day tab h2:', await pg.locator('#v-quran .card h2').all_inner_texts())
        await pg.screenshot(path='/home/claude/zad-work/shots/qday.png',full_page=True)
        await pg.click('#v-quran .li:has-text("الملك")'); await pg.wait_for_timeout(1000)
        print('opened', await pg.evaluate('location.hash'))
        # ihda khatma
        await pg.evaluate("location.hash='qt/ihda'"); await pg.wait_for_timeout(800)
        await pg.click('[data-ih=new]'); await pg.wait_for_timeout(200)
        await pg.click('[data-ihc="روح المرحوم "]'); await pg.type('#ihN','الحاج أحمد'); await pg.click('#ihGo'); await pg.wait_for_timeout(300)
        print('ih title', await pg.inner_text('#v-quran .card h2'))
        await pg.click('[data-ih=dist]'); await pg.wait_for_timeout(200)
        await pg.fill('#ihL','محمد، علي\nفاطمة'); await pg.click('#ihD'); await pg.wait_for_timeout(300)
        await pg.click('[data-ihj="0"]'); await pg.wait_for_timeout(200); await pg.click('#ihT'); await pg.wait_for_timeout(300)
        await pg.click('[data-ihj="1"]'); await pg.wait_for_timeout(200); await pg.fill('#ihP','أنا'); await pg.click('#ihS'); await pg.wait_for_timeout(300)
        print('tiles', (await pg.locator('.jzg button').all_inner_texts())[:4])
        await pg.screenshot(path='/home/claude/zad-work/shots/ihda.png',full_page=True)
        await pg.click('[data-ih=share]')
        sh=await pg.evaluate('window.__sh[0]'); print('share:', sh.split('\n')[:4])
        st=await pg.evaluate("JSON.parse(localStorage.getItem('zad.v1')).q.ih[0].j.slice(0,3)"); print('saved', st)
        await pg.click('[data-ih=back]'); await pg.wait_for_timeout(200)
        print('list', (await pg.inner_text('#v-quran [data-ih=o0]')).replace('\n',' '))
        # reminders list includes qjum
        await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(800)
        rem=await pg.evaluate("JSON.parse(window.__rem||'[]').filter(function(x){return x.go==='qt/day'}).length")
        print('qt/day reminders', rem, '| toggles', await pg.locator('[data-dr=qjum]').count(), await pg.locator('[data-dr=qsleep]').count())
        # duas by day: Thursday chip shows surahs
        await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(1500)
        for i in range(7):
            await pg.click(f'[data-dsel="{i}"]'); await pg.wait_for_timeout(120)
            hs=[h for h in await pg.locator('#v-duas h2').all_inner_texts() if 'سور' in h]
            if hs: print('day',i,await pg.inner_text('#v-duas .hero .hd'),hs)
        print('errors', errs); await b.close()
asyncio.run(main())
