import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860},device_scale_factor=2,timezone_id='Asia/Kuwait')
        await pg.add_init_script("""localStorage.setItem('zad.v1',JSON.stringify({notif:{f:1,d:1,a:0,m:1,i:0}}));window.__r=[];window.__a=[];
          window.ZadApp={setReminders:function(s){__r.push(JSON.parse(s))},askNotif:function(){},adhanInfo:function(){return '{"n":"","f":"","playing":false}'},
          pickAdhan:function(k){__a.push('pick'+k);setTimeout(function(){onAdhanPicked(k,'adhan-najaf.mp3')},50)},adhanTest:function(k){__a.push('test'+k)},adhanStop:function(){__a.push('stop')},adhanClear:function(){},openBattery:function(){__a.push('bat')}}""")
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(800)
        r=await pg.evaluate('__r[__r.length-1]')
        from collections import Counter
        print('migrated', await pg.evaluate('JSON.stringify(zadTest.S.notif)'), 'reminders', len(r), Counter(x['kind'] for x in r))
        print([ (x.get('title',''),x.get('go')) for x in r if x['kind']=='note'][:8])
        await pg.evaluate("location.hash='notif'"); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/home/claude/zad-work/shots/notif.png',full_page=True)
        await pg.click('[data-nm="a:2"]'); await pg.click('[data-dr="ashura"]'); await pg.wait_for_timeout(100)
        await pg.click('[data-ap="n"]'); await pg.wait_for_timeout(200); await pg.click('[data-at="f"]'); await pg.click('#batB')
        r=await pg.evaluate('__r[__r.length-1]')
        print('after', await pg.evaluate('JSON.stringify(zadTest.S.notif)'), len(r), [x for x in r if 'عاشوراء' in x.get('title','')][:1], await pg.evaluate('__a'))
        # deep links
        await pg.evaluate("location.hash='fav/دعاء كميل'"); await pg.wait_for_timeout(900)
        print('deeplink', await pg.evaluate('location.hash'), await pg.inner_text('#v-text .ttl'))
        await pg.evaluate("location.hash='wk/5'"); await pg.wait_for_timeout(700); print('wk', await pg.inner_text('#v-text .ttl'))
        await pg.evaluate("location.hash='dayall'"); await pg.wait_for_timeout(700); print('dayall', await pg.evaluate('location.hash'), await pg.locator('#v-duas .daychip').count())
        print(errs); await b.close()
asyncio.run(main())
