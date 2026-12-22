import asyncio, json
from playwright.async_api import async_playwright
# v2.92: 4 new chapters (part-1 order) — saved chapter numbers from ≤2.91 must move by title
U='file:///home/claude/quran-app/app/assets/index.html'
async def main():
    res=[]
    def ok(c,n): res.append(c); print(('PASS ' if c else 'FAIL ')+n)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        for case in ('lib','link'):
            pg=await b.new_page(viewport={'width':400,'height':860});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
            old={'bk':{'kb':17,'last':{'r':'bk/kb/17','n':'الذنوب الكبيرة، عقوق الوالدين'},'marks':[{'r':'bk/kb/35','n':'الذنوب الكبيرة، الغيبة','t':1},{'r':'bk/nk/3','n':'خطبة','t':2}]}}
            await pg.add_init_script("if(!sessionStorage.z){sessionStorage.z=1;localStorage.setItem('zad.v1',%s)}"%json.dumps(json.dumps(old)))
            await pg.goto(U+('#lib' if case=='lib' else '#bk/kb/17')); await pg.wait_for_timeout(2500)
            S=await pg.evaluate("zadTest.S.bk")
            if case=='lib':
                ok(S.get('kbV')==2 and S['kb']==19 and S['last']['r']=='bk/kb/19' and S['marks'][0]['r']=='bk/kb/39' and S['marks'][1]['r']=='bk/nk/3','migrated '+json.dumps(S,ensure_ascii=False)[:160])
                await pg.click('#v-lib .li:has-text("الغيبة")'); await pg.wait_for_timeout(900)
                ok('الغيبة' in await pg.inner_text('#v-bk'),'bookmark opens the right chapter')
            else:
                t=await pg.inner_text('#v-bk')
                ok(await pg.evaluate("location.hash")=='#bk/kb/19' and 'عقوق الوالدين' in t[:400],'old link opens the right chapter')
            ok(not errs,'no errors %s'%errs); await pg.close()
        # fresh user: nothing to migrate, new numbers used directly
        pg=await b.new_page(); await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto(U+'#bk/kb/0'); await pg.wait_for_timeout(2000)
        ok('التقوى' in (await pg.inner_text('#v-bk'))[:400],'fresh: chapter 0 = التقوى')
        h=await pg.get_attribute('.kbPgA','href'); ok(h and h.endswith('/athnobalkbera/volume1/page/n22/mode/1up'),'book page link (taqwa leaf 22): %s'%h)
        await pg.goto(U+'#bk/kb'); await pg.wait_for_timeout(1500)
        hs=await pg.eval_on_selector_all('#v-bk a.kbPgA','e=>e.map(x=>x.href)'); ok(len(hs)==1 and hs[0].endswith('/n0/mode/1up'),'whole-book link')
        ok('ص٣٨٧' in (await pg.inner_text('#v-bk')).replace(' ',''),'page numbers in the list')
        await b.close()
    print('ALL OK' if all(res) else 'SOME FAIL')
asyncio.run(main())
