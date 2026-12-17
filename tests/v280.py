# v2.80: backup/restore, adhan-in-call flag, remote Shia calendar. Exits 1 on any failure.
import asyncio, json, sys, base64
from playwright.async_api import async_playwright
U='file:///home/claude/quran-app/app/assets/index.html'
MOCK="""window.OP=[];window.SH={n:'',b:'',end:0};window.REM=[];window.ZadApp={setReminders:function(s){REM=JSON.parse(s)},adhanInfo:function(){return '{"bat":true,"fsi":true}'},volInfo:function(){return '{}'},volSet:function(){},
 openSet:function(w){OP.push(w)},shareBegin:function(n){SH.n=n;SH.b=''},shareChunk:function(b){SH.b+=atob(b)},shareEnd:function(){SH.end++;window.onShareFile&&onShareFile(1)}};"""
bad=0
def ok(c,m):
    global bad
    print(('PASS ' if c else 'FAIL ')+m); bad|=(not c)
H=json.load(open('/home/claude/quran-app/updates/hijri.json',encoding='utf8'))
async def page(b,hij=None,init=None,now=None):
    c=await b.new_context(viewport={'width':390,'height':820},timezone_id='Asia/Kuwait'); pg=await c.new_page(); pg.errs=[]
    pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    if now: await pg.clock.install(time=now)
    await pg.add_init_script(MOCK+(init or ''))
    await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
    pg.hits=0
    async def hj(r):
        pg.hits+=1
        if hij is None: await r.abort()
        else: await r.fulfill(status=200,body=json.dumps(hij),headers={'Access-Control-Allow-Origin':'*'})
    await pg.route('**/hijri.json*',hj)
    await pg.goto(U); await pg.wait_for_timeout(400); return pg
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
    pg=await page(b)
    ok(await pg.evaluate("REM.filter(x=>x.kind==='prayer'||x.kind==='adhan').every(x=>x.cq===true)"),'prayer items carry cq')
    await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(300); await pg.click('#callQT'); await pg.wait_for_timeout(200)
    ok(await pg.evaluate("REM.filter(x=>x.kind==='prayer').every(x=>x.cq===false)"),'call toggle off → cq false')
    await pg.evaluate("""()=>{var S=zadTest.S;S.pl['2026-12-1']={f:1,d:1};S.q=S.q||{};S.q.hz={'2:255':1};S.khm=S.khm||{};S.khm.note='مبلغ';S.favs=[{x:1,p:0,n:'دعاء كميل'}];S.myAud={k:{u:'content://old',n:'x'}}}""")
    await pg.evaluate("location.hash='set'"); await pg.wait_for_timeout(300)
    await pg.locator('#bkCard').scroll_into_view_if_needed(); await pg.screenshot(path='/tmp/a/bk.png')
    await pg.click('[data-bk=save]')
    ok(await pg.evaluate("OP.indexOf('bksave')>=0&&/^zad-backup-\\d{4}-\\d\\d-\\d\\d\\.json$/.test(SH.n)"),'save writes json and opens the save screen')
    ok('ما سويت' in await pg.inner_text('#bkSt'),'not marked saved before native confirms')
    await pg.evaluate('onBkSaved(1)'); ok('آخر نسخة محفوظة' in await pg.inner_text('#bkSt'),'marked saved after confirm')
    txt=base64.b64decode(await pg.evaluate('btoa(SH.b)')).decode('utf8'); J=json.loads(txt)
    ok(J['app']=='zad' and J['s']['khm']['note']=='مبلغ' and 'myAud' not in J['s'],'file is valid UTF-8 JSON without device URIs')
    await pg.click('[data-bk=share]'); ok(await pg.evaluate('SH.end')==1,'share opens the share sheet')
    ok(not pg.errs,'no errors %s'%pg.errs)
    # restore on a "new phone"
    n=await page(b); await n.evaluate("zadTest.S.myAud={z:{u:'content://new',n:'y'}}")
    for junk,m in (('xx','garbage'),('{"app":"hassala","v":1,"s":{}}','other app'),(json.dumps({**J,'vc':9999}),'newer version')):
        await n.evaluate('t=>onBkFile(t)',junk); ok(await n.locator('#sheet').count()==0,m+' refused')
    J['s']['favs'][0]['n']='<img src=x onerror=window.PWN=1>دعاء'; J['s']['city']['n']='" onfocus=window.PWN=1 x="'
    await n.evaluate('t=>onBkFile(t)',json.dumps(J)); await n.screenshot(path='/tmp/a/rs.png')
    ok('صلوات مسجّلة: ٢' in await n.inner_text('#sheet'),'summary shown before restoring')
    ok(await n.evaluate("!zadTest.S.q||!zadTest.S.q.hz||!zadTest.S.q.hz['2:255']"),'nothing changed before the confirm')
    await n.click('[data-bk=go]'); await n.wait_for_timeout(900)
    ok(await n.evaluate("zadTest.S.pl['2026-12-1'].d===1&&zadTest.S.q.hz['2:255']===1&&zadTest.S.callQ===0"),'data back after restore')
    ok(await n.evaluate("zadTest.S.myAud.z.u==='content://new'&&!zadTest.S.myAud.k"),"phone's own recordings kept")
    ok(await n.evaluate("localStorage.getItem('zad.rst')===null&&!window.PWN&&zadTest.S.favs[0].n.indexOf('<')<0"),'flag cleared, markup stripped')
    for h in ('bk/nk/1','bk/sj/1','bk/kb/1','kbv/1','home','pray','quran','duas','set','cal','notif'):
        await n.evaluate("h=>{location.hash=h}",h); await n.wait_for_timeout(250)
    ok(not n.errs and not await n.evaluate('!!window.PWN'),'all screens fine after restore %s'%n.errs)
    await n.evaluate("location.hash='bk/sj/1'"); await n.wait_for_timeout(1200); ok(len(await n.inner_text('#v-bk'))>300,'books still open')
    await n.evaluate("location.hash='set'"); await n.wait_for_timeout(300); await n.click('[data-bk=undo]'); await n.click('[data-bk=undo]'); await n.wait_for_timeout(800)
    ok(await n.evaluate("!zadTest.S.pl['2026-12-1']&&!localStorage.getItem('zad.bak')"),'undo brings the previous data back')
    # crash guard
    await n.evaluate("()=>{localStorage.setItem('zad.bak',JSON.stringify({city:{n:'رجوع',lat:29,lng:47}}));localStorage.setItem('zad.rst','2')}"); await n.reload(); await n.wait_for_timeout(500)
    ok(await n.evaluate("zadTest.S.city.n")=='رجوع','crashed restore → previous data back')
    # calendar
    hj=lambda pg,d: pg.evaluate("d=>{var h=zadTest.hijri(new Date(d+'T12:00'));return [h.y,h.m,h.d]}",d)
    h2={'v':1,'months':H['months'][:-1]+[[1448,12,'2027-05-09'],[1449,1,'2027-06-07'],[1449,2,'2027-07-07']]}
    c=await page(b,h2); ok(await hj(c,'2027-05-08')==[1448,12,1],'built-in table first'); await c.wait_for_timeout(3800)
    ok(await hj(c,'2027-05-09')==[1448,12,1] and await hj(c,'2027-06-10')==[1449,1,4],'remote table corrects and extends')
    await c.reload(); await c.wait_for_timeout(400); ok(await hj(c,'2027-06-10')==[1449,1,4],'cached for offline'); hits=c.hits
    await c.wait_for_timeout(3600); ok(c.hits==hits==1,'not fetched again within 12 h')
    for months,m in (([[1449,1,'2027-06-20']],'gap'),('x','not a list'),([[1448,5,'2026-10-20']],'bad month length')):
        x=await page(b,{'v':1,'months':months}); await x.wait_for_timeout(3700)
        ok(await hj(x,'2026-12-17')==[1448,7,7] and await hj(x,'2026-10-13')==[1448,5,1] and not x.errs,m+' → ignored')
    o=await page(b,None,now='2027-06-20T12:00:00+03:00'); await o.evaluate("location.hash='cal'"); await o.clock.run_for(500)
    ok('أم القرى. يتحدث' in await o.inner_text('#v-cal') and not o.errs,'note when outside the table %s'%o.errs)
    ok(H['months'] and await pg.evaluate('m=>!!zadTest.hcMerge(m)',H['months']),'updates/hijri.json is valid')
    await b.close()
asyncio.run(main()); sys.exit(bad)
