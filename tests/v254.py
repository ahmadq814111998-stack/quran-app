# v2.54: istikhara, khums calculator, Quran translation, dua memorisation
import asyncio, json, datetime
from playwright.async_api import async_playwright
URL='file:///home/claude/quran-app/app/assets/index.html'
SH='/home/claude/zad-work/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait')
        await pg.add_init_script("""window.__rem=null;window.__say=[];window.__recN=0;
          window.ZadApp={setReminders:function(j){__rem=JSON.parse(j)},recStop:function(){},recStop2:function(){},shareText:function(t){window.__sh=t},
            recStart:function(){__recN++;var t=__say.shift();setTimeout(function(){onSpeechReady();if(t==null)return;setTimeout(function(){if(t==='E7')onSpeechErr(7);else onSpeech(t)},80)},120)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto(URL+'#more'); await pg.wait_for_timeout(600)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        E=pg.evaluate
        # ---------- istikhara
        await pg.click('[data-href="ist"]'); await pg.wait_for_timeout(300)
        ok(await E("location.hash")=='#ist','ist route'); ok('اقرأ سورة الإخلاص' in await pg.inner_text('#v-ist'),'quran steps')
        await pg.click('#istOpen'); await pg.wait_for_timeout(2600)
        r=await pg.inner_text('#istRes'); pgn=await E("zadTest.IST.pg")
        ok(1<=pgn<=604 and pgn%2==1,'random right-hand page %d'%pgn); ok('افتح الصفحة' in r,'result card')
        await pg.screenshot(path=SH+'ist_q.png',full_page=True)
        await pg.click('#istRes [data-href^="p/"]'); await pg.wait_for_timeout(800); ok((await E("location.hash")).startswith('#p/%d/'%pgn),'opens page')
        await E("location.hash='ist'"); await pg.wait_for_timeout(300)
        await pg.click('[data-ist=r]'); await pg.wait_for_timeout(200)
        # fixed decks: افعل×3 first → result after 3; mixed → result when one side reaches 3
        for deck,order,exp,n in [([1,1,1,0,0,0],[0,1,2,3],'افعل',3),([1,0,1,0,0,1],[0,1,2,3,4,5],'لا تفعل',5),([0,1,1,1,0,0],[0,1,2,3],'افعل',4)]:
            await E("zadTest.IST.cards=%s;zadTest.IST.drawn=[];zadTest.IST.res='';location.hash='ist';window.dispatchEvent(new HashChangeEvent('hashchange'))"%json.dumps(deck)); await pg.wait_for_timeout(200)
            for i in order:
                el=await pg.query_selector('[data-isc="%d"]'%i)
                if await el.is_disabled(): break
                await el.click(); await pg.wait_for_timeout(80)
            txt=await pg.inner_text('.istR'); d=await E("zadTest.IST.drawn.length")
            ok(exp in txt and (exp!='افعل' or 'لا' not in txt) and d==n,'riqa deck %s → %s after %d (got %s, %d)'%(deck,exp,n,txt,d))
        ok(await pg.locator('.istCard:not(.up)').first.is_disabled(),'cards locked after result')
        await pg.screenshot(path=SH+'ist_r.png',full_page=True)
        await pg.click('[data-ist=h]'); await pg.wait_for_timeout(200); ok(await pg.locator('.istToday').count()==1,'hours: today highlighted')
        await pg.click('[data-ist=s]'); await pg.wait_for_timeout(200); await pg.click('[data-isb="2"]'); ok('لا تفعل' in await pg.inner_text('#isbR'),'tasbih helper')
        # ---------- khums
        await E("location.hash='khums'"); await pg.wait_for_timeout(300)
        ok(await E("zadTest.numIn('١٢٣٫٥')")==123.5 and await E("zadTest.numIn('1,250.75')")==1250.75 and await E("zadTest.numIn('abc')")==0,'numIn Arabic digits')
        for k,v in [('cash','١٠٠٠'),('bank','500'),('debt','100'),('prev','400')]:
            await pg.fill('#kh_'+k,v)
        c=json.loads(await E("JSON.stringify(zadTest.khCalc())"))
        ok(c['net']==1000 and c['k']==200,'net 1000 khums 200 %s'%c)
        res=(await pg.inner_text('#khRes')).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')); ok('200' in res and '100' in res,'result shown with halves')
        await pg.screenshot(path=SH+'khums.png',full_page=True)
        await pg.click('#khPaid'); await pg.click('#khPaid'); await pg.wait_for_timeout(200)
        v=json.loads(await E("JSON.stringify(zadTest.S.khm)"))
        ok(v['v']=={'prev':1200} and len(v['log'])==1 and v['log'][0]['k']==200,'paid: prev=1200, logged %s'%v['v'])
        await pg.click('#khUndo'); await pg.wait_for_timeout(100); ok(await E("zadTest.S.khm.v.cash")==1000 and await E("zadTest.S.khm.log.length")==0,'undo restores')
        await E("zadTest.S.khm.v={cash:50};zadTest.S.khm.cur='ر.س'"); ok(await E("zadTest.khCalc().k")==10 and '10' in (await E("zadTest.khFmt(10)")).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')),'SAR')
        await E("zadTest.S.khm.v={prev:500,cash:100}"); ok(await E("zadTest.khCalc().net")==0,'prev capped, no khums')
        # date: gregorian tomorrow → reminder 7402 at 09:00; and in 8 days → weekly reminder 7403 (o=1) at 20:00
        t=datetime.date.today()+datetime.timedelta(days=1)
        await E("zadTest.S.dr.khums=1;zadTest.S.khm.d={c:'g',m:%d,d:%d};zadTest.schedule()"%(t.month,t.day))
        ids=await E("__rem.filter(function(x){return x.go==='khums'}).map(function(x){return x.id+'@'+new Date(x.t).getHours()})"); ok('7402@9' in ids,'on-day reminder %s'%ids)
        t8=datetime.date.today()+datetime.timedelta(days=8)
        await E("zadTest.S.khm.d={c:'g',m:%d,d:%d};zadTest.schedule()"%(t8.month,t8.day))
        ids=await E("__rem.filter(function(x){return x.go==='khums'}).map(function(x){return x.id+'@'+new Date(x.t).getHours()})"); ok('7403@20' in ids,'week-before reminder %s'%ids)
        ok(await E("(function(){zadTest.S.khm.d={c:'g',m:2,d:31};return zadTest.khIsDay({},new Date(2027,1,28,12))&&!zadTest.khIsDay({},new Date(2027,1,27,12))})()"),'Feb 31 → last day')
        ok(await E("(function(){zadTest.S.khm.d={c:'h',m:9,d:30};var n=zadTest.khNext();return !!n})()"),'hijri 30 has a next date')
        await E("location.hash='khums'"); await pg.wait_for_timeout(200)
        # ---------- translation
        await E("zadTest.S.q.tr='q';location.hash='p/1'"); await pg.wait_for_timeout(1800)
        n=await pg.locator('#mus .tr').count(); na=await pg.locator('#mus .a').count(); first=await pg.locator('#mus .tr').first.inner_text()
        ok(n==na and n>0 and first.startswith('In the Name of Allah'),'translation under each ayah (%d/%d)'%(n,na))
        await pg.screenshot(path=SH+'tr.png',full_page=True)
        await pg.click('#mus .tr >> nth=1'); await pg.wait_for_timeout(200); ok(await pg.locator('#sheet').count()==0,'tap on translation opens nothing')
        await pg.click('#mus .a >> nth=1'); await pg.wait_for_timeout(300); await pg.click('[data-as=tr]'); await pg.wait_for_timeout(1500)
        sh=await pg.inner_text('#sheet'); ok('Qarai' in sh and 'Pickthall' in sh and 'All praise' in sh,'translation sheet both')
        await E("zadTest.S.q.tr=''")
        # ---------- dua memorisation
        x,pp,nm=await E("(function(){var F=MAF.f.filter(function(f){return f[0].indexOf('دعاء العهد')>=0})[0];return [F[2],F[3],F[0]]})()") if await E("!!window.MAF") else (None,None,None)
        if x is None:
            await E("location.hash='duas'"); await pg.wait_for_timeout(2000)
            x,pp,nm=await E("(function(){var F=MAF.f.filter(function(f){return f[0].indexOf('دعاء العهد')>=0})[0];return [F[2],F[3],F[0]]})()")
        await E("location.hash='t/%d/%d/'+encodeURIComponent(%s)"%(x,pp,json.dumps(nm))); await pg.wait_for_timeout(900)
        await pg.click('[data-href^="dmem/"]'); await pg.wait_for_timeout(900)
        N=await E("zadTest.DM.segs.length"); ok(N>3 and (await E("location.hash")).startswith('#dmem/'),'dmem opened, %d segments'%N)
        ok(await E("zadTest.dmTok('صلى‌الله‌عليه‌وآله (ثلاثاً) والسلام').filter(function(t){return !t.skip}).length")==5,'ZWNJ split + bracket skipped')
        await pg.click('[data-dmm=h]'); await pg.wait_for_timeout(100); ok(await pg.locator('.dmTxt.dmHide').count()==1,'hide mode')
        await pg.screenshot(path=SH+'dmem.png',full_page=True)
        said=await E("zadTest.DM.tok.filter(function(t){return !t.skip}).map(function(t){return t.w}).join(' ')")
        await E("__say=[%s]"%json.dumps(said)); await pg.click('#dmRec'); await pg.wait_for_timeout(900)
        st=await pg.inner_text('#dmSt'); e=json.loads(await E("JSON.stringify(zadTest.S.dmem[zadTest.DM.key])"))
        ok('أحسنت' in st and e and '0' in e['m'] and e['m']['0']['lv']==1,'correct recitation memorises segment 1 (%s)'%st)
        ok(await E("window.onSpeech===undefined||window.onSpeech.toString().indexOf('dmHeard')<0"),'handlers restored after finish')
        await pg.click('#dmNext'); await pg.wait_for_timeout(200)
        ws=await E("zadTest.DM.tok.filter(function(t){return !t.skip}).map(function(t){return t.w})")
        wrong=' '.join([ws[0],ws[1],'كتاب',ws[3]])
        await E("__say=[%s,'E7',null]"%json.dumps(wrong)); await pg.click('#dmRec'); await pg.wait_for_timeout(1200)
        ok(await pg.locator('#dmT .dw.er').count()>0,'wrong words red'); ok(await E("zadTest.DM.on"),'keeps listening after error 7')
        await E("location.hash='duas'"); await pg.wait_for_timeout(600); ok(not await E("zadTest.DM.on"),'route change stops listening')
        await pg.click('[data-dt=dmem]'); await pg.wait_for_timeout(300); ok(nm[:6] in await pg.inner_text('#v-duas') or 'العهد' in await pg.inner_text('#v-duas'),'listed in 🧠 أحفظ')
        await E("history.back()"); await pg.wait_for_timeout(800)
        await E("location.hash='dmem/%d/%d/x'"%(x,pp)); await pg.wait_for_timeout(500)
        await pg.click('#dmOk'); await pg.wait_for_timeout(200); ok(await E("zadTest.DM.i")==2 and '1' in await E("Object.keys(zadTest.S.dmem[zadTest.DM.key].m)"),'manual ✅ → next')
        # due review: make seg 0 due, easy → lv 2
        await E("zadTest.S.dmem[zadTest.DM.key].m[0].at=0"); await pg.click('[data-dms="0"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-dmg=easy]'); ok(await E("zadTest.S.dmem[zadTest.DM.key].m[0].lv")==2,'review easy → lv2')
        # stale hash
        await E("zadTest.S.dmem[zadTest.DM.key].h='zz';zadTest.S.dmem[zadTest.DM.key].N=999;zadTest.DM.key='';location.hash='duas'"); await pg.wait_for_timeout(300); await E("location.hash='dmem/%d/%d/x'"%(x,pp)); await pg.wait_for_timeout(600)
        ok(await pg.locator('#dmReset').count()==1,'text changed banner')
        # old user blob without new keys
        await E("localStorage.setItem('zad.v1',JSON.stringify({city:zadTest.S.city}))"); await pg.reload(); await pg.wait_for_timeout(800)
        for h in ['khums','ist','duas','more']:
            await E("location.hash='%s'"%h); await pg.wait_for_timeout(500)
        ok(await E("!!zadTest.S.khm&&!!zadTest.S.dmem"),'old state migrated')
        ok(not errs,'no page errors %s'%errs)
        await b.close()
asyncio.run(main())
