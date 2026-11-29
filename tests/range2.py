import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("""window.__p=[];window.ZadApp={setReminders:function(){},askNotif:function(){},qPlay:function(j){__p.push(JSON.parse(j))},qCtl:function(){},qState:function(){return '{"on":false}'}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/2'); await pg.wait_for_timeout(1200)
        await pg.click('#mus .a[data-k="2:2"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-as=rng]'); await pg.wait_for_timeout(200)
        await pg.click('[data-rq=page]'); print('page end', await pg.input_value('#rgTo'))
        await pg.select_option('#rgFr','10'); await pg.click('[data-rq="5"]'); print('+5', await pg.input_value('#rgTo'))
        await pg.screenshot(path='/home/claude/zad-work/shots/range2.png')
        await pg.select_option('#rgTs','3'); await pg.select_option('#rgTo','20')
        await pg.click('#rgGo'); await pg.wait_for_timeout(200)
        j=await pg.evaluate('__p[__p.length-1]'); print({k:j[k] for k in ['s','a','es','ea','rep','rr','gap']})
        assert (j['s'],j['a'],j['es'],j['ea'],j['rr'])==(2,10,3,20,1)
        print('errs',errs); assert not errs; await b.close()
asyncio.run(main())
