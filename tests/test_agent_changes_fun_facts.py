import asyncio,json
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
        # changes-only agent
        await T('.agh').click();await T('#agent-q').fill('Add a slow morning to every day');await T('.agf .go').click();await pg.wait_for_timeout(1500)
        pr=[x for x in await pg.evaluate('window.__prompts') if 'AI travel agent' in x][-1]
        chk('Agent asked for changed parts only','"changes"' in pr and 'only the days you changed' in pr)
        prop=await T('.prop').inner_text();chk('Changed-days reply becomes a normal proposal','Day 2' in prop and 'Where to stay' not in prop,prop[:140].replace('\n',' | '))
        await T('.propa .btn.gold').click();await pg.wait_for_timeout(400)
        await T('.agh').click();await pg.keyboard.press('1');await pg.wait_for_timeout(300);await T('.dch').nth(1).click();await pg.wait_for_timeout(300)
        d2=await T('.dc.on').inner_text();chk('Day 2 updated, other days intact','10:00' in d2 and await T('.dch').count()==6)
        # facts
        await pg.keyboard.press('3');await pg.wait_for_timeout(1500)
        await T('.facts .btn',has_text='Get fun facts').click();await pg.wait_for_timeout(1500)
        ft=await T('.facts').inner_text();chk('Fun facts shown per place with sources','Kyoto' in ft and 'deer' in ft and await T('.facts a',has_text='Source').count()==2,ft[:160].replace('\n',' | '))
        chk('Unsourced fact dropped when live search is on','No source for this one' not in ft)
        chk('No errors',not errs,str(errs[:2]))
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
