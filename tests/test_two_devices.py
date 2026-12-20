import asyncio,json
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[];DB={}
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
SHARED="""(()=>{const iv=setInterval(()=>{if(!window.claude)return;clearInterval(iv);const old=window.claude.use;
 const db={doc:p=>({set:async v=>{await window.__dbSet(p,JSON.stringify(v))},get:async()=>{const r=await window.__dbGet(p);return{exists:!!r,data:()=>r?JSON.parse(r):undefined}}}),
  collection:p=>({get:async()=>{const all=JSON.parse(await window.__dbList(p));return{docs:all.map(([k,v])=>({id:k.split('/').pop(),data:()=>JSON.parse(v)}))}}})};
 window.claude={use:async n=>n==='db'?db:old(n)}},1)})()"""
async def device(b,name):
    ctx=await b.new_context(viewport={'width':1280,'height':800});pg=await ctx.new_page();errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    await pg.expose_function('__dbSet',lambda p,v: DB.__setitem__(p,v))
    await pg.expose_function('__dbGet',lambda p: DB.get(p))
    await pg.expose_function('__dbList',lambda p: json.dumps([[k,v] for k,v in DB.items() if k.startswith(p+'/')]))
    async def route(r):
        u=r.request.url
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        await r.continue_()
    await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script(SHARED);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
    await pg.goto(URL);await pg.wait_for_timeout(3500)
    T=pg.locator;await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2000)
    return pg,errs
async def setfood(pg,v):
    T=pg.locator;await pg.keyboard.press('5');await pg.wait_for_timeout(500)
    if await T('#be-food').count()==0: await T('.btn',has_text='Edit budget').click()
    await T('#be-food').fill(str(v));await T('#be-food').blur();await pg.wait_for_timeout(300)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        A,ea=await device(b,'A');Bp,eb=await device(b,'B')
        # A edits budget (food), B edits a day (deletes first block of day 2) while stale
        await setfood(A,900);await A.wait_for_timeout(2500)
        await Bp.keyboard.press('1');await Bp.wait_for_timeout(400);await Bp.locator('.dch').nth(1).click();await Bp.wait_for_timeout(400)
        n0=await Bp.locator('.dc.on .blk').count();await Bp.locator('.dc.on .blk .bdel').first.click();await Bp.wait_for_timeout(2500)
        doc=json.loads(json.loads(DB[[k for k in DB if k.endswith('trip_p-kyoto')][0]])['json'])
        chk('Both edits survive in the account (A budget + B day edit)',doc['budget']['food']==900 and len(doc['itinerary'][1]['blocks'])==n0-1,f"food={doc['budget']['food']} day2 blocks={len(doc['itinerary'][1]['blocks'])} (was {n0})")
        tb=await Bp.locator('.toast').inner_text();chk('B is told changes were combined','Combined' in tb,tb[:80])
        # A gets B's change on focus/visibility
        await A.evaluate("window.dispatchEvent(new Event('focus'))");await A.wait_for_timeout(1500)
        await A.keyboard.press('1');await A.wait_for_timeout(300);await A.locator('.dch').nth(1).click();await A.wait_for_timeout(400)
        chk('A picks up B\'s change without reloading',await A.locator('.dc.on .blk').count()==n0-1)
        # same field conflict: both edit food
        await setfood(A,1111);await setfood(Bp,2222);await A.wait_for_timeout(3000);await Bp.wait_for_timeout(3000)
        await A.evaluate("window.dispatchEvent(new Event('focus'))");await A.wait_for_timeout(1500)
        doc=json.loads(json.loads(DB[[k for k in DB if k.endswith('trip_p-kyoto')][0]])['json'])
        fa=await A.evaluate("JSON.parse(localStorage.getItem('tos.library')).find(t=>t.id==='p-kyoto').budget.food")
        chk('Same field edited on both: devices end up agreeing',doc['budget']['food'] in (1111,2222) and fa==doc['budget']['food'],f"account={doc['budget']['food']} A={fa}")
        chk('No errors',not ea and not eb,str((ea+eb)[:2]))
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
