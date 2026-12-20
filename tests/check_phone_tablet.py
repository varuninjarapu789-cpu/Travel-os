import asyncio,sys,json
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js','jspdf.umd.min.js':V+'jspdf/dist/jspdf.umd.min.js'}
W,H,tag=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
AUDIT="""()=>{const vw=innerWidth;const out={overflowX:document.documentElement.scrollWidth>vw+1,offscreen:[],tiny:[],small:0};
 document.querySelectorAll('button,a,input,select,textarea').forEach(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);if(!r.width||cs.visibility==='hidden'||cs.display==='none')return;
  if(r.right>vw+2||r.left<-2)out.offscreen.push((e.innerText||e.getAttribute('aria-label')||e.id||e.tagName).slice(0,30));
  if((r.width<32||r.height<32)&&r.top<innerHeight&&r.bottom>0)out.tiny.push(((e.innerText||e.getAttribute('aria-label')||e.title||e.id||e.tagName).trim().slice(0,24))+` ${Math.round(r.width)}x${Math.round(r.height)}`)});
 document.querySelectorAll('body *').forEach(e=>{if(e.children.length===0&&e.innerText&&e.innerText.trim()){const f=parseFloat(getComputedStyle(e).fontSize);if(f<11)out.small++}});
 out.offscreen=[...new Set(out.offscreen)].slice(0,12);out.tiny=[...new Set(out.tiny)].slice(0,14);return out}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        ctx=await b.new_context(viewport={'width':W,'height':H},is_mobile=W<700,has_touch=True,device_scale_factor=2 if W<700 else 1)
        pg=await ctx.new_page();errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route); await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.guided','1')")
        await pg.goto(URL); await pg.wait_for_timeout(3500)
        T=pg.locator
        async def shot(n):
            await pg.screenshot(path=f'{OUT}/mob_{tag}_{n}.png');a=await pg.evaluate(AUDIT);print(n,json.dumps(a))
        await shot('1onboard')
        await T('#ob-home').fill('Boston');await T('.mcard .btn.gold').click();await pg.wait_for_timeout(800)
        await shot('2discover')
        if await T('.tb .more .tbtn').is_visible():
            await T('.tb .more .tbtn').click();await pg.wait_for_timeout(400);await shot('2bmore');await T('.tb .more .tbtn').click();await pg.wait_for_timeout(300)
        await T('.tb .swb').first.click();await pg.wait_for_timeout(500);await shot('3switcher')
        await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(3000)
        await shot('4trip')
        await pg.evaluate("document.querySelector('.rscroll')&&document.querySelector('.rscroll').scrollTo(0,600)");await pg.wait_for_timeout(300);await shot('5itin_scrolled')
        await T('.tabs2 button').nth(3).click();await pg.wait_for_timeout(600);await shot('6transport')
        await T('.agh').click();await pg.wait_for_timeout(500);await shot('7agent')
        await T('.agh').click();await pg.wait_for_timeout(300)
        await T('.hcs:visible').first.click();await pg.wait_for_timeout(600);await shot('8health')
        print('errors',errs[:3])
        await b.close()
asyncio.run(main())
