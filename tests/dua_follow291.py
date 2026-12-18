import asyncio, json
from playwright.async_api import async_playwright
# v2.91: dua text follows the reciter (estimate + user anchors)
async def main():
    ok=[];bad=[]
    def chk(n,c,info=''):
        (ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n,info)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("""window.__p=[];window.__c=[];window.__st={on:false};window.ZadApp={setReminders:function(){},askNotif:function(){},
          qPlay:function(j){var o=JSON.parse(j);__p.push(o);__st={on:true,single:!!o.url,paused:false,pos:0,dur:600000}},qCtl:function(c){__c.push(c);if(c==='stop'){__st={on:false};setTimeout(function(){onQState('stop')},10)}if(c==='toggle')__st.paused=!__st.paused},qState:function(){return JSON.stringify(__st)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#duas'); await pg.wait_for_timeout(1200)
        async def openK():
            await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(250); await pg.click('[data-dt=fav]'); await pg.wait_for_timeout(150)
            await pg.click('#v-duas .li:has-text("دعاء كميل")'); await pg.wait_for_timeout(500)
        await openK()
        await pg.click('[data-da="p0"]'); await pg.wait_for_timeout(700)
        chk('follow button', await pg.is_visible('[data-da=fol]'))
        # intro: at 10 s nothing past line 0
        await pg.evaluate('__st.pos=10000'); await pg.wait_for_timeout(700)
        cur=await pg.evaluate('zadTest.DF.cur'); chk('lead-in keeps line 0', cur==0, cur)
        await pg.evaluate('__st.pos=300000'); await pg.wait_for_timeout(800)
        r=await pg.evaluate("""(function(){var D=zadTest.DF,i=D.cur,lead=Math.min(25000,600000*.03),c=(300000-lead)/(600000-lead)*D.C;var e=0;for(var k=0;k<D.F.length;k++)if(D.F[k]<=c)e=k;return [i,e,D.L.length,!!document.querySelector('#v-text .daNear')]})()""")
        chk('estimate = expected line', r[0]==r[1] and r[3], r)
        top=await pg.evaluate("document.querySelector('#v-text .daNear').getBoundingClientRect().top")
        chk('scrolled into view', 150<top<760, top)
        # sync tap on another line
        await pg.evaluate("zadTest.DF.hold=0")
        tgt=r[0]+15
        await pg.evaluate(f"zadTest.DF.L[{tgt}].scrollIntoView({{block:'center'}})"); await pg.wait_for_timeout(200)
        await pg.evaluate(f"zadTest.DF.L[{tgt}].click()"); await pg.wait_for_timeout(800)
        cur=await pg.evaluate('zadTest.DF.cur'); now=await pg.evaluate("!!document.querySelector('#v-text .daNow')")
        chk('anchor moves highlight', cur==tgt and now, cur)
        sync=await pg.evaluate("JSON.stringify(zadTest.S.daSync)"); chk('anchor saved', '300000' in sync, sync[:120])
        await pg.evaluate('__st.pos=330000'); await pg.wait_for_timeout(700)
        cur2=await pg.evaluate('zadTest.DF.cur'); chk('moves forward after anchor', cur2>tgt, cur2)
        # chip: play from here (undo + seek)
        await pg.evaluate('__st.pos=330000');
        await pg.evaluate("zadTest.DF.L[5].scrollIntoView({block:'center'})"); await pg.evaluate("zadTest.DF.L[5].click()"); await pg.wait_for_timeout(300)
        chip=await pg.is_visible('.dfChip'); chk('chip shown', chip)
        await pg.click('.dfChip'); await pg.wait_for_timeout(300)
        seeks=[c for c in await pg.evaluate('__c') if c.startswith('seek:')]
        sync2=await pg.evaluate("zadTest.S.daSync[zadTest.DA.tp].a.length")
        chk('seek sent + anchor undone', len(seeks)==1 and sync2==1 and int(seeks[0][5:])<300000, (seeks,sync2))
        await pg.screenshot(path='/tmp/follow.png')
        # toggle off
        await pg.click('[data-da=fol]'); await pg.wait_for_timeout(200); await pg.click('[data-dfm=tog]'); await pg.wait_for_timeout(700)
        chk('off = no highlight', not await pg.evaluate("!!document.querySelector('#v-text .daNow,#v-text .daNear')"))
        await pg.click('[data-da=fol]'); await pg.wait_for_timeout(200); await pg.click('[data-dfm=tog]'); await pg.wait_for_timeout(200)
        # reopen: anchors reused, reset clears
        await openK(); await pg.wait_for_timeout(900)
        chk('reopen uses saved anchor', await pg.evaluate("!!document.querySelector('#v-text .daNow')"))
        await pg.click('[data-da=fol]'); await pg.wait_for_timeout(200); await pg.click('[data-dfm=reset]'); await pg.wait_for_timeout(800)
        chk('reset -> estimate', await pg.evaluate("!document.querySelector('#v-text .daNow')&&!!document.querySelector('#v-text .daNear')"))
        # buffering / unknown duration: no change
        await pg.evaluate('__st.dur=-1;__st.pos=0'); c0=await pg.evaluate('zadTest.DF.cur'); await pg.wait_for_timeout(800)
        chk('dur -1 ignored', await pg.evaluate('zadTest.DF.cur')==c0)
        await pg.evaluate('__st.dur=600000;__st.pos=300000')
        # stop clears
        await pg.click('[data-da=stop]'); await pg.wait_for_timeout(400)
        chk('stop clears', not await pg.evaluate("!!document.querySelector('#v-text .daNow,#v-text .daNear')"))
        # partial (DXL أعمال item 35 = Kumayl inside Thursday-night aamal): no highlight until anchored
        await pg.evaluate("location.hash='t/35/0'"); await pg.wait_for_timeout(700)
        if await pg.is_visible('[data-da="p0"]'):
            await pg.click('[data-da="p0"]'); await pg.wait_for_timeout(300); await pg.evaluate('__st.pos=200000'); await pg.wait_for_timeout(800)
            chk('partial: no estimate', await pg.evaluate("zadTest.DA.part&&!document.querySelector('#v-text .daNow,#v-text .daNear')"))
            await pg.evaluate("zadTest.DF.L[3].click()"); await pg.wait_for_timeout(300); await pg.evaluate('__st.pos=230000'); await pg.wait_for_timeout(800)
            cur=await pg.evaluate('zadTest.DF.cur'); chk('partial: follows after anchor', cur>3, cur)
        else: chk('partial item has player', False)
        chk('no page errors', not errs, errs)
        await b.close()
    print(len(ok),'pass',len(bad),'fail')
asyncio.run(main())
