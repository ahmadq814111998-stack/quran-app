import asyncio
from playwright.async_api import async_playwright
# v3.5: Quran istikhara shows meaning + reading for each of the 302 possible pages
U='file:///home/claude/quran-app/app/assets/index.html'
async def main():
    res=[]
    def ok(c,n): res.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(viewport={'width':400,'height':1150});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto(U+'#ist'); await pg.wait_for_timeout(1500)
        for i in range(3):
            await pg.click('#istOpen'); await pg.wait_for_timeout(1900)
            ok(await pg.locator('#istMn').count()==1 and await pg.locator('#istV').count()==1,'opened: '+(await pg.inner_text('#istV')))
        bad=[]
        for q in range(1,604,2):
            await pg.evaluate("p=>{zadTest.IST.pg=p;document.querySelector('[data-ist=q]').click()}",q); await pg.wait_for_timeout(15)
            t=await pg.inner_text('#istRes')
            if 'المعنى' not in t or not any(x in t for x in('✅ زينة','🟡 زينة بشرط','⚪ مو واضحة','⛔ مو زينة')): bad.append(q)
        ok(not bad,'all 302 pages %s'%bad[:5])
        for q,w in ((247,'✅ زينة'),(265,'🟡 زينة بشرط'),(305,'⚪ مو واضحة'),(47,'⛔ مو زينة')):
            await pg.evaluate("p=>{zadTest.IST.pg=p;document.querySelector('[data-ist=q]').click()}",q); await pg.wait_for_timeout(150)
            ok(w==(await pg.inner_text('#istV')).strip(),'%d %s'%(q,w))
            if q==265: await pg.screenshot(path='/tmp/m/ist.png',full_page=True)
        ok(not errs,'no errors %s'%errs); await b.close()
    print('ALL OK' if all(res) else 'SOME FAIL')
asyncio.run(main())
