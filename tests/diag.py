# v2.68 full check: verdict + fix buttons, feature-level source verdicts, play test (advance/stall/drops), all-links probe, report
import asyncio, json
from playwright.async_api import async_playwright
MOCK="""window.__r=[];window.__qp=[];window.__sh=[];window.__pr=[];window.__os=[];window.__st={on:false};window.__mode='ok';
window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},openBattery:function(){__os.push('bat')},openFsi:function(){},shareText:function(t){__sh.push(t)},
 openSet:function(w){__os.push(w)},volInfo:function(){return JSON.stringify({boost:1,amax:true,mc:1,mm:15,ac:5,am:7})},volSet:function(){},
 adhanInfo:function(){return JSON.stringify({n:'',f:''})},qDlList:function(){return '{"files":3,"bytes":3000000}'},
 diag:function(){return JSON.stringify({sdk:34,model:'Samsung S23',notif:true,chPrayer:2,exact:true,fsi:false,bat:false,dnd:3,bgr:false,ps:false,mic:true,locP:true,locOn:true,
   net:{on:true,type:'wifi',valid:true,metered:false,ds:1},free:5e9,rem:300,remAdhan:90,next:Date.now()+3600e3,nextTitle:'حان الآن وقت صلاة الظهر',maxAdhan:Date.now()+29*864e5,fired:3,vc:79})},
 dProbe:function(j){__pr.push(JSON.parse(j))},
 qPlay:function(j){__qp.push(JSON.parse(j));__st={on:true,single:true,pos:0,drops:0,k:0}},qCtl:function(c){if(c==='stop')__st={on:false}},
 qState:function(){if(__st.on){__st.k++;var u=__qp[__qp.length-1].url;if(/rafed/.test(u)){if(__st.k<5)__st.pos+=1000}else if(/imamali/.test(u)){if(__st.k==6)__st.drops=1;__st.pos+=1000}else __st.pos+=1000}return JSON.stringify(__st)},
 dDlList:function(){return '{"files":{},"dir":"/d","bytes":0}'}};"""
async def main():
    ok=True
    def chk(c,m):
        nonlocal ok; print(('✓ ' if c else '✗ ')+m); ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome'); pg=await b.new_page(timezone_id='Asia/Kuwait')
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK); await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#set'); await pg.wait_for_timeout(1000)
        await pg.click('#diagB'); await pg.wait_for_timeout(300)
        t=await pg.inner_text('#sheet'); tc=await pg.evaluate("document.getElementById('sheet').textContent"); chk('الفحص الشامل' in t and 'Samsung' in tc,'sheet + device')
        chk('فيه' in t and 'مشاكل' in t,'verdict counts problems: '+t[:80].replace('\n',' '))
        chk('عدم الإزعاج' in t and 'صامتة' in t and 'ما اخترت أذان' in t,'DnD / silent channel / no adhan file flagged')
        chk(await pg.locator('#dgBat').count()==1,'battery fix button')
        await pg.click('[data-fix=channel]'); await pg.click('[data-fix=dnd]'); os_=await pg.evaluate("__os.filter(function(x){return x!=='bkpend'})"); chk(os_==['channel','dnd'],'fix buttons → openSet %s'%os_)
        pr=await pg.evaluate('__pr'); chk(len(pr)==1 and len(pr[0])==11,'source probe sent (%d)'%len(pr[0]))
        node1=await pg.evaluate("document.getElementById('sheet')===document.getElementById('sheet')&&(window.__n=document.getElementById('sheet'),1)")
        await pg.evaluate("onDProbe(JSON.stringify({duas:'err|900|HTTP 404',ia:'ok|1200|-1|text/html',rafed:'html|300|900|text/html',hoda:'err|15000|SocketTimeoutException',arch:'ok|2000|41000000|video/mp4',qr:'err|1|x',qm:'err|1|x',mq:'ok|500|1|audio/mpeg',adh:'ok|1|1|a',adg:'ok|1|1|a',upd:'json|100|120|text/plain'}),'src')"); await pg.wait_for_timeout(100)
        chk(await pg.evaluate("document.getElementById('sheet')===window.__n"),'repaint keeps the sheet (no jump)')
        t=await pg.inner_text('#dgBody'); chk('تلاوة القرآن بالآيات' in t and 'ولا مصدر يوصل' in t,'feature fails only when all sources fail')
        chk('صوت الأدعية والزيارات' in t and 'بعض المصادر ما ترد' in t,'dua feature ok with partial sources')
        await pg.click('#dgPlay'); await pg.wait_for_timeout(300)
        t=await pg.inner_text('#dgBody'); chk('⏳ يجرّب' in t,'play test running')
        await pg.wait_for_timeout(90000)
        t=await pg.inner_text('#dgBody'); print(t[t.find('تجربة التشغيل'):][:400])
        chk('تشغيل من duas.org' in t and 'وقف ١ مرة' in t and 'انقطع ورجع ١ مرة' in t,'stall + drop detected')
        qp=await pg.evaluate('__qp'); chk(len(qp)==4 and '002282' in qp[3]['url'],'4 plays, Quran long ayah')
        await pg.click('#dgLinks'); await pg.wait_for_timeout(200)
        pr=await pg.evaluate('__pr[__pr.length-1]'); chk(pr.get('t')=='links' and len(pr['l'])>250,'links probe sent: %d'%len(pr.get('l',[])))
        await pg.evaluate("onDProbeP(10,%d,'links')"%len(pr['l'])); t=await pg.inner_text('#dgLinks'); chk('١٠' in t or '10' in t,'progress shown')
        await pg.evaluate("var o={};__pr[__pr.length-1].l.forEach(function(x,i){o[x[0]]=i==3?'err|1|HTTP 404':'ok|1|1|a'});onDProbe(JSON.stringify(o),'links')"); await pg.wait_for_timeout(100)
        t=await pg.inner_text('#dgBody'); chk('خربانة' in t,'broken link listed')
        await pg.click('#dgShare'); sh=await pg.evaluate('__sh'); chk(len(sh)==1 and 'rafed: html' in sh[0] and '[روابط خربانة]' in sh[0] and 'HTTP 404' in sh[0],'report')
        print(sh[0][:900] if sh else '')
        await pg.click('#dgAdhan'); r=await pg.evaluate("__r[__r.length-1]"); chk(any(x['id']==9998 for x in r),'test adhan')
        chk(not errs,'no page errors %s'%errs[:2]); await b.close()
    print('ALL OK' if ok else 'FAILED')
asyncio.run(main())
