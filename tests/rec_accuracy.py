# v2.10: recogniser output in normal (imla'i) spelling must match Uthmani text; real mistakes still caught
import asyncio,json,sys
from playwright.async_api import async_playwright
CASES=[ # (page, s, a, recognised text, expected errors)
 (2,2,3,'الذين يؤمنون بالغيب ويقيمون الصلاة ومما رزقناهم ينفقون',0),
 (4,2,21,'يا أيها الناس اعبدوا ربكم الذي خلقكم والذين من قبلكم لعلكم تتقون',0),
 (6,2,34,'وإذ قلنا للملائكة اسجدوا لآدم فسجدوا إلا إبليس أبى واستكبر وكان من الكافرين',0),
 (60,3,81,'وإذ أخذ الله ميثاق النبيين لما آتيتكم من كتاب وحكمة',0),
 (60,3,83,'أفغير دين الله يبغون وله أسلم من في السماوات والأرض طوعا وكرها وإليه يرجعون',0),
 (60,3,84,'قل آمنا بالله وما أنزل علينا وما أنزل على إبراهيم وإسماعيل وإسحاق ويعقوب والأسباط',0),
 (2,2,3,'الذين يؤمنون بالغيب ويقيمون الزكاة ومما رزقناهم ينفقون',1),
 (60,3,85,'ومن يبتغ غير الإسلام دينا فلن يقبل منه وهو في الآخرة من الظالمين',1),
]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860})
        await pg.add_init_script("window.__q=[];window.ZadApp={setReminders:function(){},askNotif:function(){},recStop:function(){},recStart:function(){var t=__q.shift();setTimeout(function(){onSpeechReady();if(t!==undefined)onSpeech(t)},20)}}")
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#p/1'); await pg.wait_for_timeout(1000)
        good=0
        for page,s,a,txt,exp in CASES:
            await pg.evaluate(f"location.hash='s/{s}/{a}'"); await pg.wait_for_timeout(900)
            await pg.evaluate(f"__q=[{json.dumps(txt,ensure_ascii=False)}]")
            await pg.click(f'#mus .a[data-k="{s}:{a}"]'); await pg.click('[data-as=rec]'); await pg.wait_for_timeout(500)
            ok=await pg.locator(f'#mus .a[data-k="{s}:{a}"] .w.ok').count(); er=await pg.locator(f'#mus .a[data-k="{s}:{a}"] .w.er').count()
            bad=await pg.evaluate(f"Array.from(document.querySelectorAll('#mus .a[data-k=\"{s}:{a}\"] .w.er')).map(function(e){{return e.textContent}})")
            print(f'{s}:{a} ok={ok} err={er} expected_err={exp}', bad, '✓' if er==exp else '✗'); good+= er==exp
            await pg.click('[data-qb=rec]'); await pg.wait_for_timeout(200)
            if await pg.locator('#sheet').count(): await pg.click('#sheet .shx')
        print('PASS',good,'/',len(CASES)); await b.close()
asyncio.run(main())
