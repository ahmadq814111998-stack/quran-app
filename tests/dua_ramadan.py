# 2.51: in Ramadan (4 Ramadan 1448 by the Shia calendar) the day-dua list preselects today, keeps the chosen reader, other part-lists (#103) are not day-indexed
import asyncio
from playwright.async_api import async_playwright
import datetime
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/google/chrome/chrome');pg=await b.new_page(timezone_id='Asia/Kuwait')
        await pg.clock.set_fixed_time(datetime.datetime.fromisoformat('2027-02-12T09:00:00.000Z'.replace('Z','+00:00')))
        await pg.add_init_script("window.__qp=[];window.ZadApp={setReminders:function(){},qPlay:function(j){__qp.push(j)},qCtl:function(){},qState:function(){return '{}'},dDl:function(){},dDlList:function(){return '{\"files\":{},\"dir\":\"/d\"}'}}")
        await pg.route('**/version.json*',lambda r:r.fulfill(status=404,body=''))
        await pg.goto('file:///home/claude/quran-app/app/assets/index.html#t/125/0'); await pg.wait_for_timeout(1500)
        a=await pg.evaluate("document.querySelector('#daSel option:checked').textContent");print(('PASS ' if 'اليوم ٤ · هاني' in a else 'FAIL ')+'today preselected: '+a)
        await pg.select_option('#daSel', '34'); await pg.wait_for_timeout(200)
        a=await pg.evaluate("document.querySelector('#daSel option:checked').textContent");print(('PASS ' if 'اليوم ٤ · أمير' in a else 'FAIL ')+'reader kept, day kept: '+a)
        await pg.evaluate("location.hash='t/103/0'"); await pg.wait_for_timeout(800)
        a=await pg.evaluate("document.querySelector('#daSel option:checked').textContent");print(('PASS ' if 'البهاء' in a else 'FAIL ')+'#103 not day-indexed: '+a)
        await b.close()
asyncio.run(main())
