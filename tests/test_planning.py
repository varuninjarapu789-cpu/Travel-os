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
        # Discover form fields
        chk('Discover starts flexible (month + length)',await T('#d-end').count()==0 and await T('.dseg button.on',has_text='Flexible').count()==1)
        await T('.dseg button',has_text='Exact dates').click();await pg.wait_for_timeout(200)
        chk('Discover has To date',await T('#d-end').count()==1)
        await T('#d-date').fill('2027-05-10');await pg.wait_for_timeout(200)
        chk('To date auto-fills',(await T('#d-end').input_value())!='',await T('#d-end').input_value())
        await T('#d-end').fill('2027-05-14');await pg.wait_for_timeout(200)
        chk('Length pill hidden with exact dates',await T('.pill',has_text='Length').count()==0)
        await T('.pill',has_text='Trip').locator('button').first.click();await T('.pill.open .menu button',has_text='One way').click()
        await T('.pill',has_text='Budget').locator('button').first.click();await T('.pill.open .menu button',has_text='Custom').click()
        await T('#d-amt').fill('2800')
        await T('#d-to').fill('Lisbon');await pg.keyboard.press('Escape');await T('.forgeb').click();await pg.wait_for_timeout(1500)
        pr=(await pg.evaluate('window.__prompts'))[-1]
        chk('Explore prompt has dates, one way, custom budget','ending 2027-05-14' in pr and 'one way' in pr and '$2,800' in pr,pr[200:420])
        await T('.ap .btn',has_text='Plan this trip').first.click();await pg.wait_for_timeout(2000)
        pr=[x for x in await pg.evaluate('window.__prompts') if 'trip builder' in x][-1]
        chk('Builder gets one-way + 5 days + budget','One-way trip' in pr and 'exactly 5 days' in pr and '$2,800' in pr)
        chk('Builder has one-hotel-per-base rule','one stay per base city' in pr)
        hdr=await T('.thead p').inner_text();chk('Header shows trip type','One way' in hdr,hdr)
        # switcher form: end date, round trip
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        chk('Switcher form has To date + Trip + Budget',await T('#sw-end').count()==1 and await T('#sw-type').count()==1 and await T('#sw-budget').count()==1)
        await T('#sw-budget').select_option('Custom amount…');chk('Custom budget box',await T('#sw-amt').count()==1)
        nt=await T('.ntf.compact .note').inner_text();chk('Round trip note','round trip' in nt and 'journey home' in nt,nt)
        # delete a sample
        n0=await T('.swl .swi').count()
        await T('.swi',has_text='Amalfi').hover();await T('.swi',has_text='Amalfi').locator('.swx').click()
        chk('Delete asks to confirm',await T('.swdel').count()==1)
        await T('.swdel .btn',has_text='Keep').click();chk('Keep cancels',await T('.swl .swi').count()==n0)
        await T('.swi',has_text='Amalfi').hover();await T('.swi',has_text='Amalfi').locator('.swx').click();await T('.swdel .btn.danger').click();await pg.wait_for_timeout(500)
        chk('Deleted from list',await T('.swl .swi',has_text='Amalfi').count()==0 and await T('.swl .swi').count()==n0-1)
        chk('Restore button appears',await T('.swm .btn',has_text='Restore sample').count()==1)
        # delete custom active trip
        await T('.swi:has(button.on)').hover();await T('.swi:has(button.on) .swx').click();await T('.swdel .btn.danger').click();await pg.wait_for_timeout(600)
        chk('Deleting active trip returns to Discover',await T('.disc').count()==1)
        await pg.wait_for_timeout(2200)
        db=await pg.evaluate("JSON.parse(localStorage.getItem('__mockdb')||'{}')")
        kinds={k:v.get('kind') for k,v in db.items()}
        chk('Tombstone written to account',any(v=='deleted' for v in kinds.values()),str(kinds))
        await pg.reload();await pg.wait_for_timeout(3500)
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        chk('Deleted trips stay deleted after reload',await T('.swl .swi',has_text='Amalfi').count()==0 and await T('.swl .swi',has_text='Tokyo, 6').count()==0)
        await T('.swm .btn',has_text='Restore sample').click();await pg.wait_for_timeout(400)
        chk('Restore brings samples back',await T('.swl .swi',has_text='Amalfi').count()==1)
        await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        # stays text
        txt=await T('.itl').inner_text();chk('Itinerary shows Check in / Same hotel','Check in:' in txt and 'Same hotel' in txt)
        chk('Last day: head home','head home' in txt)
        # hotel hop health
        await pg.evaluate("1")
        # Events
        await pg.keyboard.press('3');await pg.wait_for_timeout(1800)
        chk('Events section',await T('.events').count()==1)
        chk('Events listed by day',await T('.evi').count()>=3 and await T('.evday').count()>=3,str(await T('.evi').count()))
        pr=[x for x in await pg.evaluate('window.__prompts') if 'events finder' in x][-1];chk('Events prompt has dates + categories','Concerts' in pr and '2027-11-12' in pr)
        await T('.evi .btn',has_text='Add to Day').first.click();await pg.wait_for_timeout(300)
        chk('Event added to day',await T('.evi .chip.e').count()==1,await T('.evi .chip.e').first.inner_text())
        await T('.evf button',has_text='Sports').click();chk('Category filter',await T('.evi').count()==1)
        await pg.screenshot(path=f'{OUT}/t11_events_{W}.png')
        await pg.keyboard.press('1');await pg.wait_for_timeout(400)
        await T('.dch').nth(1).click();await pg.wait_for_timeout(400)
        chk('Concert on Day 2 at 19:00','19:00' in await T('.dc.on').inner_text() and 'Symphony' in await T('.dc.on').inner_text())
        # Budget edit
        await pg.keyboard.press('5');await pg.wait_for_timeout(600)
        await T('.btn',has_text='Edit budget').click();await T('#be-cap').select_option('custom');await T('#be-custom').fill('6200');await T('#be-custom').press('Enter');await pg.wait_for_timeout(300)
        chk('Custom ceiling applied','6,200' in await T('.mod.wide .lede').first.inner_text(),await T('.mod.wide .lede').first.inner_text())
        await T('#be-cap').select_option('5000');await pg.wait_for_timeout(300);chk('Preset ceiling applied','5,000' in await T('.mod.wide .lede').first.inner_text())
        await T('#be-food').fill('900');await T('#be-food').blur();await pg.wait_for_timeout(300)
        chk('Category edit applied',(await T('#be-food').input_value())=='900' and 'estimated $' in await T('.thead p').inner_text() if await T('.thead p').count() else (await T('#be-food').input_value())=='900',await T('#be-food').input_value())
        await pg.wait_for_timeout(1200);lib=await pg.evaluate("JSON.parse(localStorage.getItem('tos.library'))");k=[t for t in lib if t['id']=='p-kyoto'][0];chk('Food saved as 900',k['budget']['food']==900,str(k['budget']))
        await pg.screenshot(path=f'{OUT}/t11_budget_{W}.png')
        # Fare finder one way
        await pg.keyboard.press('4');await pg.wait_for_timeout(500)
        await T('#ff-type').select_option('oneway');chk('One way hides Return',await T('#ff-ret').count()==0)
        # hotel hop check
        await pg.evaluate("""()=>{}""")
        chk('No page errors',not errs,str(errs[:3]))
        print('TOTAL',sum(R),'/',len(R))
        await b.close()
asyncio.run(main())
