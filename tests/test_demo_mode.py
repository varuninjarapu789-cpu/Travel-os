import asyncio
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def page(p,url,init=''):
    b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
    pg=await b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e: errs.append(str(e)))
    calls=[]
    async def route(r):
        u=r.request.url
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        if any(h in u for h in ['generativelanguage','api.openai.com','api.anthropic.com']):calls.append(u);return await r.abort()
        await r.continue_()
    await pg.route('**/*',route)
    if init:await pg.add_init_script(init)
    await pg.goto(url);await pg.wait_for_timeout(3500);return b,pg,errs,calls
async def main():
    async with async_playwright() as p:
        b,pg,errs,calls=await page(p,BASE_URL+'standalone.html?demo=1');T=pg.locator
        chk('Demo opens on the sample trip',await T('.dch, .dc').count()>0 and 'KYOTO' in (await T('body').inner_text()).upper())
        chk('No settings dialog or profile form on first visit',await T('.eng-ov').count()==0 and await T('.modal').count()==0)
        chk('Demo pill invites adding a key','Demo' in await T('.eng-pill').inner_text())
        await pg.keyboard.press('2');await pg.wait_for_timeout(800);await pg.keyboard.press('5');await pg.wait_for_timeout(800)
        chk('Tabs work without a key','Budget' in await T('body').inner_text())
        await pg.keyboard.press('3');await pg.wait_for_timeout(800)
        await T('.facts .btn',has_text='Get fun facts').click();await pg.wait_for_timeout(1200)
        ft=await T('.facts').inner_text();chk('An AI action explains how to add a key and calls no one','add your own ai key' in ft.lower() and not calls,repr(ft[-160:])+' calls='+str(len(calls)))
        chk('No errors',not errs,str(errs[:2]));await b.close()
        b,pg,errs,calls=await page(p,BASE_URL+'standalone.html',"localStorage.setItem('tos.guided','1')");T=pg.locator
        chk('Without ?demo=1 the AI settings still open first',await T('.eng-ov').count()==1)
        await b.close()
        b,pg,errs,calls=await page(p,BASE_URL+'standalone.html?demo=1',"localStorage.setItem('tos.engine',JSON.stringify({provider:'gemini',key:'k',web:true}))");T=pg.locator
        chk('With a key saved, demo flag is ignored',await T('.dch, .dc').count()==0 and 'Gemini' in await T('.eng-pill').inner_text())
        await b.close()
        print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
