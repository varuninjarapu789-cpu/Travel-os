import asyncio
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def page(p,extra):
    b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
    pg=await b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e: errs.append(str(e)))
    async def route(r):
        u=r.request.url
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        await r.continue_()
    await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true');"+extra)
    await pg.goto(URL);await pg.wait_for_timeout(3000);return b,pg,errs
async def openSettings(pg):
    await pg.locator('.tb button[aria-label*=ettings], .tb button[title*=ettings]').first.click();await pg.wait_for_timeout(500)
async def main():
    async with async_playwright() as p:
        b,pg,errs=await page(p,"window.__desk='app'")
        await pg.wait_for_timeout(800);icon=await pg.evaluate('window.__icon||""');chk('Installed app sets its own icon',icon.startswith('data:image/png') and len(icon)>50000,str(len(icon))+' dark='+str(await pg.evaluate("matchMedia('(prefers-color-scheme: dark)').matches")))
        await pg.emulate_media(color_scheme='dark');await pg.wait_for_timeout(2500);icon2=await pg.evaluate('window.__icon||""');m=await pg.evaluate("matchMedia('(prefers-color-scheme: dark)').matches");chk('Icon switches with light/dark mode',icon2!=icon and len(icon2)>50000,f'{len(icon)} {len(icon2)} dark={m}')
        await openSettings(pg);chk('No install button inside the app itself',await pg.locator('.mcard',has_text='Install Travel OS').count()==0)
        chk('No errors',not errs,str(errs[:2]));await b.close()
        b,pg,errs=await page(p,"window.__desk='web'");await openSettings(pg)
        bt=pg.locator('.mcard button',has_text='Install Travel OS as an app');chk('Settings offers Install as app',await bt.count()==1)
        await bt.click();await pg.wait_for_timeout(300);chk('Install asks Claude to install',await pg.evaluate('window.__req')==1)
        chk('Then offers to open it',await pg.locator('.mcard button',has_text='Open the Travel OS app').count()==1)
        chk('No errors',not errs,str(errs[:2]));await b.close()
        b,pg,errs=await page(p,"");await openSettings(pg);chk('Browser without desktop: no button',await pg.locator('.mcard button',has_text='Install Travel OS').count()==0)
        r=await pg.request.get(BASE_URL+'icon-small-dark.png');chk('Favicon file served',r.status==200)
        chk('No errors',not errs,str(errs[:2]));await b.close()
        print('TOTAL',sum(R),'/',len(R))
asyncio.run(main())
