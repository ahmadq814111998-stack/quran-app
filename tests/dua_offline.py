# v2.41 dua recordings offline: sheet, reciter choice, download/progress/size callbacks, local playback
import asyncio, json
from playwright.async_api import async_playwright
MOCK = """
window.__dl=[];window.__sz=[];window.__del=[];window.__qp=[];window.__files={};
window.ZadApp={setReminders:function(){},qPlay:function(j){__qp.push(j)},qCtl:function(){},qState:function(){return '{"on":true,"single":true,"pos":0,"dur":1000}'},askNotif:function(){},
 dDl:function(j){__dl.push(j);__busy=true},dDlSize:function(j){__sz.push(j)},dDlCancel:function(){},dDlDel:function(f){__del.push(f);if(f==='*')__files={};else delete __files[f]},
 dDlList:function(){var b=0;for(var k in __files)b+=__files[k];return JSON.stringify({busy:!!window.__busy,dir:'/data/user/0/com.zad.app/files/d',files:__files,bytes:b})}};
"""
async def main():
    ok = True
    def chk(c, m):
        nonlocal ok
        print(('✓ ' if c else '✗ ') + m); ok = ok and c
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/google/chrome/chrome'); pg = await b.new_page()
        await pg.add_init_script(MOCK)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/version.json*', lambda r: r.fulfill(status=404, body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#duas'); await pg.wait_for_timeout(1500)
        chk(await pg.locator('#ddlB').count() == 1, 'button on duas page')
        await pg.click('#ddlB'); await pg.wait_for_timeout(200)
        chk(await pg.locator('#sheet [data-ddr]').count() == 4, 'reciter chips')
        sz = await pg.evaluate('__sz.length'); chk(sz == 1, 'size request sent')
        n_all = await pg.evaluate('JSON.parse(__sz[0]).length'); print('  size items', n_all)
        # reciter AQ: kumayl only abdulhay
        await pg.click('#sheet [data-ddr="عبد الحي آل قمبر"]'); await pg.wait_for_timeout(100)
        k = await pg.evaluate("zadTest.ddlItems(function(k){return k==='دعاء كميل'}).map(function(x){return x.p})")
        chk(k == ['kumayl_abdulhay.mp3'], 'AQ → one Kumayl track ' + str(k))
        await pg.click('#sheet [data-ddr="all"]'); await pg.wait_for_timeout(100)
        k = await pg.evaluate("zadTest.ddlItems(function(k){return k==='دعاء كميل'}).length"); chk(k == 7, 'all → 7 Kumayl tracks')
        await pg.click('#sheet [data-ddr="first"]'); await pg.wait_for_timeout(100)
        # sizes arrive
        await pg.evaluate("var o={};JSON.parse(__sz[0]).forEach(function(x){o[x[0]]=10485760});onDDlSz(JSON.stringify(o))"); await pg.wait_for_timeout(100)
        txt = await pg.inner_text('#sheet'); chk('تقريباً' not in txt and 'ميغا' in txt, 'exact sizes shown')
        # download all
        await pg.click('#sheet [data-ddg="all"]'); await pg.wait_for_timeout(300)
        items = await pg.evaluate('JSON.parse(__dl[0])')
        fs = [x[0] for x in items]; chk(len(fs) == len(set(fs)) and len(fs) > 50, 'download all: %d unique files' % len(fs))
        chk(all(f.startswith('d') and f.endswith('.mp3') and len(f) == 13 for f in fs), 'file names safe')
        chk(any('kumayl_abdulhay.mp3' in x[1] for x in items) and not any('1_Kumayl' in x[1] for x in items), 'first reciter picked')
        await pg.evaluate("onDDl(1,3,%d,5242880,104857600,%s)" % (len(fs), json.dumps(fs[3]))); await pg.wait_for_timeout(100)
        st = await pg.inner_text('#ddlSt'); chk('٥٪' in st and '(٤/' in st, 'progress text: ' + st)
        chk(await pg.locator('#ddlBar').count() == 1, 'progress bar')
        kf = await pg.evaluate("zadTest.dFile('kumayl_abdulhay.mp3')")
        await pg.evaluate("__files[%s]=20000000;onDDl(2,1,5,0,0,%s);__busy=false;onDDl(-3,0,0,0,0,'')" % (json.dumps(kf), json.dumps(kf))); await pg.wait_for_timeout(200)
        chk('خلص' in await pg.inner_text('#ddlSt'), 'finished message')
        chk('كميل' in await pg.text_content('#sheet details'), 'downloaded list has Kumayl')
        # play Kumayl from the reader → local file
        await pg.click('#sheet .shx')
        await pg.evaluate("location.hash=('t/'+MAF.f.filter(function(f){return /كميل/.test(f[0])})[0].slice(2,4).join('/')+'/'+encodeURIComponent('دعاء كميل'))"); await pg.wait_for_timeout(800)
        bar = await pg.inner_text('#daBar'); chk('✅' in bar, 'reader shows downloaded ✅: ' + bar.replace('\n', ' '))
        await pg.click('#daBar [data-da="p0"]'); await pg.wait_for_timeout(200)
        url = await pg.evaluate('JSON.parse(__qp[__qp.length-1]).url'); chk(url == 'file:///data/user/0/com.zad.app/files/d/' + kf, 'plays local file ' + url)
        await pg.click('#daBar [data-da="stop"]'); await pg.wait_for_timeout(100)
        # a dua not downloaded → ⬇️ downloads one item
        await pg.evaluate("location.hash=('t/'+MAF.f.filter(function(f){return /التوسل/.test(f[0])})[0].slice(2,4).join('/')+'/'+encodeURIComponent('دعاء التوسل'))"); await pg.wait_for_timeout(800)
        n0 = await pg.evaluate('__dl.length')
        await pg.click('#daBar [data-da="dl"]'); await pg.wait_for_timeout(100)
        one = await pg.evaluate('JSON.parse(__dl[__dl.length-1])'); chk(await pg.evaluate('__dl.length') == n0 + 1 and len(one) == 1 and 'Tawassul_abather' in one[0][1], 'per-dua download ' + str(one))
        # delete
        await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(600); await pg.click('#ddlB'); await pg.wait_for_timeout(100)
        await pg.click('#sheet details summary'); await pg.click('#sheet [data-ddd]'); await pg.wait_for_timeout(100)
        chk(await pg.evaluate('__del[0]') == kf, 'delete one')
        # v2.42 many reciters → select
        await pg.evaluate("location.hash=('t/'+MAF.f.filter(function(f){return /كميل/.test(f[0])})[0].slice(2,4).join('/')+'/'+encodeURIComponent('دعاء كميل'))"); await pg.wait_for_timeout(800)
        n = await pg.locator('#daSel option').count(); chk(n >= 7, 'Kumayl reciter select %d options' % n)
        await pg.select_option('#daSel', '2'); await pg.wait_for_timeout(100)
        await pg.click('#daBar [data-da^="p"]'); await pg.wait_for_timeout(200)
        url = await pg.evaluate('JSON.parse(__qp[__qp.length-1]).url'); chk('media.imamali.net/voice_download.php?p=13343&id=839' in url, 'plays picked reciter ' + url)
        art = await pg.evaluate('JSON.parse(__qp[__qp.length-1]).artist'); chk('معلّة' in art, 'artist ' + art)
        await pg.click('#daBar [data-da="stop"]')
        k = await pg.evaluate("zadTest.duaAudio('المناجاة الأولى: مناجاة التائبين')[0][0]"); chk('13416' in k, 'munajat tائبين mapped')
        k = await pg.evaluate("zadTest.duaAudio('زيارة السجاد والباقر والصادق (ع)')[0][0]"); chk('13407' in k, 'Tuesday ziyara mapped')
        k = await pg.evaluate("zadTest.duaAudio('دعاء الجوشن الصغير')[0][0]"); chk('rafed' in k, 'jawshan saghir mapped')
        k = await pg.evaluate("zadTest.duaAudio('دعوات الأيام').length"); chk(k == 60, 'Ramadan day duas 60 parts (2 reciters)')
        k = await pg.evaluate("zadTest.ddlItems(function(k){return k==='ادعيه ايام شهر رمضان'}).length"); chk(k == 30, 'download all 30 days in first mode')
        bad = await pg.evaluate("zadTest.DAUD.reduce(function(n,d){return n+d[1].filter(function(t){return typeof t[0]!=='string'||typeof t[1]!=='string'||(t[2]!==undefined&&t[2]!==0)}).length},0)")
        chk(bad == 0, 'every DAUD track is [url, reciter(, 0, reciter)] — bad %d' % bad)
        await pg.evaluate("location.hash='t/68/0'"); await pg.wait_for_timeout(800)
        n = await pg.locator('#daSel option').count(); chk(n == 3, 'index-based #68 (Faraj, generic title) shows 3 reciters: %d' % n)
        k = await pg.evaluate("zadTest.duaAudio('(سورة يَّس)')[0][0]"); chk('/afs/036.mp3' in k, 'surah Yasin → mp3quran')
        # review fixes (2.51): no size-request loop, cancel message, picker stores the path
        await pg.evaluate("location.hash='duas'"); await pg.wait_for_timeout(500)
        n0 = await pg.evaluate('__sz.length'); await pg.click('#ddlB'); await pg.wait_for_timeout(150)
        await pg.evaluate("onDDlSz('{}')"); await pg.wait_for_timeout(150); await pg.evaluate("onDDlSz('{}')"); await pg.wait_for_timeout(150)
        chk(await pg.evaluate('__sz.length') <= n0 + 1, 'sizes asked at most once per file (no loop): %d→%d' % (n0, await pg.evaluate('__sz.length')))
        await pg.evaluate("window.__busy=true;onDDl(1,0,3,10,100,'x');onDDl(-4,0,0,0,0,'');window.__busy=false;onDDl(-3,0,0,0,0,'')"); await pg.wait_for_timeout(200)
        t = await pg.inner_text('#ddlSt'); chk('توقف' in t and 'خلص' not in t, 'cancel → no success message: ' + t)
        await pg.click('#sheet .shx')
        await pg.evaluate("location.hash=('t/'+MAF.f.filter(function(f){return /كميل/.test(f[0])})[0].slice(2,4).join('/')+'/'+encodeURIComponent('دعاء كميل'))"); await pg.wait_for_timeout(800)
        await pg.select_option('#daSel', '3'); await pg.wait_for_timeout(100)
        v = await pg.evaluate("Object.values(zadTest.S.daPick||{}).filter(function(x){return typeof x==='string'}).length"); chk(v >= 1, 'daPick stores the track path')
        chk(await pg.evaluate("document.querySelector('#daSel').value") == '3', 'picked reader stays selected')
        chk(not errs, 'no page errors ' + str(errs))
        await b.close()
    print('ALL OK' if ok else 'FAILED')
asyncio.run(main())
