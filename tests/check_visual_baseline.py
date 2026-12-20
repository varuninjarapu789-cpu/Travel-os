import asyncio,sys,os
from playwright.async_api import async_playwright
from PIL import Image,ImageChops
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
MODE=sys.argv[1]  # save | compare
OUT=BASELINE if MODE=='save' else os.path.join(OUT,'visual_now')
os.makedirs(OUT,exist_ok=True)
CLIP={'x':792,'y':54,'width':648,'height':650}  # trip panel only (globe animates)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':1440,'height':900})
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
        await pg.add_style_tag if False else None
        await pg.goto(URL);await pg.wait_for_timeout(3000);T=pg.locator
        await pg.add_style_tag(content='*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}.toast{display:none!important}.cdn,.roll{visibility:hidden!important}')
        shots=[]
        async def s(n,clip=CLIP):await pg.wait_for_timeout(600);await pg.screenshot(path=f'{OUT}/{n}.png',clip=clip);shots.append(n)
        await s('01-discover')
        await T('.tb .swb').first.click();await s('02-trip-menu',{'x':400,'y':0,'width':600,'height':700});await pg.keyboard.press('Escape');await T('body').click(position={'x':1100,'y':880})
        await T('.tb .swb').first.click();await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        for k,n in [('1','03-itinerary'),('2','04-stays'),('3','05-gems-events'),('4','06-transport'),('5','07-budget-visa')]:
            await pg.keyboard.press(k);await pg.wait_for_timeout(1200);await s(n)
        await pg.keyboard.press('h');await s('08-trip-check',{'x':360,'y':40,'width':720,'height':820});await pg.keyboard.press('Escape')
        await T('body').click(position={'x':300,'y':450});await pg.keyboard.press('c');await s('09-compare')
        await T('.tb [aria-label="Settings"]').click();await s('10-settings',{'x':360,'y':0,'width':720,'height':900})
        await b.close()
    if MODE=='compare':
        bad=[]
        for n in shots:
            a=Image.open(f'{BASELINE}/{n}.png').convert('RGB');c=Image.open(f'{OUT}/{n}.png').convert('RGB')
            if a.size!=c.size: bad.append((n,'size changed'));continue
            d=ImageChops.difference(a,c).convert('L').point(lambda v:255 if v>40 else 0);pct=sum(d.histogram()[255:])/(a.size[0]*a.size[1])*100
            print(f'{n}: {pct:.2f}% of pixels changed'+('  <-- CHECK' if pct>1.5 else ''))
    else: print('saved',len(shots),'baseline shots')
asyncio.run(main())
