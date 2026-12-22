import asyncio
from playwright.async_api import async_playwright
# v3.3: book links have two sources (archive.org default, NYU) with their own page numbers
U='file:///home/claude/quran-app/app/assets/index.html'
async def main():
    res=[]
    def ok(c,n): res.append(c); print(('PASS ' if c else 'FAIL ')+n)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto(U+'#bk/kb'); await pg.wait_for_timeout(2000)
        R=await pg.eval_on_selector_all('#v-bk details.kbToc a.kbTi','e=>e.map(x=>[x.innerText||x.textContent,+x.href.match(/page\\/n(\\d+)\\//)[1]])')
        ok(len(R)==674 and all(0<r[1]<407 for r in R),'674 archive links')
        def lf(t): return [r[1] for r in R if t in r[0]]
        ok(lf('لا يزوج شارب الخمر')==[250] and lf('معنى الكبيرة والصغيرة')==[43] and lf('يحرم السارق من الرزق')==[395],'headings read on the page images')
        await pg.fill('#kbQ','يزوج شارب'); await pg.wait_for_timeout(900)
        h=await pg.get_attribute('#kbRes a.kbTi','href'); ok('/n250/' in h and '٢٥١' in await pg.inner_text('#kbRes'),'search link + printed page')
        await pg.goto(U+'#bk/kb/0'); await pg.wait_for_timeout(1200)
        ok('ص٢٣' in await pg.inner_text('.kbPgA'),'chapter page number')
        await pg.screenshot(path='/tmp/m/ch.png')
        await pg.click('[data-kbsrc]'); await pg.wait_for_timeout(700)
        h=await pg.get_attribute('.kbPgA','href'); ok(h.endswith('/princeton_aco002911/26') and 'ص٦' in await pg.inner_text('.kbPgA'),'switch to NYU '+h)
        await pg.reload(); await pg.wait_for_timeout(1500)
        ok('nyu' in await pg.get_attribute('.kbPgA','href'),'choice is kept')
        await pg.goto(U+'#bk/kb'); await pg.wait_for_timeout(1200); await pg.click('[data-kbsrc]'); await pg.wait_for_timeout(700)
        ok('archive.org' in await pg.get_attribute('.kbPgA','href'),'back to archive from the list')
        await pg.screenshot(path='/tmp/m/home.png')
        ok(not errs,'no errors %s'%errs); await b.close()
    print('ALL OK' if all(res) else 'SOME FAIL')
asyncio.run(main())
