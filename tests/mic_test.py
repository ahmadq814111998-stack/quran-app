# v2.34 🎙️ اختبار المايك: live transcript, restart timing, errors, share; restores تسميع handlers
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':820})
        await pg.add_init_script("""window.__q=[['بسم الله','بسم الله الرحمن الرحيم\\u0001بسم الله الرحمن الرحيمي'],['','E7'],['الحمد','الحمد لله رب العالمين']];window.__sh='';
          window.ZadApp={setReminders:function(){},recStop:function(){},shareText:function(t){__sh=t},
          recStart:function(){var t=__q.shift();setTimeout(function(){onSpeechReady();if(!t)return;setTimeout(function(){if(t[0])onSpeechPart(t[0]);if(t[1]==='E7')onSpeechErr(7);else onSpeech(t[1])},100)},300)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#more'); await pg.wait_for_timeout(500)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        await pg.click('[data-href="mic"]'); await pg.wait_for_timeout(300)
        await pg.click('#mtGo'); await pg.wait_for_timeout(2500)
        t=await pg.inner_text('#mtLog')
        ok('✓ بسم الله الرحمن الرحيم' in t,'final shown'); ok('احتمال ٢' in t or 'احتمال 2' in t,'alternative shown')
        ok('ما فهم الكلام' in t,'error 7 shown, keeps listening'); ok('✓ الحمد لله رب العالمين' in t,'continued after error')
        ok('رجع يشتغل بعد' in t,'restart gap measured')
        await pg.click('#mtStop'); await pg.wait_for_timeout(200)
        await pg.click('#mtShare'); sh=await pg.evaluate('__sh'); ok('اختبار المايك' in sh and 'الحمد لله' in sh,'share text')
        ok(await pg.evaluate("window.onSpeech.toString().indexOf('RC.busy')>=0"),'تسميع handlers restored')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())
