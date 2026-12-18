# v2.77 📕 الذنوب الكبيرة: book + playlist player
import asyncio,json,re
from playwright.async_api import async_playwright
SH='/home/claude/zad-work/shots/'
U='file:///home/claude/quran-app/app/assets/index.html'
MOCK="""window.calls=[];window.__q={on:false};window.ZadApp={setReminders:function(){},askNotif:function(){},shareText:function(t){window.__sh=t},
 qPlay:function(j){var o=JSON.parse(j);calls.push(['play',o]);__q={on:true,paused:false,single:true,list:!!o.list,li:o.i}},
 qCtl:function(c){calls.push(['ctl',c]);if(c==='toggle'){__q.paused=!__q.paused;onQState(__q.paused?'pause':'play')}if(c==='stop'){__q={on:false};onQState('stop')}if(c==='next'){__q.li++;onQItem(__q.li)}if(c==='prev'){__q.li--;onQItem(__q.li)}},
 qState:function(){return JSON.stringify(__q)},dDl:function(j){window.__dl=JSON.parse(j)},dDlList:function(){return JSON.stringify({dir:'/x/d',files:window.__files||{},bytes:0})},dDlDel:function(f){delete (window.__files||{})[f]}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome',args=['--autoplay-policy=no-user-gesture-required'])
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        async def page(native):
            pg=await b.new_page(viewport={'width':390,'height':844})
            if native: await pg.add_init_script(MOCK)
            pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
            await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
            await pg.goto(U+'#more'); await pg.wait_for_timeout(500); return pg
        pg=await page(1);E=pg.evaluate
        await pg.click('[data-href="bk/kb"]'); await pg.wait_for_timeout(1500)
        n=await pg.locator('#v-bk .li').count(); t=await pg.inner_text('#v-bk'); ok(n==29 and 'ترتيب الجزء الأول' in t and t.index('التقوى')<t.index('الشرك بالله')<t.index('القنوط من رحمة الله')<t.index('الأمن من مكر الله')<t.index('أكل الحرام (السحت)'),'part 1 order (%d)'%n)
        await pg.click('[data-kbo="t"]'); await pg.wait_for_timeout(200)
        n=await pg.locator('#v-bk .li').count(); ok(n==54,'54 chapters (%d)'%n); ok(await pg.locator('.bkSec').count()==8,'8 groups')
        await pg.click('[data-kbo="p1"]'); await pg.wait_for_timeout(200)
        await pg.screenshot(path=SH+'kb_home.png')
        bad=await E("""(function(){var o=[];BK.kab.forEach(function(x){if(!x.d||!x.r||!x.v.length||!x.a.d||!x.a.r)o.push(x.t);x.v.forEach(function(v){var z=v.split(':');if(!QURAN[z[0]-1][2][z[1]-1])o.push(v)})});return o})()"""); ok(not bad,'complete chapters %s'%bad)
        await E("location.hash='bk/kb/19'"); await pg.wait_for_timeout(700)
        tx=await pg.inner_text('#v-bk'); ok('عقوق الوالدين' in tx and 'الكافي ج٢' in tx and '﴿' in tx,'chapter text, source, verse')
        await pg.screenshot(path=SH+'kb_read.png')
        await pg.click('[data-kb="go"]'); await pg.wait_for_timeout(400)
        c=await E("calls.filter(function(x){return x[0]==='play'})"); o=c[0][1]; L=o['list']
        ok(len(L)>190 and L[o['i']].get('u','').startswith('https://raw.githubusercontent.com/') and L[o['i']]['t']=='عقوق الوالدين','playlist starts at chapter (%d items)'%len(L))
        ok(L[o['i']+1].get('s')==17 and L[o['i']+1]['a']==23 and 'u' not in L[o['i']+1],'verses by reciter, not computer voice')
        ok(await pg.locator('#kb0.on').count()==1,'first section highlighted')
        await pg.click('[data-kb="next"]'); await pg.wait_for_timeout(300); ok(await pg.locator('#kb1.on').count()==1,'next → verse highlighted')
        await pg.wait_for_timeout(500); await pg.screenshot(path=SH+'kb_play.png')
        # chapter ends → next chapter opens
        await E("(function(){var k=zadTest.kbFind(20,0);__q.li=k;onQItem(k)})()"); await pg.wait_for_timeout(700)
        ok(await E("location.hash")=='#bk/kb/20' and await pg.locator('#kb0.on').count()==1,'follows to next chapter')
        await pg.click('[data-kb="tog"]'); ok(await E("zadTest.KB.paused"),'pause'); await pg.click('[data-kb="spd"]'); ok(await E("calls.some(function(x){return x[1]==='spd:1.25'})"),'speed'); await pg.click('[data-kb="sl"]'); ok(await E("calls.some(function(x){return x[1]==='sleep:15'})"),'sleep timer')
        # reading another chapter while listening must not be pulled back
        await E("location.hash='bk/kb/33'"); await pg.wait_for_timeout(500); await E("__q.li++;onQItem(__q.li)"); await pg.wait_for_timeout(300); ok(await E("location.hash")=='#bk/kb/33','reading elsewhere is not disturbed')
        # app returns / activity recreated
        await E("zadTest.KB.on=false;__q.li=5;zadTest.kbSync()"); ok(await E("zadTest.KB.on&&zadTest.KB.k")==5,'state restored from service')
        await E("zadTest.KB.t0=0"); await pg.click('[data-kb="stop"]'); await pg.wait_for_timeout(200); ok(not await E("zadTest.KB.on") and await pg.locator('.kbS.on').count()==0,'stop')
        # section button
        await E("location.hash='bk/kb/38'"); await pg.wait_for_timeout(500); await pg.click('[data-kbp="2"]'); await pg.wait_for_timeout(200)
        ok(await E("(function(){var x=zadTest.kbAll()[zadTest.KB.k];return x.i===38&&x.j===2})()"),'▶︎ on a section')
        # 2.78 explain layer: 💡 + example read aloud, words text only, quiz
        await E("location.hash='bk/kb/39'"); await pg.wait_for_timeout(500); tx=await pg.inner_text('#v-bk'); ok(all(s in tx for s in ('💡 فهّمني','🏠 مثال','📝 معاني','🧠 هل فهمت')),'explain sections'); ok(await pg.locator('.kbW').count()==3,'hard words')
        await pg.locator('#kbQz').scroll_into_view_if_needed(); await pg.click('[data-kbq="0"]'); ok('❌' in await pg.inner_text('#kbQz'),'wrong answer'); await pg.click('[data-kbq="1"]'); ok('✅' in await pg.inner_text('#kbQz') and await E("zadTest.S.bk.kbQ['الغيبة']")==1,'right answer saved')
        await E("document.querySelector('.kbW').scrollIntoView();window.scrollBy(0,-260)"); await pg.wait_for_timeout(200); await pg.screenshot(path=SH+'kb_fahm.png')
        # text-only hadith has no play button
        await E("location.hash='bk/kb/2'"); await pg.wait_for_timeout(500); ok(await pg.locator('.kbS').count()-await pg.locator('[data-kbp]').count()==3,'long hadith, words and quiz are text only')
        # dua takes over
        await E("location.hash='fav/%D8%AF%D8%B9%D8%A7%D8%A1 %D9%83%D9%85%D9%8A%D9%84'"); await pg.wait_for_timeout(1200)
        if await pg.locator('[data-da^="p"]').count(): await pg.click('[data-da^="p"] >> nth=0'); ok(not await E("zadTest.KB.on"),'dua takes over')
        # offline
        await E("location.hash='bk/kb'"); await pg.wait_for_timeout(600); await pg.click('[data-kb="dl"]'); d=await E("__dl"); ok(len(d)==294 and all(re.match(r'd[0-9a-f]{8}\.mp3$',x[0]) for x in d) and len({x[0] for x in d})==len(d),'download list %d'%len(d))
        await E("window.__files={};__files[__dl[0][0]]=50000;onDDl(2,1,1,1,1,__dl[0][0])"); await pg.wait_for_timeout(100); await pg.click('[data-kb="first"]') if await pg.locator('[data-kb="first"]').count() else await pg.click('[data-kb="go"]'); u=await E("calls.filter(function(x){return x[0]==='play'}).pop()[1].list[0].u"); ok(u.startswith('file:///x/d/d'),'plays downloaded file '+u)
        # search + share
        await E("location.hash='lib'"); await pg.wait_for_timeout(400); await pg.fill('#bkQ','النميمة'); await pg.wait_for_timeout(1800); ok('الذنوب الكبيرة' in await pg.inner_text('#bkRes'),'search finds the book')
        await E("location.hash='bk/kb/39'"); await pg.wait_for_timeout(500); await pg.click('#bkShare'); ok('الذنوب الكبيرة، الغيبة' in (await E("__sh")) and 'undefined' not in await E("__sh"),'share'); ok(not pg.errs,'no errors %s'%pg.errs)
        # browser fallback
        pg=await page(0);E=pg.evaluate; aud=[]
        async def rt(r): aud.append(r.request.url); await r.fulfill(status=404,body='')
        await pg.route('**/*.mp3',rt)
        await E("location.hash='bk/kb/3'"); await pg.wait_for_timeout(1500); await pg.click('[data-kb="go"]'); await pg.wait_for_timeout(500); ok(aud and '/audio/kab/' in aud[0],'fallback plays url'); ok(not pg.errs,'no errors fallback %s'%pg.errs)
        # dark
        await pg.emulate_media(color_scheme='dark'); await pg.screenshot(path=SH+'kb_dark.png')
        await b.close()
asyncio.run(main())
