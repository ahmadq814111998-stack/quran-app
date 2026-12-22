import asyncio
from playwright.async_api import async_playwright
# v2.96: search box on the «الذنوب الكبيرة» home: chapters (title/text) + book sub-headings
U='file:///home/claude/quran-app/app/assets/index.html'
async def main():
    res=[]
    def ok(c,n): res.append(c); print(('PASS ' if c else 'FAIL ')+n)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto(U+'#bk/kb'); await pg.wait_for_timeout(2000)
        await pg.fill('#kbQ','الربا'); await pg.wait_for_timeout(700)
        t=await pg.inner_text('#kbRes'); ok('أكل الربا' in t and 'القرض الربوي' in t,'chapters + headings')
        ok(t.index('أكل الربا')<t.index('📑'),'title hit first')
        await pg.fill('#kbQ','الامانه'); await pg.wait_for_timeout(700)
        ok('خيانة الأمانة' in await pg.inner_text('#kbRes'),'hamza/ta normalised')
        await pg.fill('#kbQ','الموعظة لا تؤثر'); await pg.wait_for_timeout(700)
        ok('الموعظة لا تؤثر' in await pg.inner_text('#kbRes') and '/athnobalkbera/' in await pg.get_attribute('#kbRes a.kbTi','href'),'body heading (not in the printed index) found')
        await pg.fill('#kbQ','زززز'); await pg.wait_for_timeout(700)
        ok('ما لقيت' in await pg.inner_text('#kbRes'),'no result')
        await pg.fill('#kbQ','الغيبة'); await pg.wait_for_timeout(700)
        await pg.click('#kbRes .li >> nth=0'); await pg.wait_for_timeout(1000)
        ok('/kb/' in await pg.evaluate('location.hash') and await pg.eval_on_selector_all('#v-bk .bkP.hl','e=>e.length')>0,'opens chapter with highlight')
        await pg.go_back(); await pg.wait_for_timeout(1200)
        ok(await pg.input_value('#kbQ')=='الغيبة' and 'الغيبة' in await pg.inner_text('#kbRes'),'query kept on return')
        ok(not errs,'no errors %s'%errs); await b.close()
    print('ALL OK' if all(res) else 'SOME FAIL')
asyncio.run(main())
