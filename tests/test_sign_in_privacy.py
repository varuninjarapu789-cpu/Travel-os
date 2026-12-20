import asyncio
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def run(p,pre,mock=True):
    b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
    pg=await b.new_page(viewport={'width':1440,'height':900});errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    async def route(r):
        u=r.request.url
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        await r.continue_()
    await pg.route('**/*',route)
    await pg.add_init_script(pre+";localStorage.setItem('tos.onboarded','true')")
    if mock: await pg.add_init_script(path=FAKE_CLAUDE)
    await pg.goto(URL);await pg.wait_for_timeout(3500)
    return b,pg,errs
async def main():
    async with async_playwright() as p:
        b,pg,e=await run(p,'');T=pg.locator
        chk('Owner: app opens',await T('.app2').count()==1)
        chk('Owner: Quality button',await T('.tb [title^="AI quality"]').count()==1)
        await b.close()
        b,pg,e=await run(p,'window.__notOwner=1');T=pg.locator
        chk('Invited viewer: app opens',await T('.app2').count()==1)
        chk('Invited viewer: no Quality button',await T('.tb [title^="AI quality"]').count()==0)
        await pg.keyboard.press('q');await pg.wait_for_timeout(400);chk('Invited viewer: Q key does nothing',await T('.qual').count()==0)
        await b.close()
        b,pg,e=await run(p,'window.__noUser=1');T=pg.locator
        chk('Not signed in: gate shown, app hidden',await T('.gate').count()==1 and await T('.app2[inert]').count()==1,(await T('.gate').inner_text())[:80].replace('\n',' '))
        await pg.screenshot(path=OUT+'/t13_gate.png')
        await b.close()
        b,pg,e=await run(p,'',mock=False);T=pg.locator
        chk('No Claude at all: gate shown',await T('.gate').count()==1 and await T('.app2[inert]').count()==1)
        chk('No errors',not e,str(e[:2]))
        await b.close()
        print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
