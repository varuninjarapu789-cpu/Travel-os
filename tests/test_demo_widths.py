"""The demo walkthrough, start to finish, at 375, 390, 430, 768, 1024 and 1440 pixels wide.
At each size: Trip check can be seen and tapped, demo controls never cover the plan or each other, both steps work.
Every request the page makes is recorded. Only this site, the font service and the script library may be contacted,
even after every AI feature in the demo has been tried."""
import asyncio,json,os,sys
from urllib.parse import urlparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import NM,CHROME,BASE_URL
from playwright.async_api import async_playwright
V=NM;MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
ALLOWED={urlparse(BASE_URL).netloc,'cdnjs.cloudflare.com','fonts.googleapis.com','fonts.gstatic.com'}
SIZES=[(375,812),(390,844),(430,932),(768,1024),(1024,768),(1440,900)]
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
# drawn: every sampled point of the element is really the element. boxes: rectangles for overlap checks.
HELP="""window.__drawn=e=>{const r=e.getBoundingClientRect();if(!r.width||r.left<0||r.right>innerWidth+1||r.top<0||r.bottom>innerHeight+1)return false;
 return [.1,.5,.9].every(a=>[.25,.75].every(b=>{const t=document.elementFromPoint(r.left+r.width*a,r.top+r.height*b);return t&&e.contains(t)}))};
window.__vis=s=>[...document.querySelectorAll(s)].filter(e=>e.getBoundingClientRect().width>0);
window.__cross=(a,b)=>{const x=a.getBoundingClientRect(),y=b.getBoundingClientRect();return x.left<y.right-1&&y.left<x.right-1&&x.top<y.bottom-1&&y.top<x.bottom-1};
window.__clash=()=>{const D=__vis('.eng-pill,.dtour,.dtour-min'),P=__vis('.right,.gctl,.tb,.hud,.lbl2').filter(e=>+getComputedStyle(e).opacity>.5),o=[];D.forEach((d,i)=>{P.forEach(p=>__cross(d,p)&&o.push(d.className+' over '+p.className));D.slice(i+1).forEach(e=>__cross(d,e)&&o.push(d.className+' over '+e.className))});return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        hosts={};errs=[]
        for w,h in SIZES:
            cx=await b.new_context(viewport={'width':w,'height':h},has_touch=w<800);pg=await cx.new_page()
            pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('websocket',lambda ws:hosts.setdefault(urlparse(ws.url).netloc,ws.url))
            async def route(r,_q=None):
                u=r.request.url
                if u.startswith(('data:','blob:')): return await r.continue_()
                hosts.setdefault(urlparse(u).netloc,u)
                for k,v in MAP.items():
                    if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
                if urlparse(u).netloc!=urlparse(BASE_URL).netloc: return await r.fulfill(body='',content_type='text/css' if 'css' in u else 'text/plain')
                await r.continue_()
            await pg.route('**/*',route);await pg.add_init_script(HELP)
            await pg.goto(BASE_URL+'standalone.html?demo=1');await pg.wait_for_timeout(2800)
            E=pg.evaluate;B=lambda n:pg.get_by_role('button',name=n)
            c=await E("__clash()");chk(f'{w}: the open walkthrough covers no part of the plan, top bar, globe labels, Stops panel or globe controls',c==[],str(c))
            t=await E("(()=>{const e=__vis('.hcs')[0];return{n:__vis('.hcs').length,ok:!!e&&__drawn(e),h:e&&e.getBoundingClientRect().height}})()")
            chk(f'{w}: one Trip check button, fully visible'+(' and at least 44px tall' if w<800 else ''),t['n']==1 and t['ok'] and (w>=800 or t['h']>=44),json.dumps(t))
            await pg.locator('.hcs:visible').click();await pg.wait_for_timeout(500)
            d=await pg.locator('.hcl').inner_text();chk(f'{w}: Trip check opens and says Day 2 is packed, 10 hours with no breaks','Day 2 is packed' in d and '10 hours scheduled with no breaks' in d,d[:90])
            await B('Ask agent to ease it').click();await pg.wait_for_timeout(1200)
            a=await pg.locator('.agent').inner_text();chk(f'{w}: "Ask agent to ease it" gives the sample suggestion, with no AI','made without AI' in a and '06:30–08:30 → 10:00–11:45' in a)
            await B('Apply all').click();await pg.wait_for_timeout(500)
            if w<=980: await pg.locator('.agh').click();await pg.wait_for_timeout(400)
            tx=await pg.locator('.hcs:visible').inner_text();chk(f'{w}: once applied, Day 2 is no longer flagged','1 to review' in tx,tx)
            await B('Reset demo').click() if await pg.locator('.dtour').count() else None;await pg.wait_for_timeout(1000)
            await B('Try a sample booking').click();await pg.wait_for_timeout(1000)
            await B('Read without AI').click();await pg.wait_for_timeout(400);await B('Add 1 to trip').click();await pg.wait_for_timeout(500)
            s=await E("[...document.querySelectorAll('article.stay')].map(a=>a.innerText).join('|')")
            chk(f'{w}: the sample booking marks the planned Kyoto Garden Hotel as booked','KY7M24' in s and s.count('Kyoto Garden Hotel')==1)
            if await B('Skip the walkthrough').count(): await B('Skip the walkthrough').click();await pg.wait_for_timeout(300)
            c=await E("__clash()");v=await E("__vis('.eng-pill,.dtour-min').map(__drawn)")
            if w<600: # phones can fall back to a much wider font; the two labels must still not touch
                st=await pg.add_style_tag(content="*{font-family:monospace!important;letter-spacing:.06em!important}");await pg.wait_for_timeout(500)
                c+=await E("(()=>{const[a,b]=__vis('.eng-pill,.dtour-min');return __cross(a,b)?['labels touch in a wide font']:[]})()");v+=await E("__vis('.eng-pill,.dtour-min').map(__drawn)");await st.evaluate('e=>e.remove()');await pg.wait_for_timeout(300)
            chk(f'{w}: with the walkthrough closed, the demo label and reopen button are clear of everything',c==[] and len(v)>=2 and all(v),f'{c} {v}')
            chk(f'{w}: the page never scrolls sideways',await E("document.documentElement.scrollWidth<=innerWidth"))
            if w==1440: # try every AI feature the demo offers
                await pg.locator('.agh').click() if not await pg.locator('.agent.open').count() else None
                await pg.fill('#agent-q','Make the whole trip cheaper');await pg.keyboard.press('Enter');await pg.wait_for_timeout(1200)
                chk('A free-typed request to the agent explains that a key is needed','add your own key' in await pg.locator('.agent').inner_text())
                await pg.get_by_role('tab',name='Gems & Events').click();await pg.wait_for_timeout(500)
                await pg.locator('.agh').click();await pg.wait_for_timeout(400)
                for name in('Find events','Get fun facts'):
                    await pg.locator('.tabc').get_by_role('button',name=name).click();await pg.wait_for_timeout(900)
                    chk(f'"{name}" explains that a key is needed','add your own key' in await pg.locator('body').inner_text())
                ok=await E("(async()=>{try{await (await window.claude.use('sample')).json({prompt:'x',schema:{}});return 'answered'}catch(e){return e.message||'refused'}})()")
                chk('Asking the AI connection directly is refused in the demo','demo' in ok,ok[:80])
            await cx.close()
        bad={k:v for k,v in hosts.items() if k not in ALLOWED}
        chk('Across all sizes, nothing outside this site, fonts and the script library was contacted',not bad,str(bad or sorted(hosts)))
        chk('No page errors',not errs,str(errs[:2]))
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
