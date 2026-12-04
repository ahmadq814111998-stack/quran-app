# v2.36: تسميع uses Rec modes — default «سكوت أطول» (recStart2(2)); «جلسة متواصلة» processes segments without restarting the mic
import asyncio
from playwright.async_api import async_playwright
async def run(mode,script):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("window.__m=[];window.__old=0;"+script)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/1'); await pg.wait_for_timeout(1200)
        if mode is not None: await pg.evaluate("zadTest.S.q.recMode=%d"%mode)
        await pg.evaluate("zadTest.S.q.strict=2")
        await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(1500)
        r=await pg.evaluate("[JSON.stringify(zadTest.RC.res),__m,__old,zadTest.RC.on]")
        return r,errs,pg,b
async def main():
    ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
    base="""window.ZadApp={setReminders:function(){},recStop:function(){},recStop2:function(){},recStart:function(){__old++},"""
    r,errs,pg,b=await run(None,base+"""recStart2:function(m){__m.push(m);if(__m.length>1)return;setTimeout(function(){onSpeechReady();onSpeech('بسم الله الرحمن الرحيم الحمد لله رب العالمين')},50)}}""")
    ok(r[1][:2]==[2,2] and r[2]==0,'default mode 2 via recStart2, restarted after final: %s old=%s'%(r[1],r[2]))
    ok('"1:2":[1,1,1,1]' in r[0],'words counted '+r[0]); ok(not errs,'no errors %s'%errs); await b.close()
    r,errs,pg,b=await run(3,base+"""recStart2:function(m){__m.push(m);if(__m.length>1)return;setTimeout(function(){onSpeechReady();onSpeechSeg('بسم الله الرحمن الرحيم');setTimeout(function(){onSpeechSeg('الحمد لله رب العالمين')},100);setTimeout(function(){onSpeechSegEnd()},300)},50)}}""")
    ok('"1:1":[1,1,1,1]' in r[0] and '"1:2":[1,1,1,1]' in r[0],'segments counted '+r[0])
    ok(r[1]==[3,3],'no restart per segment, restart only at session end: %s'%r[1]); ok(not errs,'no errors %s'%errs); await b.close()
    r,errs,pg,b=await run(3,base+"""recStart2:function(m){__m.push(m);setTimeout(function(){if(m===3)onSpeechErr(-3);else{onSpeechReady()}},50)}}""")
    ok(r[1][:2]==[3,2],'unsupported mode falls back to 2: %s'%r[1]); ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())
