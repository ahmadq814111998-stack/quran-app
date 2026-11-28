import asyncio
from playwright.async_api import async_playwright
SH='/home/claude/zad-work/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2)
        await pg.add_init_script("""window.__n=0;window.__q=['الحمد لله رب العالمين الرحمن الرحيم','مالك يوم الدين اياك نعبد وياك نستعين'];
          window.ZadApp={setReminders:function(){},askNotif:function(){},recStop:function(){window.__stopped=1},
          recStart:function(){__n++;var t=__q.shift();setTimeout(function(){onSpeechReady();if(t===undefined){onSpeechErr(7);return}
             onSpeechPart(t.split(' ').slice(0,2).join(' '));setTimeout(function(){onSpeech(t)},60)},30)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/1'); await pg.wait_for_timeout(1200)
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(1200)
        print('starts',await pg.evaluate('__n'),'ok',await pg.locator('#mus .w.ok').count(),'err',await pg.locator('#mus .w.er').count(),'RC',await pg.evaluate("JSON.stringify([zadTest.RC.on,zadTest.RC.s,zadTest.RC.a,zadTest.RC.quiet])"))
        await pg.screenshot(path=SH+'q2_rec.png')
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(200)
        print('stopped', await pg.evaluate("zadTest.RC.on"), await pg.evaluate("window.__stopped"))
        print('summary sheet', await pg.locator('#sheet:has-text("نتيجة التسميع")').count()); await pg.click('#sheet .shx')
        # settings sheet open/close
        await pg.click('[data-qb=set]'); await pg.wait_for_timeout(200)
        await pg.click('#sheet .shx'); await pg.wait_for_timeout(200)
        print('sheet closed X:', await pg.locator('#sheet').count()==0)
        await pg.click('[data-qb=set]'); await pg.click('#sheet button.btn[data-sheet-close]'); await pg.wait_for_timeout(100)
        print('sheet closed تم:', await pg.locator('#sheet').count()==0)
        await pg.click('[data-qb=set]'); await pg.click('#qsKh'); await pg.click('#qsKh'); await pg.wait_for_timeout(200)
        print('khatma reset & closed:', await pg.locator('#sheet').count()==0, await pg.evaluate("zadTest.S.q.kh.p===''"))
        await pg.click('[data-qb=set]'); await pg.click('.shbg',position={'x':10,'y':10}); await pg.wait_for_timeout(100)
        print('bg close:', await pg.locator('#sheet').count()==0)
        await pg.click('#pgJump'); await pg.fill('#pjIn','٥٠'); await pg.click('#pjGo'); await pg.wait_for_timeout(400)
        print('jump', await pg.evaluate('location.hash'))
        print('ERR',errs); await b.close()
asyncio.run(main())
