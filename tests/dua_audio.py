import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2)
        await pg.add_init_script("""window.__p=[];window.__c=[];window.__st={on:false};window.ZadApp={setReminders:function(){},askNotif:function(){},
          qPlay:function(j){var o=JSON.parse(j);__p.push(o);__st={on:true,single:!!o.url,paused:false,pos:30000,dur:600000}},qCtl:function(c){__c.push(c);if(c==='stop'){__st={on:false};setTimeout(function(){onQState('stop')},10)}if(c==='toggle')__st.paused=!__st.paused},qState:function(){return JSON.stringify(__st)}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#duas'); await pg.wait_for_timeout(1200)
        await pg.click('[data-dt=fav]'); await pg.wait_for_timeout(200)
        found=[]
        for name in ['دعاء كميل','دعاء التوسل','زيارة عاشوراء','دعاء العهد','زيارة آل يس','حديث الكساء','دعاء الندبة','دعاء الافتتاح','الزيارة الجامعة الكبيرة','زيارة الأربعين','دعاء السمات','زيارة أمين الله']:
            await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(250); await pg.click('[data-dt=fav]'); await pg.wait_for_timeout(150)
            await pg.click(f'#v-duas .li:has-text("{name}")'); await pg.wait_for_timeout(450)
            vis=await pg.is_visible('#daBar'); found.append((name, (await pg.inner_text('#daBar')).replace('\n',' ') if vis else '—'))
        for f in found: print(f)
        await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(250); await pg.click('[data-dt=fav]'); await pg.click('#v-duas .li:has-text("دعاء التوسل")'); await pg.wait_for_timeout(500)
        await pg.click('[data-da="p0"]'); await pg.wait_for_timeout(1300)
        print('played', await pg.evaluate('__p[__p.length-1]'), (await pg.inner_text('#daBar')).replace('\n',' '))
        await pg.screenshot(path='/home/claude/zad-work/shots/dua_audio.png')
        await pg.click('[data-da="tog"]'); await pg.click('[data-da="fwd"]'); await pg.click('[data-da="stop"]'); await pg.wait_for_timeout(200)
        print('ctl', await pg.evaluate('__c'), (await pg.inner_text('#daBar')).replace('\n',' '))
        print(errs); await b.close()
asyncio.run(main())
