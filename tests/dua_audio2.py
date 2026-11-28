import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page()
        await pg.add_init_script("window.ZadApp={setReminders:function(){},pickDua:function(k){setTimeout(function(){onDuaPicked(k,'my.mp3','content://x/1')},20)}}")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#duas'); await pg.wait_for_timeout(1500)
        await pg.evaluate("1")
        labels=await pg.evaluate("""(function(){var out={};var L=[];MAF.f.forEach(function(f){L.push(f[0])});var D=MAF.day;[].concat(D.daily,D.wd[0],D.wd[1],D.wd[2],D.wd[3],D.wd[4],D.wd[5],D.wd[6],D.night[2],D.night[4]).forEach(function(x){L.push(x[0])});
          Object.keys(D.date).forEach(function(k){D.date[k].forEach(function(x){L.push(x[0])})});
          L.forEach(function(l){var a=zadTest.duaAudio(l);out[l]=a?a.map(function(t){return t[0].split('/').pop()+(t[1]?' ('+t[1]+')':'')}).join(' | '):'—'});return out})()""")
        for k,v in labels.items(): print(('✓ ' if v!='—' else '✗ ')+k,'→',v)
        print(errs); await b.close()
asyncio.run(main())
