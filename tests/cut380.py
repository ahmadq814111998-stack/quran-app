import asyncio, datetime, os
from playwright.async_api import async_playwright
# v3.8: hair & nails days (#cut). Table months: 1 Rajab 1448 = 11 Dec 2026, 1 Shaaban = 10 Jan 2027
U='file:///home/claude/quran-app/app/assets/index.html'
INIT="""if(!localStorage.getItem('zad.v1'))localStorage.setItem('zad.v1','{}');window.__r=[];window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return '{}'},openBattery:function(){},adhanStop:function(){}}"""
async def main():
    os.makedirs('/tmp/m',exist_ok=True);res=[]
    def ok(c,n): res.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},timezone_id='Asia/Kuwait');errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-26T16:23:00+03:00'))
        await pg.add_init_script(INIT)
        await pg.route('https://**',lambda r:r.fulfill(status=404,body=''))
        await pg.goto(U); await pg.clock.run_for(1500)
        t=await pg.inner_text('#v-home'); ok('قص الشعر والأظافر اليوم' in t,'home card')
        await pg.locator('#v-home [data-href="cut"]').scroll_into_view_if_needed(); await pg.screenshot(path='/tmp/m/cuthome.png')
        await pg.click('#v-home [data-href="cut"]'); await pg.clock.run_for(500)
        t=await pg.inner_text('#v-cut'); f=t.split('أقرب')[0]
        ok('السبت ١٦ رجب' in f and 'حزن' in f and 'مو زين' in f and 'وفي نقل ثاني العكس' in f and 'فيه قولين' in f,'today = Sat 16 Rajab')
        rows=await pg.locator('#v-cut .card:nth-child(2) .li').all_inner_texts()
        ok([r.split()[0] for r in rows]==['١٨','١٩','٢٠','٢١','٢٣','٢٤','٢٥','٢٦'],'next good days %s'%[r.split()[0] for r in rows])
        star=[r.split()[0] for r in rows if '⭐' in r]; ok(star==['٢١'],'star = Thu 21 Rajab %s'%star)   # Thu 31 Dec; Fri 22 is disliked
        ok(await pg.locator('#cutCal .d').count()==30 and await pg.locator('#cutCal .cg').count()==15 and await pg.locator('#cutCal .cb').count()==8 and await pg.locator('#cutCal .cm').count()==7,'grid 15/8/7')
        await pg.screenshot(path='/tmp/m/cut.png',full_page=True)
        await pg.click('#cutCal [data-cd="21"]'); d=await pg.inner_text('#cutDet'); ok('٢٢ رجب' in d and 'الجمعة' in d and 'فقر' in d,'tap day')
        await pg.click('[data-cmv="1"]'); c=await pg.inner_text('#cutCal'); ok('شعبان' in c and await pg.locator('#cutDet').count()==0,'next month')
        await pg.click('[data-cmv="-1"]'); await pg.click('[data-cmv="-1"]'); ok('جمادى الآخرة' in await pg.inner_text('#cutCal'),'prev month')
        J="__r[__r.length-1].filter(x=>x.id>=7600&&x.id<7700)"
        ok(await pg.evaluate(J)==[],'reminder off by default')
        await pg.click('#cutRem'); r=await pg.evaluate(J)
        ok(len(r)==1 and r[0]['t']==1798722000000 and 'اليوم زين' in r[0]['text'] and 'الجمعة مو زين' in r[0]['text'] and r[0]['go']=='cut','reminder Thu 31 Dec 16:00')
        await pg.reload(); await pg.clock.run_for(1500); ok(len(await pg.evaluate(J))==1,'reminder kept after restart')
        await pg.evaluate("location.hash='cut'"); await pg.clock.run_for(300)
        ids=await pg.evaluate("__r[__r.length-1].map(x=>x.id)"); ok(len(ids)==len(set(ids)),'unique ids')
        await pg.evaluate("location.hash='cal'"); await pg.clock.run_for(300); await pg.click('#v-cal [data-href="cut"]'); await pg.clock.run_for(300)
        ok('رجب' in await pg.inner_text('#cutCal'),'from calendar, back on this month')
        await pg.evaluate("location.hash='more'"); await pg.clock.run_for(300); await pg.screenshot(path='/tmp/m/cutmore.png')
        ok(await pg.evaluate("document.documentElement.scrollWidth<=innerWidth"),'no overflow'); ok(not errs,'errors %s'%errs)
        await b.close()
    assert all(res)
asyncio.run(main())
