# v2.55 📤 انشر زاد بالواتساب: tile in المزيد links to wa.me with the message + APK link
import asyncio, urllib.parse
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':390,'height':820})
        await pg.add_init_script("window.ZadApp={setReminders:function(){}}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        hit=[]
        async def wa(r):
            hit.append(r.request.url); await r.fulfill(status=200,body='ok')
        await pg.route('https://wa.me/**',wa)
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#more'); await pg.wait_for_timeout(500)
        ok=lambda c,m: print(('PASS ' if c else 'FAIL ')+m)
        h=await pg.get_attribute('#waShare','href'); t=urllib.parse.unquote(h.split('text=')[1])
        ok(h.startswith('https://wa.me/?text='),'wa.me link'); ok('تطبيق زاد' in t and 'updates/Zad.apk' in t,'message has name + APK link')
        await pg.screenshot(path='/home/claude/zad-work/shots/more255.png')
        await pg.click('#waShare'); await pg.wait_for_timeout(800)
        ok(hit and hit[0].startswith('https://wa.me/'),'tap opens WhatsApp link')
        ok(not errs,'no errors %s'%errs); await b.close()
asyncio.run(main())
