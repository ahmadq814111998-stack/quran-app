# v2.59 📚 كتب الأئمة: Nahj al-Balagha, al-Sahifa al-Sajjadiyya, Risalat al-Huquq
import asyncio
from playwright.async_api import async_playwright
SH='/home/claude/zad-work/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':860})
        await pg.add_init_script("window.ZadApp={setReminders:function(){},shareText:function(t){window.__sh=t}}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#more'); await pg.wait_for_timeout(500)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        E=pg.evaluate
        await pg.click('[data-href="lib"]'); await pg.wait_for_timeout(300); ok(await E("location.hash")=='#lib','route')
        await pg.screenshot(path=SH+'lib_home.png',full_page=True)
        # contents
        for bid,n in [('nk',241),('nt',79),('sj',58),('hq',51)]:
            await E("location.hash='bk/%s'"%bid); await pg.wait_for_timeout(1200)
            c=await pg.locator('#v-bk .li').count(); ok(c==n,'%s contents %d/%d'%(bid,c,n))
            if bid=='sj': await pg.screenshot(path=SH+'lib_sj.png')
        ok(await pg.locator('.bkSec').count()>=5,'huquq sections')
        # read + next/prev + mark + share
        await E("location.hash='bk/sj/0'"); await pg.wait_for_timeout(500)
        ok(await E("normAr=window.zadNorm||null,(function(){var t=document.querySelector('#v-bk').textContent.replace(/[\u064B-\u0652\u0670]/g,'');return t.indexOf('الحمد لله الاول')>=0||t.indexOf('الحمد لله الأول')>=0})()"),'sahifa dua 1 text')
        await pg.screenshot(path=SH+'lib_read.png')
        await pg.click('#bkMark'); ok(await E("zadTest.S.bk.marks.length")==1,'bookmark')
        await pg.click('#bkShare'); ok('الصحيفة السجادية' in await E("window.__sh||''"),'share')
        await pg.click('[data-href="bk/sj/1"]'); await pg.wait_for_timeout(400); ok(await E("location.hash")=='#bk/sj/1','next')
        await E("location.hash='bk/nk/2'"); await pg.wait_for_timeout(400); ok(await E("document.querySelector('#v-bk').textContent.replace(/[\u064B-\u0652\u0670]/g,'').indexOf('تقمصها')>=0"),'shaqshaqiyya sermon 3')
        await E("location.hash='bk/hq/5'"); await pg.wait_for_timeout(400); ok('حَقّ بَصَرِكَ' in await pg.inner_text('#v-bk') or 'بصرك' in await pg.inner_text('#v-bk'),'huquq right of sight')
        # hikam list + search + random
        await E("location.hash='bk/nh'"); await pg.wait_for_timeout(600); ok(await pg.locator('.bkH').count()==470,'470 hikam')
        await pg.fill('#bkHq','قيمة كل امرئ'); await pg.wait_for_timeout(600); n=await pg.locator('#bkHl .bkH').count(); ok(1<=n<=3,'hikam search %d'%n)
        await pg.click('#bkRand'); ok(await pg.locator('#bkRandOut .bkH').count()==1,'random hikma')
        # global search + highlight
        await E("location.hash='lib'"); await pg.wait_for_timeout(300)
        await pg.fill('#bkQ','مكارم الأخلاق'); await pg.wait_for_timeout(1500)
        res=await pg.locator('#bkRes .li').count(); ok(res>0,'search results %d'%res)
        await pg.screenshot(path=SH+'lib_search.png',full_page=True)
        await pg.click('#bkRes .li >> nth=0'); await pg.wait_for_timeout(700); ok(await pg.locator('.bkP.hl').count()>0,'highlight in reader')
        await E("location.hash='lib'"); await pg.wait_for_timeout(300); ok('كمّل القراءة' in await pg.inner_text('#v-lib'),'continue reading'); ok('محفوظاتي' in await pg.inner_text('#v-lib'),'bookmarks listed')
        await pg.click('[data-bkdel="0"]'); await pg.wait_for_timeout(200); ok(await E("zadTest.S.bk.marks.length")==0 and await E("location.hash")=='#lib','delete bookmark stays')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())
