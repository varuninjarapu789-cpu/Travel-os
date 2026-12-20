import asyncio,time
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
async def run(p,cpu,net,label):
    b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
    pg=await b.new_page(viewport={'width':1440,'height':900});cdp=await pg.context.new_cdp_session(pg)
    await cdp.send('Emulation.setCPUThrottlingRate',{'rate':cpu})
    if net:
        await cdp.send('Network.enable');await cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':1.6e6/8,'uploadThroughput':750e3/8})
    async def route(r):
        u=r.request.url
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        await r.continue_()
    await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
    t=time.time();await pg.goto(URL,wait_until='commit')
    await pg.wait_for_selector('.console',timeout=120000);ui=time.time()-t
    await pg.wait_for_function("document.querySelector('.left canvas')&&document.querySelector('.left canvas').width>300",timeout=120000);gl=time.time()-t
    # wait for coastlines/texture loaded: measure when network idle
    await pg.wait_for_load_state('networkidle',timeout=180000);idle=time.time()-t
    res=await pg.evaluate("performance.getEntriesByType('resource').map(r=>[r.name.split('/').pop(),Math.round(r.transferSize/1024),Math.round(r.duration)])")
    print(f"{label}: app usable {ui:.1f}s, globe drawn {gl:.1f}s, everything loaded {idle:.1f}s")
    big=sorted([r for r in res if r[1]>20],key=lambda r:-r[1]);print('   largest files (KB, ms):',big[:6])
    # long session memory: switch trips 40 times
    if cpu==1 and not net:
        await cdp.send('HeapProfiler.enable');await cdp.send('HeapProfiler.collectGarbage');m0=await pg.evaluate('performance.memory.usedJSHeapSize/1e6')
        T=pg.locator
        for i in range(40):
            await T('.tb .swb').first.click();await pg.wait_for_timeout(120)
            await T('.swl .swi').nth(i%5).locator('button').first.click();await pg.wait_for_timeout(500)
            await pg.keyboard.press(str(1+i%5));await pg.wait_for_timeout(250)
        await cdp.send('HeapProfiler.collectGarbage');await pg.wait_for_timeout(500);m1=await pg.evaluate('performance.memory.usedJSHeapSize/1e6')
        print(f"   memory after 40 trip switches: {m0:.0f} MB -> {m1:.0f} MB")
        gls=await pg.evaluate("document.querySelectorAll('canvas').length");print('   canvases:',gls)
    await b.close()
async def main():
    async with async_playwright() as p:
        await run(p,1,False,'Normal laptop, fast connection')
        await run(p,4,False,'Slow laptop (4x slower CPU)')
        await run(p,4,True,'Slow laptop on slow 3G-like connection')
asyncio.run(main())
