# Rak'a/sajda counter (turba) — v2.25
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(timezone_id='Asia/Kuwait',viewport={'width':390,'height':800},has_touch=True)
        await pg.add_init_script("window.__rk=[];window.ZadApp={setReminders:function(){},rakah:function(o){__rk.push(o)}}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(400)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        await pg.evaluate("location.hash='rak'"); await pg.wait_for_timeout(300)
        ok(await pg.locator('[data-rkp].on').count()==1,'default prayer chip selected')
        await pg.click('[data-rkp="m"]'); await pg.click('#rkGo'); await pg.wait_for_timeout(200)
        info=lambda: pg.inner_text('#rkInfo')
        ok('١' in await info() and '٣' in await info(),'starts rak 1 of 3: '+(await info()).replace('\n',' '))
        ok(await pg.evaluate("__rk[__rk.length-1]")==True,'native rakah(true)')
        bx=await pg.locator('#rkT').bounding_box(); x,y=bx['x']+bx['width']/2,bx['y']+bx['height']/2
        async def sajda(wait=1600):
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.wait_for_timeout(100); await pg.mouse.up(); await pg.wait_for_timeout(wait)
        await sajda(200); await sajda(1600)  # second within 1.5s -> ignored
        s=await pg.evaluate("zadTest.S.rak.run.s"); ok(s==1,'debounce: s=%d'%s)
        await pg.evaluate("onProx(1)"); await pg.wait_for_timeout(100)
        await sajda(100)  # touch while prox near -> same sajda
        await pg.evaluate("onProx(0)"); await pg.wait_for_timeout(1700)
        s=await pg.evaluate("zadTest.S.rak.run.s"); ok(s==2,'prox counts, touch during prox no double: s=%d'%s)
        ok('الثانية' in await pg.inner_text('#rkHint'),'hint: '+await pg.inner_text('#rkHint'))
        for i in range(4): await sajda()
        ok('✓' in await info(),'done after 6 sajdas'); ok('تقبّل' in await pg.inner_text('#rkHint'),'done hint')
        await sajda(); s=await pg.evaluate("zadTest.S.rak.run.s"); ok(s==6,'ignored after done')
        await pg.click('[data-rk="-"]'); s=await pg.evaluate("zadTest.S.rak.run.s"); ok(s==5,'minus')
        await pg.reload(); await pg.wait_for_timeout(400)
        ok(await pg.evaluate("zadTest.S.rak.run.s")==5,'survives reload')
        await pg.click('[data-rk="0"]'); ok(await pg.evaluate("zadTest.S.rak.run.s")==0,'reset')
        await pg.evaluate("location.hash='home'"); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("__rk[__rk.length-1]")==False,'native rakah(false) on leave')
        await pg.evaluate("location.hash='rak'"); await pg.wait_for_timeout(200)
        await pg.click('[data-rk="end"]'); ok(await pg.evaluate("zadTest.S.rak.run")==None,'end clears run')
        await pg.evaluate("zadTest.S.rak.run={n:4,s:3,t0:1,ta:Date.now()-50*60000};location.hash='home';location.hash='rak'"); await pg.wait_for_timeout(300)
        ok(await pg.locator('#rkGo').count()==1,'stale run expired')
        ok(not errs,'no errors %s'%errs)
        await b.close()
asyncio.run(main())

async def taps():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':800},has_touch=True)
        await pg.add_init_script("window.__o=[];window.ZadApp={setReminders:function(){},openSet:function(x){__o.push(x)},rakah:function(o){__o.push('rak'+o)}}")
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#rak'); await pg.wait_for_timeout(400)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        await pg.click('#rkSun'); await pg.click('[data-rkp="x"]'); ok(await pg.is_checked('#rkSun'),'3.9 sun-only tick kept'); await pg.click('#rkGo')
        o=await pg.evaluate('__o'); ok('rakl:2' in o and o.index('rakl:2')<o.index('raktrue'),'3.9 light mode sent before sensors start: %s'%o[-2:])
        bx=await pg.locator('#rkT').bounding_box(); x,y=bx['x']+bx['width']/2,bx['y']+bx['height']/2
        await pg.evaluate("onProx(1)"); await pg.wait_for_timeout(50)   # sensor stuck near (dark room)
        for i in range(4):
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.wait_for_timeout(80); await pg.mouse.up(); await pg.wait_for_timeout(1600)
        s=await pg.evaluate("zadTest.S.rak.run.s"); ok(s==4,'taps count even when sensor stuck near: s=%d'%s)
        for i in range(3):
            await pg.mouse.down(); await pg.wait_for_timeout(60); await pg.mouse.up(); await pg.wait_for_timeout(800)
        s=await pg.evaluate("zadTest.S.rak.run.s"); ok(s==7,'taps 0.9 s apart count: s=%d'%s)
        await pg.evaluate("onRakDbg('P 0.0 ✋ | L 3.2/40')"); vis=await pg.locator('#rkDbg').is_visible(); ok(not vis,'3.2 sensor readout hidden by default')
        await pg.click('#rkProx'); await pg.wait_for_timeout(100)
        t=await pg.locator('#rkDbg').inner_text(); ok('L 3.2/40' in t,'3.2 tap indicator shows sensor readout: '+t)
        s=await pg.evaluate("zadTest.S.rak.run.s"); ok(s==7,'3.2 tapping indicator does not count: s=%d'%s)
        await b.close()
asyncio.run(taps())

async def calib():  # 4.0: «عاير» + lock after each rak'a
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':800}); await pg.clock.install()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("window.__o=[];window.__cal='100,20,60;300,299,300';window.ZadApp={setReminders:function(){},openSet:function(x){__o.push(x);if(x==='rakcal:0')setTimeout(function(){onRakCal(__cal)},10)},rakah:function(o){__o.push('rak'+o)}}")
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#rak'); await pg.clock.run_for(500)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        await pg.screenshot(path='/tmp/rk1.png',full_page=True)
        await pg.click('#rkCal'); await pg.clock.run_for(1000); await pg.screenshot(path='/tmp/rk2.png')
        await pg.clock.run_for(34000)
        o=await pg.evaluate("__o.filter(x=>/^rak/.test(x))"); ok([x for x in o if 'cal' in x]==['rakcal:1','rakcal:3','rakcal:2','rakcal:0'],'calibration steps %s'%o)
        ok(await pg.evaluate("zadTest.S.rak.cal.t")==[0.346,0],'threshold per sensor, unusable = 0')
        ok(await pg.locator('#rkCalX').count()==1,'shows calibrated'); await pg.click('[data-rkp="d"]'); await pg.evaluate('__o=[]'); await pg.click('#rkGo'); await pg.clock.run_for(100)
        o=await pg.evaluate('__o'); ok('rakc:0.346,0' in o and o.index('rakc:0.346,0')<o.index('raktrue')<o.index('rakk:6000'),'calibration + start lock sent %s'%o)
        await pg.evaluate("__o=[];onProx(1,'l')"); ok('rakk:10000' not in await pg.evaluate('__o'),'no lock after 1st sajda')
        await pg.evaluate("onProx(0,'l')"); await pg.clock.run_for(3000); await pg.evaluate("onProx(1,'l')"); ok('rakk:10000' in await pg.evaluate('__o'),'lock after 2nd sajda')
        await pg.click('[data-rk="end"]'); await pg.evaluate("__cal='100,55,60'"); await pg.evaluate("zadTest.S.rak.cal=null"); await pg.click('#rkCal'); await pg.clock.run_for(35000)
        ok(not await pg.evaluate("zadTest.S.rak.cal"),'indistinguishable light → not saved')
        await pg.click('#rkCal'); await pg.clock.run_for(2000); await pg.click('[data-rkcx]'); await pg.clock.run_for(100); ok(await pg.locator('#rkGo').count()==1,'cancel returns to setup')
        await pg.clock.run_for(40000); ok(await pg.locator('#rkGo').count()==1 and not errs,'no late callbacks %s'%errs)
        await b.close()
asyncio.run(calib())

async def dark():  # 4.1: dark room, screen as the lamp
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':800}); await pg.clock.install()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("window.__o=[];window.__cal='g:1,41,5;0,-1,-1';window.ZadApp={setReminders:function(){},openSet:function(x){__o.push(x);if(x==='rakcal:0')setTimeout(function(){onRakCal(__cal)},10)},rakah:function(o){__o.push('rak'+o)}}")
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#rak'); await pg.clock.run_for(500)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        G="document.querySelector('#v-rak').classList.contains('glow')"
        await pg.click('#rkCal'); await pg.clock.run_for(2000); await pg.evaluate('onRakGlow(1)'); ok(await pg.evaluate(G),'glow during calibration')
        await pg.clock.run_for(33000)
        ok(await pg.evaluate("zadTest.S.rak.calg")==[12.6,0] and not await pg.evaluate("zadTest.S.rak.cal"),'dark calibration saved apart: %s'%await pg.evaluate("zadTest.S.rak.calg"))
        ok(not await pg.evaluate(G),'glow off after calibration'); await pg.screenshot(path='/tmp/dk0.png',full_page=True)
        await pg.evaluate('__o=[]'); await pg.click('#rkGo'); await pg.clock.run_for(100); o=await pg.evaluate('__o')
        ok('rakcg:12.6,0' in o and o.index('rakg:1')<o.index('raktrue'),'glow settings sent first %s'%o)
        await pg.evaluate('onRakGlow(1)'); await pg.clock.run_for(100); await pg.evaluate("onProx(1,'l')"); await pg.clock.run_for(200)
        ok(await pg.evaluate("zadTest.S.rak.run.s")==1,'counts in glow'); await pg.screenshot(path='/tmp/dk1.png')
        ok(await pg.evaluate("getComputedStyle(document.querySelector('.rkRun')).backgroundColor")=='rgb(255, 255, 255)','page is white')
        await pg.click('[data-rk="end"]'); ok(not await pg.evaluate(G),'glow off at end'); await pg.evaluate('onRakGlow(1)'); ok(not await pg.evaluate(G),'late glow ignored')
        await pg.click('#rkGlow'); await pg.evaluate('__o=[]'); await pg.click('#rkGo'); ok('rakg:0' in await pg.evaluate('__o'),'can be turned off')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(dark())
