# v2.6: tajweed colours, ayah of the day, ayah image, hifz review
import asyncio,json,base64
from playwright.async_api import async_playwright
MOCK="window.__img=[];window.ZadApp={setReminders:function(){},askNotif:function(){},shareImage:function(b,t){window.__img.push([b.length,t,b.slice(0,20)])}}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK)
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#home'); await pg.wait_for_timeout(2500)
        print('aod:', (await pg.inner_text('#aod'))[:120].replace('\n',' | '))
        await pg.click('[data-aod=img]'); await pg.wait_for_timeout(1500)
        print('img shared', await pg.evaluate('window.__img'))
        # tajweed on
        await pg.evaluate("location.hash='p/3'"); await pg.wait_for_timeout(1000)
        await pg.click('[data-qb=set]'); await pg.click('#qsTj'); await pg.wait_for_timeout(1500); await pg.click('#sheet .shx')
        await pg.wait_for_timeout(500)
        cnt=await pg.evaluate("['g','m','o','n','q'].map(function(c){return c+':'+document.querySelectorAll('#mus .tj-'+c).length})")
        print('tajweed spans', cnt, 'legend', await pg.locator('.tjl').count())
        # word text unchanged
        same=await pg.evaluate("Array.from(document.querySelectorAll('#mus .a')).every(function(a){var k=a.dataset.k.split(':');return a.textContent===QURAN[k[0]-1][2][k[1]-1]})")
        print('text intact', same)
        await pg.screenshot(path='/home/claude/zad-work/shots/tajweed.png')
        # hide mode makes tajweed transparent
        await pg.click('[data-qb=hide]'); await pg.wait_for_timeout(200)
        col=await pg.evaluate("getComputedStyle(document.querySelector('#mus .tj-n')).color"); print('hidden colour', col)
        await pg.click('[data-qb=hide]')
        # full-quran tajweed render sanity: every page renders text intact
        bad=await pg.evaluate("""(function(){var bad=[];for(var s=1;s<=114;s++){for(var a=1;a<=QURAN[s-1][2].length;a++){var w=__tjWords(s,a);if(!w)continue;var d=document.createElement('div');d.innerHTML=w.join(' ');if(d.textContent!==QURAN[s-1][2][a-1])bad.push(s+':'+a)}}return bad.slice(0,5).concat([bad.length])})()""")
        print('tajweed text mismatches', bad)
        # ayah sheet image tile
        await pg.click('#mus .a[data-k="2:6"]'); await pg.click('[data-as=img]'); await pg.wait_for_timeout(1200)
        print('img2', (await pg.evaluate('window.__img'))[-1][1][:40])
        # hifz review
        await pg.evaluate("(function(){var st=JSON.parse(localStorage.getItem('zad.v1'));})()")
        await pg.click('#mus .a[data-k="2:6"]'); await pg.click('[data-as=hz]'); await pg.wait_for_timeout(300)
        print('rvbar', await pg.locator('.rvbar').count())
        await pg.click('[data-rvg="1"]'); await pg.wait_for_timeout(300)
        print('rvbar after', await pg.locator('.rvbar').count(), await pg.evaluate("JSON.stringify(JSON.parse(localStorage.getItem('zad.v1')).q.rv)"))
        await pg.evaluate("location.hash='qt/hifz'"); await pg.wait_for_timeout(800)
        print('hifz card', (await pg.inner_text('#v-quran .card:has-text("مراجعة المحفوظ")')).replace('\n',' '))
        # make it due: move time back
        await pg.evaluate("(function(){var st=JSON.parse(localStorage.getItem('zad.v1'));})()")
        print('errors', errs); await b.close()
asyncio.run(main())
