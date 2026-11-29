import asyncio
from playwright.async_api import async_playwright
CASES=[ # target, heard, expected statuses (1 ok, 2 err)
 ("قال ربك للملائكة","قيل ربك للملائكة",[2,1,1]),
 ("ذلك الكتاب لا ريب فيه","ذلك الكتاب ريب فيه",[1,1,2,1,1]),
 ("في قلوبهم مرض","قلوبهم مرض",[2,1,1]),
 ("يؤمنون بالغيب ويقيمون الصلوة","يؤمنون بالغيب ويقيمون الصلاة",[1,1,1,1]),
 ("الذين يؤمنون بالغيب","الذين يؤمنو بالغيب",None),
]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome'); pg=await b.new_page()
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(600)
        bad=0
        for t,h,exp in CASES:
            r=await pg.evaluate('([t,h])=>__zadAlign(t.split(" "),h.split(" ")).st',[t,h])
            ok= exp is None or r==exp; bad+= not ok; print(t,'|',h,'→',r,'✓' if ok else '✗ expected '+str(exp))
        await b.close(); assert not bad
asyncio.run(main())
