import asyncio,sys,json
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js','jspdf.umd.min.js':V+'jspdf/dist/jspdf.umd.min.js'}
EVIL={"id":"c-evil","title":"<img src=x onerror=\"window.__xss=1\">Evil trip","region":"<script>window.__xss=2</script>","mood":"city","people":"Couple","depart":"2027-03-01","days":3,"tripType":"round",
 "blurb":"x","stops":[{"name":"Lisbon","code":"LIS","lat":38.77,"lon":-9.13,"kind":"hub"},{"name":"Alfama\"><svg onload=window.__xss=3>","lat":38.71,"lon":-9.13,"kind":"stay"}],
 "itinerary":[{"title":"Day <b>one</b>","stop":1,"blocks":[["09:00","10:00","explore","Walk\r\nBEGIN:VEVENT\r\nSUMMARY:INJECTED"],["10:00","11:00","dine","=HYPERLINK(\"http://x\")"]]},{"title":"T","stop":1,"blocks":[["09:00","10:00","explore","a"]]},{"title":"T","stop":1,"blocks":[["09:00","10:00","explore","b"]]}],
 "stays":[{"name":"Hotel\njavascript","area":"x","checkin":"2027-03-01","checkout":"2027-03-03","nightly":100,"code":"","kind":"Hotel"}],
 "flights":[],"gems":[{"name":"g","type":"view","stop":1,"note":"n","url":"javascript:window.__xss=4"}],"budget":{"flights":1,"stays":1,"food":1,"experiences":1,"transit":1},"cap":"1e309",
 "events":{"at":1,"web":True,"items":[{"date":"2027-03-02","name":"Show","url":"javascript:window.__xss=5","cat":"Concerts"}]},"tzName":"Europe/Lisbon\r\nX-INJECT:1","chat":[{"r":"a","t":"<img src=x onerror=window.__xss=6>"}]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':1440,'height':900});errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route); await pg.add_init_script(path=FAKE_CLAUDE)
        await pg.add_init_script("localStorage.setItem('tos.onboarded','true');localStorage.setItem('tos.library',JSON.stringify(["+json.dumps(EVIL)+"]))")
        await pg.add_init_script("window.__dl=[];const _s=window.claude&&0")
        await pg.goto(URL); await pg.wait_for_timeout(3500)
        T=pg.locator
        # axe on discover
        await pg.add_script_tag(path=V+'axe-core/axe.min.js')
        async def axe(name):
            r=await pg.evaluate("async()=>{const r=await axe.run(document,{resultTypes:['violations']});return r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,help:v.help,ex:v.nodes.slice(0,2).map(n=>n.target.join(' ')).join(' | ')}))}")
            print('AXE',name,json.dumps(r,indent=0)[:2500])
        await axe('discover')
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        await T('.swi',has_text='Evil').locator('button').first.click();await pg.wait_for_timeout(2500)
        print('XSS flag:',await pg.evaluate('window.__xss||0'))
        links=await pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>!/^https:/.test(h))")
        print('non-https links:',links)
        await axe('trip')
        # tabs
        for k in '2345':
            await pg.keyboard.press(k);await pg.wait_for_timeout(700)
        print('XSS after tabs:',await pg.evaluate('window.__xss||0'))
        links=await pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>!/^https:/.test(h))")
        print('non-https links after tabs:',links)
        print('cap shown:',(await T('.thead p').inner_text())[:120])
        # ICS
        await pg.evaluate("window.__ics=null;const d=window.claude;");
        await T('.tb [title^="Export"]').click();await T('.xm button',has_text='alendar').click();await pg.wait_for_timeout(1500)
        ics=await pg.evaluate("window.__lastBlob||''");print("ICS inject lines:",[l for l in ics.splitlines() if "INJECT" in l or l.startswith("SUMMARY:INJ") or l.startswith("X-INJECT")]);print("ICS tz lines:",[l for l in ics.splitlines() if "TZID" in l][:2])
        print('saved:',await pg.evaluate('window.__saved'))
        # keyboard focus visibility
        await pg.keyboard.press('Escape');await T('body').click(position={'x':900,'y':450})
        vis=[]
        for i in range(25):
            await pg.keyboard.press('Tab')
            v=await pg.evaluate("()=>{const e=document.activeElement;if(!e||e===document.body)return null;const cs=getComputedStyle(e);const r=e.getBoundingClientRect();return {t:(e.innerText||e.getAttribute('aria-label')||e.id||e.tagName).trim().slice(0,22),ring:(cs.outlineStyle!=='none'&&parseFloat(cs.outlineWidth)>0)||cs.boxShadow!=='none',onscreen:r.width>0&&r.top>=0&&r.bottom<=innerHeight}}")
            vis.append(v)
        print('FOCUS',json.dumps(vis))
        # perf
        fps=await pg.evaluate("new Promise(r=>{let n=0;const t0=performance.now();const f=()=>{n++;if(performance.now()-t0<3000)requestAnimationFrame(f);else r(n/3)};requestAnimationFrame(f)})")
        mem=await pg.evaluate("performance.memory?Math.round(performance.memory.usedJSHeapSize/1e6):0")
        print('fps(swiftshader)',round(fps),'heapMB',mem)
        print('errors',errs[:4])
        await b.close()
asyncio.run(main())
