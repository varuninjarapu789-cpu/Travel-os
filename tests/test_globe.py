"""The globe: stops that share a spot become one card from far away, routes fade at the horizon, it draws without errors, labels stay in view, beside their own pins and clear of the controls and each other
at six sizes on every day of the trip, routes finish drawing, moves can be interrupted and take the short way round,
reduced motion keeps everything still, every Earth image exists and lines up with real coordinates,
and browsers without 3D graphics get a flat map that works the same way."""
import asyncio,json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import NM,CHROME,BASE_URL
from playwright.async_api import async_playwright
V=NM;MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
SIZES=[(375,812),(390,844),(430,932),(768,1024),(1024,768),(1440,900)]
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
        settle="!__g.tween&&__g.legs.every(l=>(l.p||0)>=1||__g.rm.matches)&&__g.pins.every(p=>p.rev>=1)&&Math.abs(__g.cur.alt-__g.tgt.alt)<.01"
        for w,h in SIZES:
            pg=await opened(w,h);bad=[]
            for d in range(1,7):
                await pg.evaluate('(()=>{for(let i=0;i<400;i++)__g.step(1/30)})()');await pg.wait_for_function(settle,timeout=90000);await pg.wait_for_timeout(250)
                bad+=[f'day {d}: {x}' for x in await pg.evaluate('(()=>{__g.step(.3);__g.r.render(__g.scene,__g.cam);__g.placeLabels();return __lab()})()')]
                await pg.keyboard.press('ArrowRight')
            chk(f'{w}: on all six days labels stay in view, beside their pins, clear of controls, pins and each other',bad==[],'; '.join(bad)[:400])
            if w==1440:
                await pg.wait_for_function('__g.legs.length&&__g.legs.every(l=>l.uni.uDraw.value===1)',timeout=60000)
                chk('Every route finishes drawing',True)
                a=await pg.evaluate('__g.tgt.alt');await pg.get_by_role('button',name='Zoom out').click();c=await pg.evaluate('__g.tgt.alt');chk('Zoom out moves the view away',c>a,f'{a:.2f} to {c:.2f}')
                r0=await pg.evaluate('__g.tgt.ry');await pg.mouse.move(420,450);await pg.mouse.down();await pg.mouse.move(520,450,steps=4);await pg.mouse.up();chk('Dragging turns the globe',await pg.evaluate('__g.tgt.ry')>r0)
            await pg.context.close()
        # seen whole: stops that share a spot become one card, and no route is left hanging in space
        far="(()=>{__g.flyTo(__g.home.lat,__g.home.lon,false,3.4);for(let i=0;i<300;i++)__g.step(1/30);__g.r.render(__g.scene,__g.cam);__g.placeLabels();__g.placeLabels()})()"
        grp="(()=>{const B=e=>e.getBoundingClientRect(),X=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1,G=__g.clusters.filter(e=>+e.style.opacity>.5),c=B(__g.canvas),r=G[0]&&B(G[0]);return{n:G.length,t:G[0]&&G[0].innerText.replace(/\\n/g,' '),single:__g.labels.filter(e=>e&&+e.style.opacity>.05).length,pins:__g.pins.filter((p,i)=>i&&p.pin.visible).length,clear:!!r&&r.left>=c.left&&r.right<=c.right&&r.top>=c.top&&![...document.querySelectorAll('.hud,.gctl,.eng-pill,.dtour,.dtour-min')].some(a=>B(a).width&&X(r,B(a))),tab:G[0]&&G[0].tabIndex}})()"
        sky="""(()=>{const g=__g,gl=g.r.getContext();g.r.render(g.scene,g.cam);const W=gl.drawingBufferWidth,H=gl.drawingBufferHeight,d=new Uint8Array(W*H*4);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,d);const v=new THREE.Vector3(0,0,0).project(g.cam),cx=(v.x*.5+.5)*W,cy=(v.y*.5+.5)*H,D=g.cam.position.length(),R=H/2*Math.tan(Math.asin(1/D))/Math.tan(g.cam.fov*Math.PI/360);let n=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++){if(Math.hypot(x-cx,y-cy)<R*1.02)continue;const i=(y*W+x)*4;if(d[i]>110&&d[i]-d[i+2]>40)n++}return n})()"""
        for w,h in((1440,900),(1024,768),(390,844)):
            pg=await opened(w,h);await pg.evaluate('(()=>{for(let i=0;i<400;i++)__g.step(1/30)})()');await pg.wait_for_function(settle,timeout=90000);near=await pg.evaluate("__g.clusters.filter(e=>+e.style.opacity>.5).length")
            await pg.evaluate(far);await pg.wait_for_timeout(400);r=await pg.evaluate(grp)
            chk(f'{w}: seen whole, the five Kansai stops are one card with one pin, clear of the controls',near==0 and r['n']==1 and r['single']==0 and r['pins']==1 and r['clear'] and r['tab']==0 and 'Kansai, Japan' in r['t'] and '5 stops' in r['t'],json.dumps(r))
            n=await pg.evaluate(sky);chk(f'{w}: seen whole, no part of the route hangs in space beyond the Earth',n<12,f'{n} gold pixels')
            await pg.evaluate("__g.clusters.find(e=>+e.style.opacity>.5).click()");await pg.evaluate('(()=>{for(let i=0;i<400;i++)__g.step(1/30);__g.r.render(__g.scene,__g.cam);__g.placeLabels();__g.placeLabels()})()')
            r=await pg.evaluate("({alt:__g.cur.alt,g:__g.clusters.filter(e=>+e.style.opacity>.5).length,s:__g.labels.filter(e=>e&&+e.style.opacity>.05).length})");chk(f'{w}: choosing the card zooms in until the stops stand apart',r['alt']<.8 and r['g']==0 and r['s']>=1,json.dumps(r))
            await pg.context.close()
        pg=await opened(1440,900,'reduce')
        snap="JSON.stringify([__g.world.rotation.x,__g.world.rotation.y,__g.cam.position.z,__g.pins.map(p=>p.ring.scale.x),__g.legs.map(l=>[l.uni.uDraw.value,l.uni.uHead.value])])"
        await pg.wait_for_timeout(800);s=await pg.evaluate(snap);await pg.wait_for_timeout(1500);chk('Reduced motion: nothing on the trip globe moves by itself',s==await pg.evaluate(snap))
        chk('Reduced motion: routes are drawn from the start, with no moving light',await pg.evaluate('__g.legs.every(l=>l.uni.uDraw.value===1&&l.uni.uHead.value===-1)'))
        await pg.get_by_role('button',name='Discover new places').click();await pg.wait_for_timeout(600);s=await pg.evaluate(snap);await pg.wait_for_timeout(6000);chk('Reduced motion: the world view does not spin when left alone',s==await pg.evaluate(snap))
        chk('No page or drawing errors',errs==[],'; '.join(errs)[:300])
        pg=await opened(1440,900);await pg.get_by_role('button',name='Discover new places').click();await pg.wait_for_timeout(300);await pg.evaluate("__g.flyTo(-33.9,18.4,false,.4)");await pg.evaluate("__g.step(.4)");a=await pg.evaluate('[__g.cur.rx,__g.cur.ry]');await pg.mouse.move(420,650);await pg.mouse.down();t=await pg.evaluate('__g.tween');c=await pg.evaluate('[__g.cur.rx,__g.cur.ry]');await pg.mouse.up();chk('A camera move stops at once when you touch the globe, without a jump',t is None and abs(a[0]-c[0])<.25 and abs(a[1]-c[1])<.25,str((a,c)))
        ry=await pg.evaluate("(()=>{__g.tween=null;__g.cur={rx:0,ry:-170*Math.PI/180,alt:1};__g.flyTo(0,-170,false,1);return Math.abs(__g.tgt.ry-__g.cur.ry)*180/Math.PI})()");chk('Crossing the date line turns the short way',abs(ry-20)<.5,f'{ry:.1f} degrees')
        # images: every listed close-up exists, and picture and coordinates agree
        r=await pg.evaluate("""async()=>{const t=await (await fetch('earth/tiles.json')).json();let miss=0;for(const k of t)if(!(await fetch('earth/t'+k+'.webp',{method:'HEAD'})).ok)miss++;
          const g=__g;g.scene.updateMatrixWorld(true);const inv=g.world.matrixWorld.clone().invert(),p=g.earth.geometry.attributes.position,u=g.earth.geometry.attributes.uv,v=new THREE.Vector3();let worst=0;
          for(let i=0;i<p.count;i+=11){v.fromBufferAttribute(p,i).applyMatrix4(g.earth.matrixWorld).applyMatrix4(inv);const la=u.getY(i)*180-90,lo=u.getX(i)*360-180;if(Math.abs(la)<89)worst=Math.max(worst,g.pins[0].n.clone().set(Math.cos(la*Math.PI/180)*Math.sin(lo*Math.PI/180),Math.sin(la*Math.PI/180),Math.cos(la*Math.PI/180)*Math.cos(lo*Math.PI/180)).angleTo(v.normalize())*6371)}return{n:t.length,miss,worst}}""")
        chk('All close-up images exist',r['n']>20 and r['miss']==0,json.dumps(r));chk('The Earth image lines up with coordinates to within 100 metres',r['worst']<.1,f"{r['worst']:.4f} km")
        await b.close()
        b=await p.chromium.launch(executable_path=CHROME,args=['--disable-3d-apis']);errs.clear();cx=await b.new_context(viewport={'width':1440,'height':900});pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        async def route2(r,_q=None):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if not u.startswith(BASE_URL) and u.startswith('http'): return await r.fulfill(body='',content_type='text/css' if 'css' in u else 'text/plain')
            await r.continue_()
        await pg.route('**/*',route2);await pg.add_init_script(INIT);await pg.goto(BASE_URL+'standalone.html?demo=1');await pg.wait_for_function('window.__g&&__g.texOn',timeout=60000);await pg.get_by_role('button',name='Skip the walkthrough').click();await pg.wait_for_timeout(4500)
        chk('Without 3D graphics the flat map is used',await pg.evaluate('__g.flat===true'))
        q=await pg.evaluate("(()=>{const c=__g.canvas,d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,s=new Set();for(let i=0;i<d.length;i+=4001*4)s.add(d[i]>>3<<10|d[i+1]>>3<<5|d[i+2]>>3);return s.size})()");chk('Flat map: a picture of the Earth is drawn',q>20,f'{q} different colours')
        await pg.keyboard.press('ArrowRight');await pg.wait_for_timeout(3000);l=await pg.evaluate("[__g.labels[__g.active].innerText,__g.labels[__g.active].style.opacity]");chk('Flat map: choosing a day shows that stop','Stop 2: Kyoto' in l[0] and l[1]=='1',str(l))
        a=await pg.evaluate('__g.tgt.alt');await pg.get_by_role('button',name='Zoom out').click();chk('Flat map: zoom works',await pg.evaluate('__g.tgt.alt')>a)
        await pg.evaluate("__g.flyTo(__g.home.lat,__g.home.lon,false,3.4)");await pg.wait_for_function("Math.abs(__g.cur.alt-3.4)<.05&&!__g.tween",timeout=60000);await pg.wait_for_timeout(900);r=await pg.evaluate(grp.replace('p.pin.visible','!p.tucked'))
        chk('Flat map: far away, the stops become one card too',r['n']==1 and r['single']==0 and r['pins']==1,json.dumps(r))
        if os.environ.get('TOS_SHOT'): await pg.wait_for_timeout(2500);await pg.screenshot(path=os.environ['TOS_SHOT'])
        chk('Flat map: no page errors',errs==[],'; '.join(errs)[:300])
        await b.close()
    sys.exit(0 if all(R) else 1)
asyncio.run(main())
