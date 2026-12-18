# v2.88: 📝 word meanings (Raghib) from the ayah sheet + ✍️ notes (S.q.nt), mushaf marker, Quran tab list
import asyncio
from playwright.async_api import async_playwright
MOCK="window.ZadApp={setReminders:function(j){},askNotif:function(){}}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK)
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#s/2/255'); await pg.wait_for_timeout(1500)
        await pg.click('#mus .a[data-k="2:255"] .w[data-i="9"]'); await pg.wait_for_timeout(1500)   # سِنَةٌ
        t=await pg.inner_text('#wmL'); print('word line:', t); assert 'سِنَةٌ' in t and 'الغفلة' in t
        await pg.screenshot(path='/home/claude/zad-work/shots/wm_line.png')
        await pg.click('#wmL'); await pg.wait_for_timeout(800)
        print('sheet:', (await pg.inner_text('#sheet'))[:160].replace('\n',' '))
        assert await pg.locator('.wmB.on').inner_text()=='سِنَةٌ'
        await pg.click('.wmB[data-wm="6"]'); await pg.wait_for_timeout(400)   # ٱلْقَيُّومُ
        print('qayyum head', await pg.locator('.wmH').inner_text())
        await pg.screenshot(path='/home/claude/zad-work/shots/wm_sheet.png')
        await pg.click('#sheet .shx')
        # notes
        await pg.click('#mus .a[data-k="2:255"]'); await pg.wait_for_timeout(300)
        await pg.click('[data-as=nt]'); await pg.wait_for_timeout(300)
        await pg.fill('#ntT','الله حيّ قيّوم — ما يغفل عني لحظة <b>'); await pg.click('#ntS'); await pg.wait_for_timeout(500)
        st=await pg.evaluate("JSON.parse(localStorage.getItem('zad.v1')).q.nt"); print('saved', st); assert '<b>' in st['2:255']['t']
        print('marker', await pg.locator('.ntm[data-ntk="2:255"]').count())
        await pg.click('.ntm[data-ntk="2:255"]'); await pg.wait_for_timeout(300)
        assert 'قيّوم' in await pg.input_value('#ntT')
        await pg.click('#ntTaf'); await pg.wait_for_timeout(1500)
        assert await pg.locator('[data-tk=mn].on').count()==1
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#quran'); await pg.wait_for_timeout(1200)
        await pg.click('[data-qt=nt]'); await pg.wait_for_timeout(400)
        print('list:', (await pg.inner_text('.ntL'))[:120].replace('\n',' '))
        await pg.screenshot(path='/home/claude/zad-work/shots/nt_list.png')
        await pg.click('[data-ntopen="2:255"]'); await pg.wait_for_timeout(300)
        await pg.click('#ntD'); await pg.click('#ntD'); await pg.wait_for_timeout(400)
        print('after delete', await pg.evaluate("JSON.parse(localStorage.getItem('zad.v1')).q.nt"))
        # data sanity: every ayah has the right number of word ids
        r=await pg.evaluate("""(async function(){await new Promise(function(ok){var e=document.createElement('script');e.src='w_roots.js';e.onload=ok;document.head.appendChild(e)});var bad=[];for(var s=1;s<=114;s++)for(var a=1;a<=QURAN[s-1][2].length;a++){if(WR[s-1][a-1].split(',').length!==QURAN[s-1][2][a-1].split(' ').filter(Boolean).length)bad.push(s+':'+a)}return bad})()""")
        print('word-count mismatches', r); assert not r
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
