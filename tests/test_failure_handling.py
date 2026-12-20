import asyncio,sys
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js','jspdf.umd.min.js':V+'jspdf/dist/jspdf.umd.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def page(p,pre=''):
    b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
    pg=await b.new_page(viewport={'width':1440,'height':900});errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    async def route(r):
        u=r.request.url
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        await r.continue_()
    await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true');"+pre)
    await pg.goto(URL);await pg.wait_for_timeout(3000);return b,pg,errs
async def plan(pg,dest='Lisbon'):
    T=pg.locator;await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('#sw-dest').fill(dest);await pg.keyboard.press('Escape')
    if await T('.sw.swt.open').count()==0: await T('.tb .swb').first.click()
    await T('.ntf.compact .btn.gold').click()
async def main():
    async with async_playwright() as p:
        for mode,expect in [('rate','rate-limited'),('garbage','JSON'),('denied','permission'),('junk','')]:
            b,pg,errs=await page(p);T=pg.locator
            await pg.evaluate(f"window.__fail='{mode}'");await plan(pg,'Tokyo');await pg.wait_for_timeout(1800)
            note=await T('.ntf.compact .note').inner_text() if await T('.ntf.compact .note').count() else ''
            busy=await T('.ntf.compact .btn.gold').is_disabled()
            if mode=='junk':
                chk('Plan trip with nonsense AI reply: falls back cleanly',not errs and not busy,(note or 'launched offline starter')[:120])
            else:
                ts=await T('.toast').inner_text()
                chk(f'Plan trip when Claude is {mode}: falls back to an offline starter and says why',await T('.thead').count()==1 and ('offline starter' in ts.lower()),ts[:110])
            # agent + events + inbox on a sample trip
            await pg.keyboard.press('Escape');await T('body').click(position={'x':700,'y':450})
            await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
            if mode!='junk':
                await T('.agh').click();await T('#agent-q').fill('Fix any schedule overlaps');await T('.agf .go').click();await pg.wait_for_timeout(1500)
                lg=await T('.aglog').inner_text();chk(f'Agent when Claude is {mode}: explains, no stuck spinner',('json' not in lg.lower()) and ('try again' in lg.lower() or 'offline' in lg.lower() or 'permission' in lg.lower()) and await T('.msg.typing').count()==0,lg[-110:].replace('\n',' '))
                await T('.agh').click()
                await pg.keyboard.press('3');await pg.wait_for_timeout(1500)
                en=await T('.events').inner_text();chk(f'Events when Claude is {mode}: message shown',('try again' in en.lower() or 'permission' in en.lower()) and 'Searching' not in en,'')
                await pg.keyboard.press('4');await pg.wait_for_timeout(500);await T('.btn',has_text='Booking inbox').click();await T('.inbox .btn',has_text='Use a sample').click();await T('.inbox .btn',has_text='Read with AI').click();await pg.wait_for_timeout(1500)
                ib=await T('.inbox').inner_text();chk(f'Booking inbox when Claude is {mode}: falls back to built-in reader','built-in rules' in ib,ib[-120:].replace('\n',' '))
            chk(f'No crashes ({mode})',not errs,str(errs[:2]));await b.close()
        # hang -> timeout
        b,pg,errs=await page(p,"window.__tosMs=2500;");T=pg.locator
        await pg.evaluate("window.__fail='hang'");await plan(pg,'Tokyo');await pg.wait_for_timeout(5000)
        ts=await T('.toast').inner_text();chk('Claude never answers: stops waiting, explains, gives a starter trip','stopped waiting' in ts.lower() and await T('.thead').count()==1,ts[:120]);await b.close()
        # db offline
        b,pg,errs=await page(p);T=pg.locator
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        await pg.evaluate("window.__dbfail=1");await pg.keyboard.press('5');await pg.wait_for_timeout(500)
        await T('.btn',has_text='Edit budget').click();await T('#be-food').fill('777');await T('#be-food').blur();await pg.wait_for_timeout(2500)
        sc=await T('.syncc').inner_text();chk('Account offline: sync shows a problem',await T('.syncc.error').count()==1 or 'not' in sc.lower() or 'retry' in sc.lower(),sc)
        lib=await pg.evaluate("JSON.parse(localStorage.getItem('tos.library'))");k=[t for t in lib if t['id']=='p-kyoto'][0];chk('Account offline: edit still kept on this device',k['budget']['food']==777)
        await pg.evaluate("window.__dbfail=0");await pg.wait_for_timeout(500);await T('.syncc').click();await pg.wait_for_timeout(2500)
        db=await pg.evaluate("JSON.parse(localStorage.getItem('__mockdb'))");d=[v for kk,v in db.items() if kk.endswith('trip_p-kyoto')]
        import json as J
        chk('Back online: change reaches the account',bool(d) and J.loads(d[0]['json'])['budget']['food']==777)
        sc=await T('.syncc').inner_text();chk('Back online: chip says synced','ynced' in sc,sc)
        chk('No crashes (offline)',not errs,str(errs[:2]));await b.close()
        print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
