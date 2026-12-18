# v2.81: الميزان beside الصافي in the tafsir sheet (switch chips, remembered in S.q.tk, ayah paragraph highlighted)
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
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#s/112/2'); await pg.wait_for_timeout(1500)
        await pg.click('#mus .a[data-k="112:2"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-as=taf]'); await pg.wait_for_timeout(1000)
        assert await pg.locator('[data-tk=mn].on').count()==1
        print('mn 112:2:', (await pg.inner_text('#tafT'))[:200].replace('\n',' '), '| me', await pg.locator('#tafT .tqMe').count())
        await pg.click('[data-tk=z]'); await pg.wait_for_timeout(1200)
        t=await pg.inner_text('#sheet'); print('mizan:', t[:160].replace('\n',' '))
        assert 'الطباطبائي' in t and await pg.locator('[data-tk=z].on').count()==1
        print('ayah block me', await pg.locator('#tafT .mzA.me').count(), 'para me', await pg.locator('#mzMe').count())
        assert '"tk":"z"' in await pg.evaluate("localStorage.getItem('zad.v1')")
        await pg.screenshot(path='/home/claude/zad-work/shots/mizan.png')
        await pg.click('[data-tf="3"]'); await pg.wait_for_timeout(600)
        assert await pg.locator('[data-tk=z].on').count()==1
        print('next para me', await pg.locator('#mzMe').count())
        r=await pg.evaluate("""(async function(){var bad=[];for(var s=1;s<=114;s++){try{await new Promise(function(ok,no){var e=document.createElement('script');e.src='tafsir_mz/'+('00'+s).slice(-3)+'.js';e.onload=ok;e.onerror=no;document.head.appendChild(e)});var T=TAFZ[s];if(T.m.length!==QURAN[s-1][2].length)bad.push(s+':len'+T.m.length);if(T.m.filter(function(x){return x<0}).length)bad.push(s+':miss')}catch(e){bad.push(s+':'+e)}}return bad})()""")
        print('mizan issues', r); assert not r
        # a long Baqara block: Ayat al-Kursi
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#s/2/255'); await pg.wait_for_timeout(1500)
        await pg.click('#mus .a[data-k="2:255"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-as=taf]'); await pg.wait_for_timeout(1500)
        print('kursi: chips on z', await pg.locator('[data-tk=z].on').count(), 'para me', await pg.locator('#mzMe').count(), 'ayah me', await pg.locator('#tafT .mzA.me').count())
        await pg.wait_for_timeout(300); await pg.screenshot(path='/home/claude/zad-work/shots/mizan_kursi.png')
        # 2.82: every book loads for every surah; Qummi gap → nearest-ayah button
        r=await pg.evaluate("""(async function(){var bad=[];for(var k of ['qm','fr','tb','mj','sd'])for(var s=1;s<=114;s++){try{await new Promise(function(ok,no){var e=document.createElement('script');e.src='tafsir_x/'+k+'/'+('00'+s).slice(-3)+'.js';e.onload=ok;e.onerror=no;document.head.appendChild(e)});var T=TAFX[k][s];if(T.m.length!==QURAN[s-1][2].length)bad.push(k+s+':len')}catch(e){bad.push(k+s)}}return bad})()""")
        print('openiti issues', r); assert not r
        for k in ['mj','tb','qm','fr','sd']:
            await pg.click('[data-tk=%s]'%k); await pg.wait_for_timeout(900)
            t=await pg.inner_text('#tafT'); print(k, len(t), t[:90].replace('\n',' '))
        await pg.screenshot(path='/home/claude/zad-work/shots/sadra.png')
        await pg.click('[data-tk=mj]'); await pg.wait_for_timeout(700)
        await pg.screenshot(path='/home/claude/zad-work/shots/majma.png')
        await pg.click('[data-tk=mn]'); await pg.wait_for_timeout(800)
        print('mn kursi sections', await pg.locator('#tafT .tsH').all_inner_texts(), 'me', await pg.locator('#tafT .tqMe').count())
        await pg.wait_for_timeout(200); await pg.screenshot(path='/home/claude/zad-work/shots/mn.png')
        await pg.click('[data-tk=mj]'); await pg.wait_for_timeout(800)
        print('mj folded', await pg.locator('#tafT details summary').all_inner_texts())
        r=await pg.evaluate("""(function(){var n=0,miss=[];for(var s=1;s<=114;s++){var T=TAFX.mj[s];for(var a=0;a<T.m.length;a++){var b=T.b[T.m[a]]||'';if(!/(^|[\\s.:])المعنى\\s*:/.test(b)){n++;if(miss.length<5)miss.push(s+':'+(a+1))}}}return [n,miss]})()""")
        print('mj ayat without المعنى', r)
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
