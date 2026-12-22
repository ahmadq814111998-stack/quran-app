import asyncio
from playwright.async_api import async_playwright
# v2.96: book's sub-headings (مباحث الكتاب) per chapter + full index in the part-1 list
U='file:///home/claude/quran-app/app/assets/index.html'
async def main():
    res=[]
    def ok(c,n): res.append(c); print(('PASS ' if c else 'FAIL ')+n)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto(U+'#bk/kb'); await pg.wait_for_timeout(2000)
        n=await pg.eval_on_selector_all('#v-bk details.kbToc a.kbTi','e=>e.length'); ok(n==674,'full index rows %d'%n)
        th=await pg.eval_on_selector_all('#v-bk .kbTh','e=>e.map(x=>x.textContent)'); ok(len(th)==26 and 'الشرك بالله' in th[2],'chapter heads %d'%len(th))
        await pg.click('#v-bk details.kbToc summary'); await pg.click('#v-bk .kbTh:has-text("السرقة")'); await pg.wait_for_timeout(900)
        t=await pg.inner_text('#v-bk'); ok('السرقة' in t[:300],'head opens chapter')
        hs=await pg.eval_on_selector_all('#v-bk details.kbToc a.kbTi','e=>e.map(x=>x.href)'); ok(len(hs)==5 and hs[0].endswith('/n363/mode/1up'),'chapter rows/link %s'%hs[:1])
        await pg.goto(U+'#bk/kb/0'); await pg.wait_for_timeout(1200)
        ok('عناوين الباب في الكتاب (١٧)' in await pg.inner_text('#v-bk'),'taqwa toc count')
        ok(not errs,'no errors %s'%errs); await b.close()
    print('ALL OK' if all(res) else 'SOME FAIL')
asyncio.run(main())
