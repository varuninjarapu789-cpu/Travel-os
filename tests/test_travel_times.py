import asyncio,json
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
NYC=open(os.path.join(FIXTURES,'sample_trip_bus_timing.json')).read()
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
        await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE)
        await pg.add_init_script("localStorage.setItem('tos.onboarded','true');localStorage.setItem('tos.library',JSON.stringify(["+NYC+"]))")
        await pg.goto(URL);await pg.wait_for_timeout(3000);T=pg.locator
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text='Skylines').locator('button').first.click();await pg.wait_for_timeout(2500)
        await pg.keyboard.press('h');await pg.wait_for_timeout(500);ht=await T('.hc').inner_text()
        line=[l for l in ht.split('\n') if 'too short' in l or 'usually takes' in l]
        chk('Sample NYC trip: Boston to NYC timing is now flagged','Boston' in ht and 'too short' in ht,' | '.join(line)[:220])
        chk('No false alarm on the 80-minute flight home','EWR' not in ' '.join(line) and 'Newark' not in ' '.join(line))
        for k in ['Kyoto in Maple','Cape Town','Patagonia','Iceland','Amalfi']:pass
        await pg.keyboard.press('Escape');print('errors',errs[:2]);await b.close()
        # samples: no false alarms
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':1440,'height':900});await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
        await pg.goto(URL);await pg.wait_for_timeout(3000);T=pg.locator
        fa=[]
        for k in ['Kyoto','Cape Town','Patagonia','Iceland','Amalfi']:
            await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text=k).locator('button').first.click();await pg.wait_for_timeout(1500)
            await pg.keyboard.press('h');await pg.wait_for_timeout(400);ht=await T('.hc').inner_text();await pg.keyboard.press('Escape');await T('body').click(position={'x':300,'y':450})
            fa+= [k+': '+l for l in ht.split('\n') if 'too short' in l]
        chk('Sample trips: timing flags are plausible, not noise',len(fa)<=2,str(fa))
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
