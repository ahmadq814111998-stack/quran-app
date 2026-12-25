# v3.6: ✓ قرأتها + الشرح بالصوت (books, KBTOC headings, Quran), mocked Android voice and speech recogniser
import asyncio, json
from playwright.async_api import async_playwright
SH='/home/claude/zad-work/shots/'
MOCK="""window.__say=[];window.__pl=[];window.__ctl=[];window.__mute=0;window.__q=[];
window.ZadApp={setReminders:function(){},askNotif:function(){},recStop:function(){},
 openSet:function(x){if(x.indexOf('say:')===0){var o=JSON.parse(x.slice(4));__say.push(o);if(!__mute)setTimeout(function(){onSay(0,o.id)},20)}else __say.push(x)},
 qPlay:function(j){__pl.push(JSON.parse(j))},qCtl:function(c){__ctl.push(c)},qState:function(){return '{"on":false}'},
 recStart:function(){var t=__q.shift();setTimeout(function(){onSpeechReady();if(t===undefined){onSpeechErr(7);return}onSpeech(t)},40)}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':860},device_scale_factor=2)
        await pg.add_init_script(MOCK)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        E=pg.evaluate; W=pg.wait_for_timeout
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#bk/sj/19'); await W(1500)
        ok(await E("['sj','hq','nh','nk','nt'].map(function(k){return BK.sh[k].length}).join()")=='58,51,470,241,79','explanations count')
        await pg.click('#rdB'); await W(700)
        ok('✅' in await pg.inner_text('#rdB') and await E("!!zadTest.S.bk.rd['sj:19']"),'marked ✓ and saved')
        ok('مكارم الأخلاق' in await pg.inner_text('.rdT') and 'مكارم' in (await E("__say[__say.length-1].t.join(' ')")),'explanation shown + spoken')
        ok(await pg.locator('#sayBar').count()==1,'voice bar'); await pg.screenshot(path=SH+'r_sj.png')
        await pg.click('[data-sayc=tog]'); ok(await E("__say[__say.length-1]")=='sayx','pause'); await pg.click('[data-sayc=tog]'); await W(60)
        ok(await E("typeof __say[__say.length-1]")=='object','resume')
        await E("location.hash='bk/sj'"); await W(500)
        ok(await pg.locator('#sayBar').count()==0,'voice stops when leaving'); ok(await pg.locator('.rdOk').count()==1 and 'قرأت ١ من ٥٨' in await pg.inner_text('.rdP'),'list ✓ + progress')
        await pg.screenshot(path=SH+'r_list.png')
        await E("location.hash='bk/sj/19'"); await W(500); await pg.click('#rdB'); ok(not await E("!!zadTest.S.bk.rd['sj:19']"),'undo')
        await E("location.hash='bk/nh/80'"); await W(700); await pg.click('#rdSh'); await W(100); ok('قيمة كل إنسان' in await pg.inner_text('.rdT') and not await E("!!zadTest.S.bk.rd['nh:80']"),'hikma 81: explanation before marking'); await pg.click('#rdB'); await W(200)
        await E("location.hash='bk/nh'"); await W(700); ok(await pg.locator('.rdG').count()==1 and await pg.locator('.bkH').count()==470,'hikam list mark')
        await E("location.hash='bk/nk/2'"); await W(500); await pg.click('#rdB'); await W(100); ok('الشقشقية' in await pg.inner_text('.rdT') and 'الشقشقية' in (await E("__say[__say.length-1].t.join(' ')")),'khutba 3: explanation shown + spoken'); await pg.click('[data-rds=tx]'); await W(80); ok(await E("__say[__say.length-1].t.length")>5 and await E("Math.max.apply(0,__say[__say.length-1].t.map(function(x){return x.length}))")<=300,'text read in chunks')
        # kabair
        await E("location.hash='bk/kb/5'"); await W(900); await pg.click('#rdB'); await W(300)
        ok(await E("(function(){var x=zadTest.kbAll()[__pl[__pl.length-1].i];return x.i===5&&x.q.k==='e'})()"),'kabair: recorded explanation starts at فهّمني'); ok(await pg.locator('#sayBar').count()==0,'phone voice off'); await pg.screenshot(path=SH+'r_kb.png')
        await E("(function(){var A=zadTest.kbAll(),k=__pl[__pl.length-1].i;while(A[k].i===5)k++;onQItem(k)})()"); await W(100); ok(await E("__ctl[__ctl.length-1]")=='stop' and await E("location.hash")=='#bk/kb/5','stops at the end of the chapter')
        await E("location.hash='bk/kb'"); await W(600); ok(await pg.locator('.rdOk').count()==1,'kabair list ✓'); ok(await pg.locator('.kbTi').count()==674,'674 headings')
        await E("document.querySelector('.kbToc').open=true"); await pg.locator('.rdX').nth(3).click(); await W(100); ok(await pg.locator('.rdX.on').count()==1 and await E("location.hash")=='#bk/kb','heading ✓ without opening the link'); await pg.screenshot(path=SH+'r_toc.png')
        # Quran: mark + meaning
        await E("location.hash='p/2/2:3'"); await W(1500); await pg.locator('[data-k="2:3"] .w').first.click(); await W(400); await pg.screenshot(path=SH+'r_ayah.png')
        await pg.click('[data-as=rdm]'); await W(1800)
        t=await E("__say[__say.length-1].t.join(' ')"); print('   ',t[:90],'…',len(t)); ok('يؤمنون بالغيب' in t[:90] and len(t)>300,'2:3 meaning spoken'); ok(await pg.locator('.arm').count()==1,'mushaf ✓'); await pg.screenshot(path=SH+'r_taf.png')
        await pg.click('#sheet .shx'); await pg.click('[data-sayc=stop]')
        for k in ('s','z','mn'):
            L=[]
            for a in (8,9,10):
                await E("zadTest.tafsirSheet(2,%d,'%s')"%(a,k)); await W(900); L.append(await E("[zadTest.tafSayText(2,%d),document.querySelector('#tafT').textContent.length]"%a))
            print('   ',k,[(len(x[0]),x[1],x[0].strip()[:45]) for x in L]); ok(all(len(x[0])>40 for x in L),'spoken range '+k)
        await E("onSay(-1,1)"); await E("zadTest.tafsirSheet(2,3,'mn')"); await W(600); await pg.click('#tafSay'); await E("onSay(-1,1)"); ok(await pg.locator('#sayBar').count()==1,'stale callback ignored'); await pg.click('[data-sayc=stop]'); await pg.click('#sheet .shx')
        await E("zadTest.tafsirSheet(5,3,'z');document.querySelector('#sheet .shx').click()"); await W(1200); ok(await pg.locator('#sheet').count()==0,'closed while loading stays closed')
        # recite one ayah right, then wrong
        await E("__q=['ختم الله على قلوبهم وعلى سمعهم وعلى ابصارهم غشاوة ولهم عذاب عظيم'];location.hash='p/3/2:7'"); await W(1300); await E("zadTest.startUnd(2,7)"); await W(2200)
        ok('قراءتك صح' in await pg.inner_text('#sheet') and await E("!!zadTest.S.q.ar['2:7']") and not await E("zadTest.RC.on"),'recited right → ✓ + meaning'); ok(await pg.locator('#undNx').count()==1 and await pg.locator('#sayBar').count()==1,'next ayah button + voice')
        await E("__q=['ومن الناس من يقول امنا بالله وباليوم الاول وما هم بمؤمنين']"); await pg.click('#undNx'); await W(1200)
        s=await pg.inner_text('#sheet'); ok('راجع' in s and 'الاول' in s and not await E("!!zadTest.S.q.ar['2:8']"),'wrong word shown, no ✓'); await pg.screenshot(path=SH+'r_wrong.png')
        await pg.click('[data-und=ok]'); await W(900); ok(await E("!!zadTest.S.q.ar['2:8']"),'«قلتها صح» accepted')
        # no Arabic voice
        await E("onSay(-3)"); ok('نزّل' in await pg.inner_text('#ttsGo'),'install voice sheet'); await pg.click('#ttsGo'); ok(await E("__say[__say.length-1]")=='ttsdata','installer')
        # normal تسميع still goes past one ayah
        await E("__q=['الحمد لله رب العالمين الرحمن الرحيم'];location.hash='p/1'"); await W(900); await pg.click('[data-qb=rec]'); await W(500); ok(await E("zadTest.RC.a")>=4,'normal recitation unaffected (ayah %s)'%await E("zadTest.RC.a"))
        ok(not errs,'no JS errors '+str(errs)); await b.close()
asyncio.run(main())
