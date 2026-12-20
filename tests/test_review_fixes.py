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
        await pg.route('**/*',route); await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.guided','1')")
        await pg.add_init_script("if(!sessionStorage.getItem('seeded')){localStorage.setItem('tos.onboarded','true');localStorage.setItem('tos.units','\"F\"');sessionStorage.setItem('seeded','1')}")
        await pg.goto(URL); await pg.wait_for_timeout(3500)
        T=pg.locator
        chk('Globe renders',await pg.evaluate("document.querySelector('.left canvas').width>300"))
        chk('No agent bar on Discover',await T('.agent').count()==0)
        # budget fit
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        await T('#sw-dest').fill('Tokyo');await pg.keyboard.press('Escape')
        await T('.tb .swb').first.click() if await T('.sw.swt.open').count()==0 else None
        await T('#sw-budget').select_option('Custom amount…');await T('#sw-amt').fill('2000');await T('.ntf.compact .btn.gold').click();await pg.wait_for_timeout(3500)
        pr=await pg.evaluate('window.__prompts');chk('Over-budget draft triggers a fit pass',any('Bring the whole trip' in x for x in pr))
        chk('Builder told to add up costs',any('add up flights' in x for x in pr if 'trip builder' in x))
        chk('Builder told to avoid filler words',any('avoid filler words' in x for x in pr if 'trip builder' in x))
        hdr=await T('.thead p').inner_text();chk('Header reads as a sentence, no dot list',' · ' not in hdr and 'Curated' not in hdr,hdr)
        # agent question
        await T('.agh').click();await T('#agent-q').fill('Which day is best for a sunset dinner? Just tell me.');await T('.agf .go').click();await pg.wait_for_timeout(1500)
        lg=await T('.aglog').inner_text();chk('Agent answers a question without errors','clearest evening' in lg and await T('.prop').count()==0,lg[-120:].replace('\n',' '))
        await T('.agh').click()
        # undo delete
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        await T('.swi:has(button.on) .swx').click();await T('.swdel .btn.danger').click();await pg.wait_for_timeout(500)
        chk('Delete offers Undo',await T('.toast .btn',has_text='Undo').count()==1)
        await T('.toast .btn',has_text='Undo').click();await pg.wait_for_timeout(500)
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        chk('Undo restores trip',await T('.swl .swi',has_text='Tokyo').count()>=1)
        await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        # °F in outlook
        await pg.wait_for_timeout(1200);dt=await T('.wxt').first.inner_text() if await T('.wxt').count() else ''
        chk('Day outlook uses °F setting','°F' in dt,dt)
        # events unified
        await pg.keyboard.press('3');await pg.wait_for_timeout(1500)
        cats=await T('.evk').all_inner_texts();chk('Events list includes day-outlook listings','Local listing' in cats and 'Concerts' in cats,str(cats[:6]))
        await pg.keyboard.press('1');await pg.wait_for_timeout(400)
        # Fare Finder airport + date checks via injected flights
        await pg.evaluate("""()=>{}""")
        await pg.keyboard.press('4');await pg.wait_for_timeout(600)
        to=await T('#ff-to').input_value();chk('Fare Finder uses an airport code',to=='KIX',to)
        pr=[x for x in await pg.evaluate('window.__prompts') if 'airline fares' in x] 
        await T('.finder .btn',has_text='Find fares').click();await pg.wait_for_timeout(1200)
        pr=[x for x in await pg.evaluate('window.__prompts') if 'cheapest current economy' in x][-1];chk('Fare search is flights only','never trains' in pr)
        # health: add a flight outside dates
        await T('.btn',has_text='+ Add flight').click() if await T('.btn',has_text='+ Add flight').count() else None
        if await T('#nf-from').count():
            await T('#nf-from').fill('BOS');await T('#nf-to').fill('KIX');await T('#nf-dep').fill('2027-12-20T10:00');await T('.fgrid .btn.gold').click();await pg.wait_for_timeout(400)
        await pg.keyboard.press('h');await pg.wait_for_timeout(500);ht=await T('.hc').inner_text()
        chk('Trip check flags bookings outside dates','outside your trip dates' in ht)
        await pg.keyboard.press('Escape')
        # wipe all data
        await T('.tb [aria-label="Settings"]').click();await pg.wait_for_timeout(400)
        await T('.lnkb',has_text='Delete all my data').click();chk('Wipe asks to confirm',await T('.wipeq').count()==1)
        await T('.wipeq .btn.danger').click();await pg.wait_for_timeout(4000)
        chk('After wipe: onboarding shows again',await T('#ob-home').count()==1)
        ls=await pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('tos.')&&k!=='tos.deleted')");chk('After wipe: local data cleared',len(ls)<=2,str(ls))
        db=await pg.evaluate("JSON.parse(localStorage.getItem('__mockdb')||'{}')");kinds=[v.get('kind') for v in db.values()]
        st=[v for v in db.values() if v.get('kind')=='settings'];chk('After wipe: account copies cleared (only fresh defaults left)',all(k in ('deleted','restored','cleared','settings') for k in kinds) and not any((x.get('trav') or {}).get('pexp') or (x.get('trav') or {}).get('prefs') for x in st) and not any(v.get('kind')=='trip' for v in db.values()),str(kinds))
        chk('No page errors',not errs,str(errs[:3]))
        print('TOTAL',sum(R),'/',len(R))
        await b.close()
asyncio.run(main())
