# v2.53 🩺 self-test sheet: info rows, source probe callback, playback test, scheduled test adhan, share text
import asyncio, json
from playwright.async_api import async_playwright
MOCK="""window.__r=[];window.__qp=[];window.__sh=[];window.__pr=[];window.__st={on:false};
window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},openBattery:function(){},shareText:function(t){__sh.push(t)},
 diag:function(){return JSON.stringify({sdk:34,model:'Samsung S23',notif:true,chPrayer:4,exact:true,fsi:false,bat:false,rem:300,remAdhan:90,next:Date.now()+3600e3,nextTitle:'حان الآن وقت صلاة الظهر',maxAdhan:Date.now()+29*864e5,fired:3})},
 dProbe:function(j){__pr.push(JSON.parse(j))},qPlay:function(j){__qp.push(JSON.parse(j));__st={on:true,single:true,pos:0}},qCtl:function(c){if(c==='stop')__st={on:false}},
 qState:function(){if(__st.on)__st.pos=(__st.pos||0)+5000;return JSON.stringify(__st)},dDlList:function(){return '{"files":{},"dir":"/d"}'}};"""
async def main():
    ok=True
    def chk(c,m):
        nonlocal ok; print(('✓ ' if c else '✗ ')+m); ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome'); pg=await b.new_page(timezone_id='Asia/Kuwait')
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK); await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#set'); await pg.wait_for_timeout(1000)
        await pg.click('#diagB'); await pg.wait_for_timeout(200)
        t=await pg.inner_text('#sheet'); chk('فحص التطبيق' in t and 'Samsung' in t and '٢٩ يوم' in t, 'sheet shows device + 29 days')
        chk(await pg.locator('#dgBat').count()==1,'battery «اسمح» button')
        pr=await pg.evaluate('__pr'); chk(len(pr)==1 and len(pr[0])==6,'probe sent for 6 sources')
        await pg.evaluate("onDProbe(JSON.stringify({duas:'ok|820|20000000|audio/mpeg',ia:'ok|1200|-1|text/html',rafed:'html|300|900|text/html',hoda:'err|15000|no response',arch:'ok|2000|41000000|video/mp4',mq:'ok|500|1|audio/mpeg'}))"); await pg.wait_for_timeout(100)
        t=await pg.inner_text('#sheet'); chk('يرد بصفحة مو صوت' in t and 'ما وصل' in t,'probe results shown')
        await pg.click('#dgPlay'); await pg.wait_for_timeout(31000)
        t=await pg.inner_text('#sheet'); chk(t.count('✅ تشغيل من')==3,'playback test 3 sources ✅')
        await pg.click('#dgAdhan'); await pg.wait_for_timeout(200)
        r=await pg.evaluate("__r[__r.length-1]"); chk(any(x['id']==9998 and x['kind']=='adhan' for x in r) and len(r)>50,'test adhan added to the full list')
        await pg.click('#dgShare'); sh=await pg.evaluate('__sh'); chk(len(sh)==1 and 'rafed: html' in sh[0] and 'تشغيل' in sh[0],'share text')
        print(sh[0] if sh else '')
        chk(not errs,'no page errors %s'%errs[:2]); await b.close()
    print('ALL OK' if ok else 'FAILED')
asyncio.run(main())
