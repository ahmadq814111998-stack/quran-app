import asyncio
from playwright.async_api import async_playwright
# v3.4: prayer-time methods; kw is checked against times published by ShiaPrayersQ8
U='file:///home/claude/quran-app/app/assets/index.html'
PUB=[('2026-12-22',dict(k='05:13',f='05:28',r='06:38',d='11:48',s='16:54',m='17:09',n='23:04')),('2026-12-23',dict(k='05:14',f='05:28',r='06:39',d='11:49',s='16:54',m='17:09',n='23:04')),
 ('2026-06-02',dict(m='18:58',n='22:59')),('2026-02-27',dict(m='18:00',n='23:21')),('2026-07-31',dict(m='18:56',n='23:09')),('2026-04-25',dict(f='04:02',r='05:11')),
 ('2026-03-09',dict(d='12:00')),('2026-04-20',dict(d='11:48')),('2026-02-11',dict(d='12:04')),('2026-03-20',dict(d='11:57')),('2016-10-01',dict(m='17:48',n='22:58'))]
async def main():
    res=[]
    def ok(c,n): res.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        c=await b.new_context(timezone_id='Asia/Kuwait',viewport={'width':400,'height':900});pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.clock.install(time='2026-12-22T19:30:00Z')
        await pg.goto(U+'#pray'); await pg.clock.run_for(2500)
        J="([d,la,ln])=>{var a=d.split('-'),T=zadTest.prayTimes(new Date(+a[0],a[1]-1,+a[2],12),la||29.3759,ln||47.9774),o={};for(var k in T)o[k]=[T[k].getHours()*3600+T[k].getMinutes()*60+T[k].getSeconds(),T[k].toTimeString().slice(0,8)];return o}"
        for d,E in PUB:
            T=await pg.evaluate(J,[d,0,0]);bad=[]
            for k,v in E.items():
                h,m=map(int,v.split(':'));t=h*3600+m*60
                if not t-3<=T[k][0]<=t+(75 if k in 'nf' else 62): bad.append((k,v,T[k][1]))   # printed minute, ±2 s
            ok(not bad,'kw %s %s'%(d,bad or list(E.values())))
        t=await pg.inner_text('#v-pray'); ok('الإمساك / أذان الفجر' in t and '٥:١٣' in t and '٥:٢٨' in t and 'ShiaPrayersQ8' in t,'prayer page')
        await pg.screenshot(path='/tmp/m/pray.png')
        T=await pg.evaluate(J,['2026-12-22',34.6416,50.8746]); ok(T['fj'][0]==T['f'][0],'outside Kuwait: qom')
        await pg.goto(U+'#set'); await pg.clock.run_for(800)
        ok(await pg.input_value('#mthSel')=='kw' and await pg.locator('#imsSel').count()==0,'settings: auto = kw')
        await pg.screenshot(path='/tmp/m/set.png')
        await pg.select_option('#mthSel','teh'); await pg.clock.run_for(500)
        T=await pg.evaluate(J,['2026-12-22',0,0]); ok(T['f'][1][:5]=='05:15' and T['m'][1][:5]=='17:13' and T['k'][1][:5]=='05:05','tehran %s %s'%(T['f'],T['m']))
        await pg.select_option('#mthSel','qom'); await pg.clock.run_for(500)
        T=await pg.evaluate(J,['2026-12-22',0,0]); ok([T[k][1][:5] for k in 'kfdmi']==['05:13','05:23','11:46','17:10','18:00'],'qom unchanged')
        await pg.reload(); await pg.clock.run_for(1500); ok(await pg.input_value('#mthSel')=='qom' and await pg.locator('#imsSel').count()==1,'choice kept')
        ok(not errs,'no errors %s'%errs)
        # scheduled items: adhan at 05:28; night prayer counts from dawn (05:14 tomorrow)
        await pg.evaluate("S=>{var s=JSON.parse(localStorage['zad.v1']);delete s.mth;s.dr=Object.assign({},s.dr,{layl:1});localStorage['zad.v1']=JSON.stringify(s)}",0)
        await pg.add_init_script("window.__rem=[];window.ZadApp=new Proxy({},{get:function(t,k){return k==='then'?undefined:function(){if(k==='setReminders')window.__rem.push(arguments[0]);return ''}}})")
        await pg.goto(U+'#pray'); await pg.reload(); await pg.clock.run_for(3000)
        await pg.evaluate("zadTest.schedule()")
        L=await pg.evaluate("(__rem.length?JSON.parse(__rem[__rem.length-1]):[]).map(x=>[x.id,x.kind,x.title||'',new Date(x.t).toTimeString().slice(0,5),x.text||'',x.pk||''])")
        L=L if isinstance(L,list) else []
        fj=[x for x in L if x[5]=='f' and x[1] in('adhan','prayer')]; ly=[x for x in L if 'صلاة الليل' in x[2]]
        ok(fj and fj[0][3]=='05:29','fajr adhan item %s'%fj[:1]); ok(ly and ly[0][3] in('04:13','04:14'),'night prayer reminder %s'%ly[:1])
        await b.close()
    print('ALL OK' if all(res) else 'SOME FAIL')
asyncio.run(main())
