# v2.38 🧠 مايك ترتيل: download sheet, settings, real getUserMedia + AudioWorklet + VAD (Chrome fake audio file) with a fake transcriber → تسميع
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_fake_speech
if not os.path.exists('/tmp/fake_speech.wav'): make_fake_speech.make()
from playwright.async_api import async_playwright
FAKE="""window.__texts=['بسم الله الرحمن الرحيم','الحمد لله رب العالمين','الرحمن الرحيم'];window.__segs=0;
window.__tqImport=function(){return Promise.resolve({env:{backends:{onnx:{wasm:{}}}},pipeline:function(){return Promise.resolve(function(a,o){__segs++;window.__lastLen=a.length;return new Promise(function(r){setTimeout(function(){r({text:__texts.shift()||''})},300)})})}})};"""
async def main():
    ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/fake_speech.wav','--autoplay-policy=no-user-gesture-required'])
        ctx=await b.new_context(viewport={'width':400,'height':860}); await ctx.grant_permissions(['microphone'])
        pg=await ctx.new_page()
        await pg.add_init_script(FAKE+"""window.__tqReady=false;window.__dl=0;window.__g=0;window.ZadApp={setReminders:function(){},recStop:function(){},recStop2:function(){},recStart:function(){window.__g++},recStart2:function(){window.__g++},recStart3:function(){window.__g++},
          tqReady:function(){return __tqReady},tqMic:function(){return true},tqDownload:function(){__dl++},tqCancel:function(){},tqDelete:function(){}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/1'); await pg.wait_for_timeout(1200)
        # settings: choosing Tarteel when not downloaded opens the sheet
        await pg.click('[data-qb=set]') if await pg.locator('[data-qb=set]').count() else None
        await pg.wait_for_timeout(300)
        if await pg.locator('#qsMode').count():
            await pg.select_option('#qsMode','9'); await pg.wait_for_timeout(200)
            ok(await pg.locator('[data-tq=dl]').count()==1,'download sheet opens'); ok(await pg.evaluate("zadTest.S.q.recMode")!=9,'mode not set before download')
            await pg.click('[data-tq=dl]'); ok(await pg.evaluate('__dl')==1,'tqDownload called')
            await pg.evaluate("onTq(50*1048576,255*1048576,'dl','x')"); t=await pg.inner_text('#tqProg'); ok('٥٠' in t and '٢٥٥' in t,'progress: '+t)
            await pg.evaluate("window.__tqReady=true;onTq(1,1,'ok','')"); ok(await pg.evaluate("zadTest.S.q.recMode")==9,'ok → mode 9')
            await pg.evaluate("document.querySelector('#sheet [data-sheet-close]')&&document.querySelector('#sheet [data-sheet-close]').click()")
        else:
            ok(False,'qsMode not found'); await pg.evaluate("window.__tqReady=true;zadTest.S.q.recMode=9")
        await pg.evaluate("location.hash='p/1'"); await pg.wait_for_timeout(600)
        await pg.evaluate("zadTest.S.q.strict=1")
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(9000)
        r=await pg.evaluate("[JSON.stringify(zadTest.RC.res),__segs,__g,window.__lastLen||0]")
        ok(r[1]>=2,'VAD produced segments: %d (last %d samples)'%(r[1],r[3]))
        ok('"1:1":[1,1,1,1]' in r[0],'segment text fed to تسميع: '+r[0][:120]); ok(r[2]==0,'Google recogniser not used')
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(300)
        ok(not errs,'no errors %s'%errs)
        await b.close()
asyncio.run(main())
