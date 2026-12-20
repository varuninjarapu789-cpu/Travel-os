import asyncio
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def page(p,extra=''):
    b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
    pg=await b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e: errs.append(str(e)))
    async def route(r):
        u=r.request.url
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        await r.continue_()
    await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE)
    if extra: await pg.add_init_script(extra)
    await pg.goto(URL);await pg.wait_for_timeout(3000)
    return b,pg,errs
async def main():
    async with async_playwright() as p:
        b,pg,errs=await page(p,"localStorage.setItem('tos.onboarded','true')");T=pg.locator
        chk('Discover opens with Flexible dates',await T('.dseg button.on',has_text='Flexible').count()==1 and await T('#d-date').count()==0)
        r2=await T('.crow.r2').inner_text();chk('Flexible shows Month and Length only',('Month' in r2) and ('Length' in r2) and ('Leave' not in r2),r2.replace('\n',' | ')[:120])
        await T('.dseg button',has_text='Exact dates').click();await pg.wait_for_timeout(200)
        d=await T('#d-date').input_value();e=await T('#d-end').input_value()
        chk('Exact dates prefilled from the month and length',bool(d) and bool(e),d+' → '+e)
        chk('Length pill hidden; day count shown',await T('.pill',has_text='Length').count()==0 and 'days' in await T('.dlen').inner_text(),await T('.dlen').inner_text())
        await T('#d-date').fill('2027-05-10');await T('#d-end').fill('2027-05-16');await pg.wait_for_timeout(150)
        chk('Day count follows the dates',await T('.dlen').inner_text()=='7 days' or '6 days'==await T('.dlen').inner_text(),await T('.dlen').inner_text())
        await T('.dseg button',has_text='Flexible').click();await pg.wait_for_timeout(150)
        chk('Back to Flexible clears exact dates',await T('#d-date').count()==0)
        await T('#d-to').fill('Lisbon');await pg.keyboard.press('Escape');await T('.forgeb').click();await pg.wait_for_timeout(1500)
        pr=(await pg.evaluate('window.__prompts'))[-1];chk('Flexible search sends the month',' in ' in pr and 'starting' not in pr.split('flying from')[1][:80])
        fam=await pg.evaluate("getComputedStyle(document.body).fontFamily");chk('Body text uses the readable sans',fam.startswith('"Instrument Sans"'),fam[:40])
        chk('No errors',not errs,str(errs[:2]));await b.close()
        # gate guide
        b,pg,errs=await page(p,"window.__noUser=true");T=pg.locator
        g=await T('.gate').inner_text();chk('Signed-out: guide shows first','1 of 4' in g and 'Plan from a short form' in g)
        for _ in range(3): await T('.gate .guide .btn.gold').click();await pg.wait_for_timeout(120)
        chk('Guide last step leads to sign-in',await T('.gate .guide .btn.gold').inner_text()=='How to sign in')
        await T('.gate .guide .btn.gold').click();await pg.wait_for_timeout(200)
        g=await T('.gate').inner_text();chk('Then the sign-in steps','Sign in to Claude' in g and 'free plan works' in g)
        await T('.gate .btn',has_text='How Travel OS works').click();await pg.wait_for_timeout(150);chk('Guide can be reopened',await T('.gate .guide').count()==1)
        await pg.reload();await pg.wait_for_timeout(2500);chk('Guide not forced again after a reload',await T('.gate .guide').count()==0)
        chk('No errors (gate)',not errs,str(errs[:2]));await b.close()
        # settings: reopen guide
        b,pg,errs=await page(p,"localStorage.setItem('tos.onboarded','true')");T=pg.locator
        await T('.tb button[aria-label*=ettings], .tb button[title*=ettings]').first.click();await pg.wait_for_timeout(300)
        await T('.ghelp').click();await pg.wait_for_timeout(200);chk('Settings has How Travel OS works',await T('.modal .guide').count()==1)
        for _ in range(3): await T('.guide .btn.gold').click();await pg.wait_for_timeout(100)
        await T('.guide .btn.gold').click();await pg.wait_for_timeout(200);chk('Guide returns to settings',await T('#ob-home').count()==1)
        chk('No errors (settings)',not errs,str(errs[:2]));await b.close()
        print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
