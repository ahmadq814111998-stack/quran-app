# v2.58 🎮 لعبة المعصومين: question generator sanity + quiz / who / match / cards flows
import asyncio
from playwright.async_api import async_playwright
SH='/home/claude/zad-work/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':860})
        await pg.add_init_script("window.ZadApp={setReminders:function(){}}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#more'); await pg.wait_for_timeout(500)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        E=pg.evaluate
        ok(await E("zadTest.M14.length")==14,'14 entries')
        # generator: 4 distinct options, exactly one correct, no ambiguity
        bad=await E("""(function(){var T=zadTest,bad=[],n=0;for(var lv=1;lv<=3;lv++)for(var r=0;r<400;r++){var q=T.gQ(lv,{});if(!q){bad.push('null '+lv);continue}n++;
          if(q.o.length!==4||new Set(q.o).size!==4)bad.push('opts '+q.q);if(!(q.a>=0&&q.a<4))bad.push('ans '+q.q);
          if(q.o.some(function(o){return o==null||o===''}))bad.push('empty '+q.q)}return [n,bad.slice(0,8)]})()""")
        ok(not bad[1],'generator %d questions, problems %s'%(bad[0],bad[1]))
        # reverse questions: no distractor shares the asked value (e.g. two people born in Medina)
        amb=await E("""(function(){var T=zadTest,out=[];for(var r=0;r<1500;r++){var q=T.gQ(1+r%3,{});if(!q)continue;var k=q.k.replace(/[rf]\\d+$/,''),rev=/r\\d+$/.test(q.k),e=T.M14[+q.k.match(/\\d+$/)[0]],F=T.GF[k];
          if(rev&&k!=='h'){var v=F.g(e);q.o.forEach(function(o,i){if(i===q.a)return;var x=T.M14.filter(function(m){return m.s===o||m.nn===o})[0];var w=F.g(x);if(w!=null&&w===v)out.push(q.q+' / '+o)})}
          if(!rev){q.o.forEach(function(o,i){if(i!==q.a&&o===q.o[q.a])out.push(q.q)})}}return out.slice(0,5)})()""")
        ok(not amb,'no ambiguous answers %s'%amb)
        sample=await E("(function(){var a=[];for(var i=0;i<6;i++){var q=zadTest.gQ(1+i%3,{});a.push(q.q+' → '+q.o[q.a])}return a})()")
        print('\n'.join(sample))
        # quiz flow
        await pg.click('[data-href="g14"]'); await pg.wait_for_timeout(300); ok(await E("location.hash")=='#g14','route')
        await pg.screenshot(path=SH+'g14_home.png',full_page=True)
        await pg.click('[data-glv="2"]'); await pg.click('[data-gm="quiz"]'); await pg.wait_for_timeout(200)
        ok(await pg.locator('.g14O').count()==4,'4 options')
        await pg.click('#gCut'); ok(await pg.locator('.g14O.cut').count()==2,'cut 2'); ok(await pg.locator('#gCut').count()==0 or await pg.locator('#gCut').is_disabled(),'cut once')
        for i in range(10):
            a=await E("zadTest.G.qs[zadTest.G.i].a")
            pick=a
            if i%3==0:
                pick=await E("(function(){var a=zadTest.G.qs[zadTest.G.i].a;for(var j=0;j<4;j++){var b=document.querySelector('[data-go=\"'+j+'\"]');if(j!==a&&!b.disabled)return j}return a})()")
            await pg.click('[data-go="%d"]'%pick)
            if i==0: await pg.screenshot(path=SH+'g14_q.png',full_page=True)
            await pg.click('#gNext')
        txt=await pg.inner_text('#v-g14'); ok('نقطة' in txt and 'راجع الأخطاء' in txt,'quiz end + review'); ok(await E("zadTest.S.g14.best.q2")>0,'best saved')
        # timeout path
        await pg.click('[data-gm="quiz"]'); await E("zadTest.G.left=1"); await pg.wait_for_timeout(1300); ok('خلص الوقت' in await pg.inner_text('#v-g14'),'timer runs out')
        await E("location.hash='more'"); await pg.wait_for_timeout(200); ok(await E("zadTest.G.tm")==None,'timer stopped on leave')
        # who
        await E("location.hash='g14'"); await pg.wait_for_timeout(200); await E("zadTest.G.mode='home'"); await E("location.hash='more'"); await E("location.hash='g14'"); await pg.wait_for_timeout(200)
        await pg.click('[data-gm="who"]'); await pg.wait_for_timeout(100)
        await pg.click('#gHint'); ok(await pg.locator('.g14Hint').count()==2,'second hint')
        for r in range(5):
            idx=await E("zadTest.M14.indexOf(zadTest.G.who.order[zadTest.G.who.i])")
            if r==0:
                wrong=(idx+1)%14; await pg.click('[data-gw="%d"]'%wrong); ok(await pg.locator('.g14N.er').count()==1,'wrong guess red')
                await pg.screenshot(path=SH+'g14_who.png',full_page=True)
            await pg.click('[data-gw="%d"]'%idx); await pg.click('#gWNext')
        ok(await E("zadTest.S.g14.best.who")>0 and 'عرفت' in await pg.inner_text('#v-g14'),'who end')
        # match each category
        for ci in range(4):
            await pg.click('[data-gm="home"]') if await pg.locator('[data-gm="home"]').count() else None
            await pg.click('[data-gmc="%d"]'%ci); await pg.wait_for_timeout(100)
            n=await pg.locator('[data-gml]').count(); ok(n==6,'match cat %d has 6 pairs'%ci)
            if ci==0:
                await pg.click('[data-gml="0"]'); await pg.click('[data-gmr="1"]'); ok(await E("zadTest.G.match.bad")==1,'wrong pair counted')
                await pg.screenshot(path=SH+'g14_match.png',full_page=True)
            for i in range(6):
                await pg.click('[data-gml="%d"]'%i); await pg.click('[data-gmr="%d"]'%i)
            ok('نقطة' in await pg.inner_text('#v-g14'),'match %d done'%ci)
        await pg.click('[data-gm="home"]'); await pg.click('[data-gm="learn"]'); ok(await pg.locator('.g14L').count()==14,'14 cards')
        await pg.click('.g14L summary >> nth=9'); await pg.screenshot(path=SH+'g14_learn.png',full_page=True)
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())
