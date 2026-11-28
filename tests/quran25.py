# v2.5: tafsir sheet, khatma planner, offline download sheet (mocked native)
import asyncio,json
from playwright.async_api import async_playwright
MOCK="""window.__dl=[];window.ZadApp={setReminders:function(j){window.__rem=j},askNotif:function(){},
 qDlList:function(r){return JSON.stringify({busy:false,files:{"1":1,"36":83,"18":40},bytes:13500000})},
 qDl:function(r,spec){window.__dl.push([r,spec]);setTimeout(function(){onQDl(18,30,110);onQDl(18,-2,110);onQDl(0,-3,0)},300)},
 qDlDel:function(r,s){window.__dl.push(['del',s])},qDlCancel:function(){}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(MOCK)
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#s/2/3'); await pg.wait_for_timeout(1500)
        await pg.click('#mus .a[data-k="2:3"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-as=taf]'); await pg.wait_for_timeout(1200)
        t=await pg.inner_text('#sheet'); print('tafsir:', t[:200].replace('\n',' '))
        print('me marker', await pg.locator('#tafT .tn.me').count())
        await pg.screenshot(path='/home/claude/zad-work/shots/tafsir.png')
        await pg.click('[data-tf="4"]'); await pg.wait_for_timeout(600)
        print('next:', (await pg.inner_text('#sheet'))[:60].replace('\n',' '))
        await pg.click('#sheet .shx')
        # every surah file loads
        bad=await pg.evaluate("""(async function(){var bad=[];for(var s=1;s<=114;s++){try{await new Promise(function(ok,no){var e=document.createElement('script');e.src='tafsir/'+('00'+s).slice(-3)+'.js';e.onload=ok;e.onerror=no;document.head.appendChild(e)});if(TAF[s].m.length!==QURAN[s-1][2].length)bad.push(s+':len');var miss=TAF[s].m.filter(function(x){return x<0}).length;if(miss)bad.push(s+':miss'+miss)}catch(e){bad.push(s)}}return bad})()""")
        print('tafsir files issues', bad)
        # planner
        await pg.evaluate("location.hash='quran'"); await pg.wait_for_timeout(800)
        await pg.click('[data-plan=open]'); await pg.wait_for_timeout(200)
        print('plan chips', await pg.locator('#sheet .chip').all_inner_texts())
        await pg.click('[data-pd="30"]'); print('info', await pg.inner_text('#pdInfo'))
        await pg.fill('#pdIn','٢٠'); await pg.wait_for_timeout(100); print('info20', await pg.inner_text('#pdInfo'))
        await pg.click('#pdGo'); await pg.wait_for_timeout(500)
        print('plan box', (await pg.inner_text('.plan')).replace('\n',' '))
        g=await pg.evaluate("JSON.parse(localStorage.getItem('zad.v1')).q"); print('goal',g['goal'],'wird',await pg.evaluate("JSON.parse(localStorage.getItem('zad.v1')).dr.wird"))
        await pg.screenshot(path='/home/claude/zad-work/shots/plan.png')
        # download sheet via settings
        await pg.evaluate("location.hash='p/1'"); await pg.wait_for_timeout(800)
        await pg.click('[data-qb=set]'); await pg.wait_for_timeout(200); await pg.click('#qsDl'); await pg.wait_for_timeout(300)
        print('dl sheet:', (await pg.inner_text('#sheet'))[:300].replace('\n',' | '))
        await pg.screenshot(path='/home/claude/zad-work/shots/dl.png')
        await pg.click('[data-dlg=day]'); await pg.wait_for_timeout(800)
        print('dl calls', json.dumps(await pg.evaluate('window.__dl'),ensure_ascii=False)[:200])
        print('errors', errs); await b.close()
asyncio.run(main())
