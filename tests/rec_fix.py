# v2.29: words said but not counted — partial-results union, any-alternative (عادي), tap red word, ✓ قلتها صح in summary
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("""window.__q=[
            ['الحمد لله رب العالمين الرحمن الرحيم','الحمد رب العالمين الرحمن الرحيم'],   // partial heard «لله», final dropped it
            ['مالك يوم الدين اياك نستعين واياك نستعين\\u0001مالك يوم الدين اياك نعبد واياك نستعين'],             // 2nd alternative right
            [null,'اهدنا الصراط المستقيم']];
          window.ZadApp={setReminders:function(){},askNotif:function(){},recStop:function(){},
          recStart:function(){var t=__q.shift();setTimeout(function(){onSpeechReady();if(!t)return;if(t.length>1){if(t[0])onSpeechPart(t[0]);onSpeech(t[1])}else onSpeech(t[0])},30)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/1'); await pg.wait_for_timeout(1200)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        await pg.evaluate("zadTest.S.q.strict=2")
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(1200)
        e1=await pg.evaluate("JSON.stringify(zadTest.RC.res)")
        ok('"1:2":[1,1,1,1]' in e1,'partial-heard word counted '+e1)
        ok('"1:5":[1,1,1,1]' in e1,'2nd alternative counted')
        # force a red word and tap it
        await pg.evaluate("zadTest.RC.res['1:7']=[2];document.querySelector('#mus [data-k=\"1:7\"] .w[data-i=\"0\"]').classList.add('er')")
        await pg.click('#mus [data-k="1:7"] .w[data-i="0"]'); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("zadTest.RC.res['1:7'][0]")==1,'tap red word → correct')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())

async def gap():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("""window.__q=['الحمد لله رب العالمين','الرحيم مالك يوم الدين','نعبد واياك نستعين'];
          window.ZadApp={setReminders:function(){},askNotif:function(){},recStop:function(){},
          recStart:function(){var t=__q.shift();setTimeout(function(){onSpeechReady();if(t)onSpeech(t)},30)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/1'); await pg.wait_for_timeout(1200)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        for lv,exp in [(2,1),(3,2)]:
            await pg.evaluate("zadTest.S.q.strict=%d;window.__q=['الحمد لله رب العالمين','الرحيم مالك يوم الدين','نعبد واياك نستعين']"%lv)
            await pg.evaluate("zadTest.RC.on=false"); await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(1200)
            r=await pg.evaluate("JSON.stringify(zadTest.RC.res)")
            ok(('"1:3":[%d,1]'%exp in r) and ('"1:5":[%d,1,1,1]'%exp in r),'level %d gap words → %d: %s'%(lv,exp,r))
            await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(300)
            if await pg.locator('#sheet [data-sheet-close].btn').count(): await pg.click('#sheet [data-sheet-close].btn')
        ok(await pg.evaluate("__zadSim('ﷲ','ٱللَّهِ')")==1,'ﷲ ligature')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(gap())
