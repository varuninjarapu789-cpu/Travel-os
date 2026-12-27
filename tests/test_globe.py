"""The globe: it draws without errors, labels stay inside the globe area, beside their own pins and clear of the controls and each other
at seven sizes on every day of the trip, routes finish drawing, and reduced motion keeps everything still."""
import asyncio,json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import NM,CHROME,BASE_URL
from playwright.async_api import async_playwright
V=NM;MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
SIZES=[(375,812),(390,844),(430,932),(768,1024),(1024,768),(1280,800),(1440,900)]
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
INIT="""Object.defineProperty(window,'GlobeEngine',{configurable:true,get(){return this._G},set(v){this._G=class extends v{constructor(c){super(c);window.__g=this}}}});
window.__lab=()=>{const c=__g.canvas.getBoundingClientRect(),o=[],B=e=>e.getBoundingClientRect(),X=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;
 const L=__g.labels.filter(e=>e&&+e.style.opacity>.05),A=[...document.querySelectorAll('.hud,.gctl,.eng-pill,.dtour,.dtour-min')].filter(e=>B(e).width>0);
 L.forEach((e,i)=>{const r=B(e),n=e.innerText.split('\\n')[0];if(r.left<c.left-1||r.right>c.right+1||r.top<c.top-1||r.bottom>c.bottom+1)o.push(n+' leaves the globe area');A.forEach(a=>X(r,B(a))&&o.push(n+' over '+a.className));L.slice(i+1).forEach(f=>X(r,B(f))&&o.push(n+' over another label'))});
 const V=__g.world.position.constructor;__g.labels.forEach((e,i)=>{if(!L.includes(e)||i===__g.active)return;const v=new V();__g.pins[i].pin.getWorldPosition(v);v.project(__g.cam);const x=c.left+(v.x*.5+.5)*c.width,y=c.top+(-v.y*.5+.5)*c.height,r=B(e),d=Math.hypot(Math.max(r.left-x,0,x-r.right),Math.max(r.top-y,0,y-r.bottom));if(d>60)o.push(e.innerText.split('\\n')[0]+' is '+Math.round(d)+'px from its pin')});
 {const V=__g.world.position.constructor;__g.pins.forEach((p,i)=>{const v=new V(),n=p.n.clone().transformDirection(__g.world.matrixWorld);p.pin.getWorldPosition(v);if(n.dot(__g.cam.position.clone().sub(v).normalize())<.05)return;v.project(__g.cam);const x=c.left+(v.x*.5+.5)*c.width,y=c.top+(-v.y*.5+.5)*c.height-4;L.forEach(e=>{const r=B(e);if(e!==__g.labels[__g.active]&&x>r.left&&x<r.right&&y>r.top&&y<r.bottom)o.push(e.innerText.split('\\n')[0]+' hides pin '+i)})})}
 const a=__g.labels[__g.active];if(!a||+a.style.opacity<.5)o.push('the active stop has no label');return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader']);errs=[]
        async def opened(w,h,motion='no-preference'):
            cx=await b.new_context(viewport={'width':w,'height':h},reduced_motion=motion);pg=await cx.new_page()
            pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text[:200]) if 'THREE' in m.text or 'shader' in m.text.lower() else None)
            async def route(r,_q=None):
                u=r.request.url
                for k,v in MAP.items():
                    if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
                if not u.startswith(BASE_URL) and u.startswith('http'): return await r.fulfill(body='',content_type='text/css' if 'css' in u else 'text/plain')
                await r.continue_()
            await pg.route('**/*',route);await pg.add_init_script(INIT);await pg.goto(BASE_URL+'standalone.html?demo=1')
            await pg.wait_for_function('window.__g&&__g.texOn&&__g.coast',timeout=60000)
            await pg.get_by_role('button',name='Skip the walkthrough').click();return pg
        settle="Math.abs(__g.cur.alt-__g.tgt.alt)<.01&&Math.abs(__g.cur.ry-__g.tgt.ry)<.01&&Math.abs(__g.cur.rx-__g.tgt.rx)<.01&&__g.liftT>1.8"
        for w,h in SIZES:
            pg=await opened(w,h);bad=[]
            for d in range(1,7):
                await pg.wait_for_function(settle,timeout=90000);await pg.wait_for_timeout(250)
                bad+=[f'day {d}: {x}' for x in await pg.evaluate('__lab()')]
                await pg.keyboard.press('ArrowRight')
            chk(f'{w}: on all six days labels stay in view, beside their pins, clear of controls, pins and each other',bad==[],'; '.join(bad)[:400])
            if w==1440:
                await pg.wait_for_function('__g.legs.length&&__g.legs.every(l=>l.uni.uDraw.value===1)',timeout=60000)
                chk('Every route finishes drawing',True)
                a=await pg.evaluate('__g.tgt.alt');await pg.get_by_role('button',name='Zoom out').click();c=await pg.evaluate('__g.tgt.alt');chk('Zoom out moves the view away',c>a,f'{a:.2f} to {c:.2f}')
                r0=await pg.evaluate('__g.tgt.ry');await pg.mouse.move(420,450);await pg.mouse.down();await pg.mouse.move(520,450,steps=4);await pg.mouse.up();chk('Dragging turns the globe',await pg.evaluate('__g.tgt.ry')>r0)
            await pg.context.close()
        pg=await opened(1440,900,'reduce')
        snap="JSON.stringify([__g.world.rotation.x,__g.world.rotation.y,__g.cam.position.z,__g.stars.rotation.y,__g.u.uTime.value,__g.pins.map(p=>p.ring.scale.x),__g.legs.map(l=>[l.uni.uDraw.value,l.spark.visible])])"
        await pg.wait_for_timeout(800);s=await pg.evaluate(snap);await pg.wait_for_timeout(1500);chk('Reduced motion: nothing on the trip globe moves by itself',s==await pg.evaluate(snap))
        chk('Reduced motion: routes are drawn from the start, with no moving sparks',await pg.evaluate('__g.legs.every(l=>l.uni.uDraw.value===1&&!l.spark.visible)'))
        await pg.get_by_role('button',name='Discover new places').click();await pg.wait_for_timeout(600);s=await pg.evaluate(snap);await pg.wait_for_timeout(6000);chk('Reduced motion: the world view does not spin when left alone',s==await pg.evaluate(snap))
        chk('No page or drawing errors',errs==[],'; '.join(errs)[:300])
        await b.close()
    sys.exit(0 if all(R) else 1)
asyncio.run(main())
