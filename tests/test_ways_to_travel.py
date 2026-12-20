import asyncio,sys
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js','jspdf.umd.min.js':V+'jspdf/dist/jspdf.umd.min.js'}
W,H=int(sys.argv[1]),int(sys.argv[2]);R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':W,'height':H});errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route); await pg.add_init_script(path=FAKE_CLAUDE)
        await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
        await pg.goto(URL); await pg.wait_for_timeout(3000)
        T=pg.locator
        # make an own trip
        await T('#d-to').fill('Lisbon');await pg.keyboard.press('Escape');await T('.forgeb').click();await pg.wait_for_timeout(1500)
        await T('.ap .btn',has_text='Plan this trip').first.click();await pg.wait_for_timeout(2500)
        # Compare
        await T('.tb [title^="Compare"]').click();await pg.wait_for_timeout(600)
        chk('Compare groups own trips first',(await T('.cgrp .lab').first.inner_text())=='Your trips')
        chk('Own trip preselected',await T('.cgrp').first.locator('.tchip.on').count()==1)
        chk('Delete buttons on compare chips',await T('.cgrp .tcx').count()>=6)
        await T('.cgrp').first.locator('.tcx').first.click();chk('Compare delete confirms',await T('.tchip.askd').count()==1)
        await T('.tchip.askd .btn',has_text='Keep').click()
        await T('.cgrp').nth(1).locator('.tcx').last.click();await T('.tchip.askd .btn.danger').click();await pg.wait_for_timeout(400)
        chk('Deleted sample from compare',await T('.cgrp').nth(1).locator('.tchip').count()==4)
        # switcher: own first, trash visible
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        first=await T('.swl .swi').first.inner_text();chk('Switcher lists own trips first','sample' not in first,first[:40])
        op=await T('.swl .swx').first.evaluate('e=>getComputedStyle(e).opacity');chk('Trash visible without hover',float(op)>=.5,op)
        await pg.keyboard.press('Escape');await T('body').click(position={'x':5,'y':400})
        # Discover chips delete
        await T('.tb [title^="New trip"]').click();await pg.wait_for_timeout(500)
        chk('Discover own trips have delete',await T('.samples .tdel .tcx').count()>=1)
        # open Kyoto, transport tab
        await T('.samples .tchip',has_text='Kyoto').click();await pg.wait_for_timeout(2500)
        await pg.keyboard.press('4');await pg.wait_for_timeout(500)
        tabs=await T('.tabs2').inner_text();chk('Tab renamed Transport','Transport' in tabs)
        nl=await T('.leg2').count();chk('Legs listed (out, moves, home)',nl>=4,str(nl))
        chk('Rome2rio + Maps links per leg',await T('.leg2 a',has_text='Rome2rio').count()==nl and await T('.leg2 a',has_text='Google Maps').count()==nl)
        await T('.ways .btn',has_text='Compare all legs').click();await pg.wait_for_timeout(1500)
        chk('Options per leg',await T('.wo').count()>=nl*2,str(await T('.wo').count()))
        chk('Cheapest + fastest badges',await T('.wtags i.c').count()>=nl and await T('.wtags i.f').count()>=nl)
        pr=[x for x in await pg.evaluate('window.__prompts') if 'route planner' in x][-1];chk('Prompt asks for all modes','train' in pr and 'bus' in pr and 'ferry' in pr and 'out:' in pr and 'home:' in pr)
        # sort fastest
        await T('.wsort button',has_text='Fastest').click();await pg.wait_for_timeout(200)
        firstmode=await T('.leg2').nth(1).locator('.wo .wb b').first.inner_text();chk('Fastest sort puts taxi first','Taxi' in firstmode,firstmode)
        await T('.wsort button',has_text='Cheapest').click();await pg.wait_for_timeout(200)
        firstmode=await T('.leg2').nth(1).locator('.wo .wb b').first.inner_text();chk('Cheapest sort puts bus first','Bus' in firstmode,firstmode)
        tb0=await pg.evaluate("1")
        await T('.leg2').nth(1).locator('.wo .btn',has_text='Add to Day').first.click();await pg.wait_for_timeout(400)
        chk('Add to Day marks chosen',await T('.leg2').nth(1).locator('.wo.on').count()==1)
        chk('Chosen total shown','Chosen so far' in await T('.wsort').inner_text())
        await pg.screenshot(path=f'{OUT}/t12_ways_{W}.png')
        await pg.keyboard.press('1');await pg.wait_for_timeout(400)
        it=await T('.itl').inner_text();chk('Journey placed in itinerary','Bus (Keihan Bus)' in it,'')
        # links
        await pg.keyboard.press('4');await pg.wait_for_timeout(400)
        await T('#ff-from').fill('Boston');await T('#ff-to').fill('Kyoto')
        hrefs=await T('.finder .links a').evaluate_all('es=>es.map(e=>e.href)')
        chk('Flight links use airport codes',any('/bos/kix/' in h for h in hrefs) and any('BOS-KIX' in h for h in hrefs),str(hrefs))
        chk('Google Flights query well-formed',any('flights%20to%20KIX%20from%20BOS' in h for h in hrefs))
        await T('#ff-from').fill('Smallville')
        chk('No broken Skyscanner link for unknown city',await T('.finder .links a',has_text='Skyscanner').count()==0)
        chk('No page errors',not errs,str(errs[:3]))
        print('TOTAL',sum(R),'/',len(R))
        await b.close()
asyncio.run(main())
