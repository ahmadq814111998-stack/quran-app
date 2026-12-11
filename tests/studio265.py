# v2.65 🎙️ استوديو التلاوة: analysis on a synthetic voice, render, WAV/MP3 export, chunked share
import asyncio
from playwright.async_api import async_playwright
SH='/home/claude/zad-work/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required'])
        pg=await b.new_page(viewport={'width':390,'height':860})
        await pg.add_init_script("""window.__sh={chunks:0,bytes:0};window.ZadApp={setReminders:function(){},shareText:function(t){window.__txt=t},
          shareBegin:function(n){__sh.name=n},shareChunk:function(c){__sh.chunks++;__sh.bytes+=atob(c).length;if(__sh.chunks===1)__sh.head=Array.from(atob(c).slice(0,4)).map(function(x){return x.charCodeAt(0)})},shareEnd:function(){__sh.end=1;setTimeout(function(){onShareFile(1)},10)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#more'); await pg.wait_for_timeout(500)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        E=pg.evaluate
        await pg.click('[data-href="studio"]'); await pg.wait_for_timeout(300); ok(await E("location.hash")=='#studio','route')
        await pg.wait_for_selector('.stQ'); q=await pg.inner_text('.stQ'); ok('سورة الأعلى' in q and 'سورة الغاشية' in q and '﴿١٩﴾' in q and '﴿٢٦﴾' in q,'read-along: الأعلى + الغاشية')
        await pg.screenshot(path=SH+'studio_read.png')
        await pg.click('[data-strd="qs"]'); q=await pg.inner_text('.stQ'); ok('سورة الفاتحة' in q and 'سورة الناس' in q,'read-along: short surahs')
        await pg.click('[data-strd="ag"]')
        # synthetic recitation: 1 s room tone, then 20 s of a 150 Hz voice (harmonics, vibrato, syllables) + 7 kHz hiss
        an=await E("""(function(){var sr=48000,n=sr*21,x=new Float32Array(n),s=1;var r=function(){s=s*16807%2147483647;return s/2147483647*2-1},ph=0;
          for(var i=0;i<n;i++){var t=i/sr,v=0;x[i]=r()*0.0008;if(t>1){var env=Math.max(0,Math.sin(Math.PI*((t-1)%0.9)/0.9))*(t%6<3?0.25:0.6);ph+=2*Math.PI*150*(1+0.01*Math.sin(2*Math.PI*5*t))/sr;
            for(var h=1;h<=12;h++)v+=Math.sin(ph*h)/h;x[i]+=v*env*0.35+r()*0.02*env+Math.sin(2*Math.PI*7000*t)*0.03*env}}
          return zadTest.stLoad(x,sr).then(function(){return JSON.stringify(zadTest.ST.an)})})()""")
        import json; an=json.loads(an)
        ok(abs(an['f0']-150)<12,'pitch ≈150 Hz (%.1f)'%an['f0']); ok(an['noise']<-55,'noise floor from room tone (%.1f)'%an['noise'])
        st=json.loads(await E("JSON.stringify(zadTest.ST.set)")); print('settings',st)
        ok(60<=st['hp']<=120 and st['ratio'] in (2,3,4) and -50<=st['thr']<=-5 and st['gate'] is False,'auto settings in range')
        await pg.wait_for_timeout(500)
        pk=await E("(function(){var o=zadTest.ST.out,m=0;for(var c=0;c<2;c++){var d=o.getChannelData(c);for(var i=0;i<d.length;i++)m=Math.max(m,Math.abs(d[i]))}return [m,o.length,zadTest.ST.buf.length]})()")
        ok(pk[0]<=0.8913 and pk[1]>pk[2],'rendered: peak ≤ −1 dBFS (%.3f) with reverb tail'%pk[0])
        await pg.screenshot(path=SH+'studio.png',full_page=True)
        txt=await pg.inner_text('#v-studio'); ok('طبقة صوتك' in txt and 'متوسطة' in txt,'report shows medium voice')
        # sliders + presets re-render
        await pg.click('.stAdv summary'); await pg.locator('[data-stf="mix"]').fill("30"); await pg.wait_for_timeout(4000)
        ok(await E("zadTest.ST.set.mix")==30 and await E("!!zadTest.ST.out"),'slider re-renders')
        await pg.click('[data-strv="haram"]'); await pg.wait_for_timeout(1500); ok(await E("zadTest.ST.set.dec")==3.2,'haram preset')
        await pg.click('#stGate'); await pg.wait_for_timeout(3000); ok(await E("zadTest.ST.set.gate===true && !!zadTest.ST.out"),'gate toggle re-renders')
        # copy settings
        await pg.click('#stCopy'); ok('Compressor' in await E("window.__txt||''"),'copy settings text')
        # WAV export via chunked bridge
        await pg.click('#stWavB'); await pg.wait_for_timeout(1500)
        sh=await E("window.__sh"); ok(sh.get('end') and sh['name'].endswith('.wav') and sh['head']==[82,73,70,70],'WAV shared in %d chunks (%d bytes)'%(sh['chunks'],sh['bytes']))
        await E("window.__sh={chunks:0,bytes:0}")
        await pg.click('#stMp3'); await pg.wait_for_timeout(15000)
        sh=await E("window.__sh"); ok(sh.get('end') and sh['name'].endswith('.mp3') and sh['head'][0]==255,'MP3 shared (%s, %d bytes)'%(sh.get('head'),sh['bytes']))
        ok('تم' in await pg.inner_text('#stEx'),'done message')
        # real mic path with Chrome's fake device: record 6 s
        await E("location.hash='studio'"); await pg.click('#stRec'); await pg.wait_for_timeout(6500)
        ok(await E("zadTest.ST.rec") and await pg.locator('.stQ').count()==1,'recording with text on screen'); await pg.click('#stStop'); await pg.wait_for_timeout(2500)
        ok(await E("zadTest.ST.buf.length")>48000*5 or await E("zadTest.ST.buf.length")>44100*5,'recorded buffer')
        await pg.click('#stRec'); await pg.wait_for_timeout(800); await E("location.hash='more'"); await pg.wait_for_timeout(500)
        ok(not await E("zadTest.ST.rec") and await E("zadTest.ST.stream")==None,'leaving the page stops and releases the mic')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())
