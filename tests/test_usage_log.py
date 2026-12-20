import asyncio
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e: errs.append(str(e)))
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
        await pg.goto(URL);await pg.wait_for_timeout(3000);T=pg.locator
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        await T('.agh').click();await T('#agent-q').fill('Keep hotels under $250/night');await T('.agf .go').click();await pg.wait_for_timeout(1500);await T('.agh').click()
        await pg.keyboard.press('3');await pg.wait_for_timeout(1500);await pg.keyboard.press('4');await pg.wait_for_timeout(400);await T('.ways .btn',has_text='Compare all legs').click();await pg.wait_for_timeout(1500)
        await T('body').click(position={'x':300,'y':450});await pg.keyboard.press('q');await pg.wait_for_timeout(800)
        print('view qual?',await T('.qual').count())
        chk('Usage panel shows',await T('.usage').count()==1)
        txt=await T('.usage').inner_text();chk('Usage lists features and per-trip totals','Agent' in txt and 'Ways to travel' in txt and 'Kyoto in Maple Season' in txt,txt[:300].replace('\n',' | '))
        await T('.qrun .btn',has_text='Quick run').click();await pg.wait_for_selector('.qstats',timeout=60000);await pg.wait_for_timeout(500)
        await T('body').click(position={'x':300,'y':450});await pg.keyboard.press('q');await pg.wait_for_timeout(300);await pg.keyboard.press('q');await pg.wait_for_timeout(800)
        txt=await T('.usage').inner_text();chk('Scorecard calls kept separate','Quality scorecard runs' in txt)
        await T('.usage .btn',has_text='Export log').click();await pg.wait_for_timeout(600)
        sv=await pg.evaluate('window.__saved');chk('Usage CSV export',any('ai-usage' in x for x in sv),str(sv))
        await pg.screenshot(path=OUT+'/t16_usage.png',full_page=False)
        chk('No errors',not errs,str(errs[:2]))
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
