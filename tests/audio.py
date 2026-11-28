import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2)
        await pg.add_init_script("""window.__p=[];window.__c=[];window.ZadApp={setReminders:function(){},askNotif:function(){},
          qPlay:function(j){__p.push(JSON.parse(j))},qCtl:function(c){__c.push(c);if(c==='stop')setTimeout(function(){onQState('stop')},10)},qState:function(){return '{"on":false}'}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/2'); await pg.wait_for_timeout(1200)
        await pg.click('#mus .a[data-k="2:2"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-as=rng]'); await pg.wait_for_timeout(200)
        await pg.select_option('#rgTo','4'); await pg.select_option('#rgGap','5')
        await pg.click('#rgGo'); await pg.wait_for_timeout(200)
        j=await pg.evaluate('__p[0]'); print({k:j[k] for k in ['s','a','es','ea','rep','rr','gap','rec','recName','sleep']}, len(j['counts']))
        await pg.evaluate('onQAyah(2,3)'); await pg.wait_for_timeout(200)
        print('playing ayah', await pg.evaluate("document.querySelector('#mus .a.play').dataset.k"))
        await pg.screenshot(path='/home/claude/zad-work/shots/audio.png')
        await pg.click('[data-qb=play]'); await pg.click('[data-qb=sleep]'); await pg.click('[data-slp="30"]'); await pg.wait_for_timeout(100)
        print('bar', (await pg.inner_text('#qbar')).replace('\n',' '))
        await pg.click('[data-qb=stop]'); await pg.wait_for_timeout(100)
        print('ctl', await pg.evaluate('__c'), 'bar', (await pg.inner_text('#qbar')).replace('\n',' '))
        print(errs); await b.close()
asyncio.run(main())
