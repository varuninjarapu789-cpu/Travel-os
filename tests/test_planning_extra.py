import asyncio,sys,re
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
        await pg.add_init_script("localStorage.setItem('tos.onboarded','true');localStorage.setItem('tos.units','\"F\"')")
        await pg.goto(URL); await pg.wait_for_timeout(3000)
        T=pg.locator
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        await pg.keyboard.press('2');await pg.wait_for_timeout(500)
        n0=await T('.stay').count()
        # add overlapping stay manually (like adding several finder options in old version)
        await T('.btn',has_text='+ Add stay').click();await T('#ns-name').fill('Hotel Greystone')
        await T('#ns-checkin').fill('2027-11-12');await T('#ns-checkout').fill('2027-11-14');await T('#ns-nightly').fill('250')
        await T('.fgrid .btn.gold').click();await pg.wait_for_timeout(500)
        chk('Overlap badge on stay cards',await T('.clash').count()>=2,str(await T('.clash').count()))
        await pg.keyboard.press('h');await pg.wait_for_timeout(500)
        ht=await T('.hc').inner_text();chk('Trip check flags double hotels','on the same nights' in ht and 'twice' in ht,ht[ht.find('Two'):ht.find('Two')+160].replace('\n',' '))
        await pg.keyboard.press('Escape')
        # Stay finder choose replaces unbooked overlapping
        fb=T('.finder').filter(has_text='Stay')
        await T('.btn',has_text='Find stays').first.click() if await T('.btn',has_text='Find stays').count() else None
        await pg.wait_for_timeout(1500)
        if await T('.fo .btn',has_text='Choose this hotel').count():
            await T('.fo .btn',has_text='Choose this hotel').first.click();await pg.wait_for_timeout(400)
            chip=await T('.fo .chip.e').first.inner_text();chk('Choosing a hotel replaces overlapping ones','Replaced' in chip,chip)
        else: chk('Choosing a hotel replaces overlapping ones',False,'no finder button: '+str(await T('.finder .btn').all_inner_texts()))
        # PDF content
        await T('.tb [title^="Export"]').click();await T('.xm button',has_text='PDF').click();await pg.wait_for_timeout(3000)
        pdf=await pg.evaluate('window.__pdf||""')
        chk('PDF uses °F when set',bool(re.search(r'\d+.F/',pdf)), str(re.findall(r'\d+.F/',pdf)[:2]))
        chk('PDF shows trip type','Round trip' in pdf)
        chk('PDF shows check-in per day','Check in:' in pdf)
        chk('PDF flags not booked','not booked' in pdf)
        chk('No page errors',not errs,str(errs[:3]))
        print('TOTAL',sum(R),'/',len(R))
        await b.close()
asyncio.run(main())
