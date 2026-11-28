import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome')
        pg=await b.new_page(viewport={'width':400,'height':860})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("""window.__st={state:'',name:'',notes:'',progress:0,canInstall:false,my:'1.5'};window.__inst=0;
          window.ZadApp={setReminders:function(){},updState:function(){return JSON.stringify(__st)},
            updCheck:function(f){__st.state='checking';setTimeout(function(){__st.state='available';__st.name='1.6';__st.notes='تجربة'},300)},
            updInstall:function(){__inst++;if(!__st.canInstall){__st.canInstall=true;return}__st.state='downloading';var p=0;var t=setInterval(function(){p+=25;__st.progress=p;if(p>=100){clearInterval(t);__st.state='installing'}},150)}}""")
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html'); await pg.wait_for_timeout(3500)
        print('banner:', (await pg.inner_text('#updBanner')).replace('\n',' | '))
        await pg.click('#updBanner [data-updgo]'); await pg.wait_for_timeout(300)  # first: asks permission
        await pg.evaluate("location.hash='more'"); await pg.wait_for_timeout(300)
        await pg.click('#updCard [data-updgo]'); await pg.wait_for_timeout(350)
        print('during:', (await pg.inner_text('#updCard')).replace('\n',' | '))
        await pg.wait_for_timeout(900)
        print('after:', (await pg.inner_text('#updCard')).replace('\n',' | '), 'installs', await pg.evaluate('__inst'))
        print(errs); await b.close()
asyncio.run(main())
