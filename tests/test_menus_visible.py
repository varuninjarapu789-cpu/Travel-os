"""Every top-bar menu can actually be seen when opened, at desktop, laptop, tablet and phone sizes.
An element can exist and count as 'visible' while being cut off or covered, so this checks
what is really drawn at points inside the menu (document.elementFromPoint)."""
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL
from playwright.async_api import async_playwright
V=NM;MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
SIZES=[(1440,900,'desktop'),(1280,800,'laptop'),(1100,800,'small laptop'),(1024,768,'laptop'),(900,700,'tablet landscape'),(768,1024,'tablet'),(375,812,'phone')]
BTN=':scope>.swb, :scope>.tbtn'
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
PROBE="""(()=>{const m=document.querySelector('.sw.open>.swm');if(!m)return{ok:false,why:'no open menu'};const r=m.getBoundingClientRect();
 if(r.width<40||r.height<40)return{ok:false,why:'too small'};const pts=[[.5,.15],[.5,.5],[.2,.3],[.8,.3]].map(([a,b])=>[r.left+r.width*a,r.top+Math.min(r.height*b,r.height-4)]);
 const inView=pts.filter(([x,y])=>x>0&&y>0&&x<innerWidth&&y<innerHeight);const seen=inView.filter(([x,y])=>{const e=document.elementFromPoint(x,y);return e&&m.contains(e)}).length;
 const edge=r.left>=0&&r.right<=innerWidth+1&&r.top>=0;return{ok:inView.length===pts.length&&seen===inView.length&&edge,why:seen+'/'+pts.length+' points show the menu'+(edge?'':`, runs off the screen (left ${Math.round(r.left)}, right ${Math.round(r.right)} of ${innerWidth})`)}})()"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        for w,h,name in SIZES:
            pg=await b.new_page(viewport={'width':w,'height':h})
            async def route(r,_q=None):
                u=r.request.url
                for k,v in MAP.items():
                    if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
                if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
                await r.continue_()
            await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
            await pg.goto(URL);await pg.wait_for_timeout(2500)
            # open a sample trip so every top-bar menu is present
            await pg.evaluate("(()=>{const b=[...document.querySelectorAll('button')].find(x=>/Kyoto/.test(x.innerText));b&&b.click()})()");await pg.wait_for_timeout(1200)
            n=await pg.evaluate("[...document.querySelectorAll('.tb .sw')].filter(s=>s.offsetParent&&s.querySelector(':scope>.swb, :scope>.tbtn')).length")
            labels=[]
            for i in range(n):
                lab=await pg.evaluate(f"(()=>{{const s=[...document.querySelectorAll('.tb .sw')].filter(s=>s.offsetParent&&s.querySelector(':scope>.swb, :scope>.tbtn'))[{i}];const b=s.querySelector(':scope>.swb, :scope>.tbtn');if(b.disabled)return 'skip';b.scrollIntoView({{inline:'nearest'}});b.click();return (b.getAttribute('aria-label')||b.getAttribute('title')||b.innerText||'menu').replace(/\s+/g,' ').trim().slice(0,24)}})()")
                if lab=='skip': continue
                await pg.wait_for_timeout(450)
                r=await pg.evaluate(PROBE)
                chk(f'{name} {w}x{h}: "{lab}" menu can be seen',r['ok'],r['why'])
                await pg.keyboard.press('Escape');await pg.evaluate("document.body.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}))");await pg.wait_for_timeout(300)
                if await pg.evaluate("!!document.querySelector('.sw.open')"):
                    await pg.evaluate("document.querySelector('.sw.open>.swb, .sw.open>.tbtn').click()");await pg.wait_for_timeout(300)
                labels.append(lab)
            chk(f'{name}: the trip menu was among the menus checked',any('Kyoto' in l or 'Choose' in l for l in labels),str(labels))
            await pg.close()
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
