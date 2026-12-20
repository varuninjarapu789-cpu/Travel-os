
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
# pixel-based contrast verification: screenshot each text element, bg = most common colour, fg = colour with max contrast vs bg among frequent colours
import asyncio,io,collections
from playwright.async_api import async_playwright
from PIL import Image
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
def lum(c):
    def f(x):
        x/=255;return x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4
    return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])
def ratio(a,b):
    l1,l2=lum(a),lum(b);return (max(l1,l2)+.05)/(min(l1,l2)+.05)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader','--force-device-scale-factor=2'])
        pg=await b.new_page(viewport={'width':1440,'height':900},device_scale_factor=2)
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
        await pg.goto(URL);await pg.wait_for_timeout(3000);T=pg.locator
        await pg.add_style_tag(content='*{animation:none!important;transition:none!important}.toast{display:none!important}')
        results={}
        async def scan(name):
            await pg.wait_for_timeout(500)
            els=await pg.evaluate("""()=>{const o=[];document.querySelectorAll('body *').forEach(el=>{const own=[...el.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');if(!own||own.length<2)return;const r=el.getBoundingClientRect();const cs=getComputedStyle(el);if(r.width<8||r.height<8||r.top<0||r.bottom>innerHeight||r.left<0||r.right>innerWidth||cs.visibility==='hidden')return;if(el.closest('button:disabled,[disabled]'))return;const top=document.elementFromPoint(r.left+Math.min(r.width/2,20),r.top+r.height/2);if(!top||!(top===el||el.contains(top)||top.contains(el)))return;const rg=document.createRange();rg.selectNodeContents(el);const rr=[...rg.getClientRects()].find(x=>x.width>4)||r;o.push({t:own.slice(0,40),x:rr.left,y:rr.top,w:Math.min(rr.width,400),h:rr.height,fs:parseFloat(cs.fontSize),fw:parseInt(cs.fontWeight)})});return o}""")
            shot=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
            for e in els:
                box=(int(e['x']*2),int(e['y']*2),int((e['x']+e['w'])*2),int((e['y']+e['h'])*2))
                if box[2]-box[0]<4 or box[3]-box[1]<4: continue
                im=shot.crop(box).quantize(16).convert('RGB');cnt=collections.Counter(im.get_flattened_data())
                tot=sum(cnt.values());bg=cnt.most_common(1)[0][0]
                cands=[c for c,n in cnt.items() if n/tot>0.02 and c!=bg]
                if not cands: continue
                fg=max(cands,key=lambda c:ratio(c,bg));r=ratio(fg,bg)
                large=e['fs']>=24 or (e['fs']>=18.66 and e['fw']>=700);need=3 if large else 4.5
                k=e['t']
                if r<need and k not in results: results[k]=(round(r,2),need,e['fs'],name,'#%02x%02x%02x'%fg,'#%02x%02x%02x'%bg)
        await scan('discover')
        await T('.tb .swb').first.click();await scan('trip menu');await pg.keyboard.press('Escape');await T('body').click(position={'x':1100,'y':880})
        await T('.tb .swb').first.click();await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        for k in '12345':
            await pg.keyboard.press(k);await pg.wait_for_timeout(1200);await scan('tab'+k)
        await pg.keyboard.press('h');await scan('trip check');await pg.keyboard.press('Escape')
        await T('.tb [aria-label="Settings"]').click();await scan('settings')
        trap=[]
        for i in range(30):
            await pg.keyboard.press('Tab');trap.append(await pg.evaluate("!!document.activeElement.closest('.modal')"))
        await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);closed=await T('.modal').count()==0
        print('PIXEL CONTRAST FAILS:',len(results))
        for k,v in sorted(results.items(),key=lambda kv:kv[1][0])[:30]: print(f"  {v[0]}:1 need {v[1]} {v[2]}px fg {v[4]} on {v[5]} '{k}' [{v[3]}]")
        print('Modal keeps focus inside:',all(trap),'| Esc closes Settings:',closed)
        await b.close()
asyncio.run(main())
