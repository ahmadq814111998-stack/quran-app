# v2.69 «متى تصير قضاء»: card on #pray, live line on home, reminders (skip if prayed via chk/cdk), setting
import asyncio, json
from playwright.async_api import async_playwright
MOCK="""window.__r=[];window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return '{"done":[]}'}};"""
async def main():
    ok=True
    def chk(c,m):
        nonlocal ok; print(('✓ ' if c else '✗ ')+m); ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        for hour,expect in [(14,'العصر'),(6,'الفجر'),(20,'المغرب والعشاء')]:
            ctx=await b.new_context(timezone_id='Asia/Kuwait'); pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.clock.install(time='2026-12-12T%02d:00:00+03:00'%hour)
            await pg.add_init_script(MOCK); await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
            await pg.goto('file:///home/claude/quran-app/app/assets/index.html#home'); await pg.wait_for_timeout(800)
            h=await pg.inner_text('#v-home'); line=[l for l in h.split('\n') if 'قضاء' in l]
            chk(bool(line) and expect.split()[0] in line[0], '%d:00 home line: %s'%(hour,line[:1]))
            if hour==14:
                await pg.goto('file:///home/claude/quran-app/app/assets/index.html#pray'); await pg.wait_for_timeout(500)
                t=await pg.inner_text('#v-pray'); chk('متى تصير الصلاة قضاء' in t and '(الشروق)' in t and '(منتصف الليل)' in t,'pray card')
                await pg.click('[data-pl=d]'); await pg.wait_for_timeout(200); t=await pg.inner_text('#v-pray'); l2=[l for l in t.split('\n') if 'وتصير' in l]
                chk(l2 and 'صلاة العصر' in l2[0],'after ticking Dhuhr only Asr left: %s'%l2[:1])
                r=await pg.evaluate("__r[__r.length-1]"); q=[x for x in r if 7500<=x['id']<7550]
                chk(len(q)>=25,'reminders scheduled: %d'%len(q))
                da=[x for x in q if x['chk']=='d,a'][0]; chk(da['pk']=='' and 'الظهر والعصر' in da['title'] and '٢٠' in da['title'],'pair reminder: '+da['title'])
                f=[x for x in q if x['chk']=='f'][0]; chk(f['pk']=='f' and f['dk']==f['cdk'],'fajr reminder has ✅')
                pl=[x for x in r if x.get('kind')=='pl' and x['id']==7200][0]; chk('d' in pl['v'],'pl item carries the tick')
                await pg.goto('file:///home/claude/quran-app/app/assets/index.html#notif'); await pg.wait_for_timeout(500)
                await pg.select_option('#qzSel','0'); r=await pg.evaluate("__r[__r.length-1]"); chk(not [x for x in r if 7500<=x['id']<7550],'off → no reminders')
            chk(not errs,'no errors %s'%errs[:2]); await ctx.close()
        await b.close()
    print('ALL OK' if ok else 'FAILED')
asyncio.run(main())
