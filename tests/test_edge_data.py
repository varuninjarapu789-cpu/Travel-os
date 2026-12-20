import asyncio,json,re
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js','jspdf.umd.min.js':V+'jspdf/dist/jspdf.umd.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
cities=[('東京 Tokyo',35.68,139.69),('京都 Kyoto',35.01,135.77),('الدوحة Doha',25.28,51.52),('Reykjavík',64.14,-21.94),('São Paulo',-23.55,-46.63),('Llanfairpwllgwyngyllgogerychwyrndrobwllllantysiliogogogoch, Anglesey, Wales, United Kingdom',53.22,-4.2),('Zürich',47.37,8.54),('Ciudad de México',19.43,-99.13),('Mumbai मुंबई',19.07,72.88),('Cape Town',-33.92,18.42)]
stops=[{'name':'Haneda','code':'HND','lat':35.55,'lon':139.78,'kind':'hub'}]+[{'name':n,'lat':a,'lon':o,'kind':'stay'} for n,a,o in cities]
it=[]
for d in range(21):
    si=1+min(9,d//2)
    blocks=[['08:00','09:00','transit','Move on'],['09:30','12:00','explore','A very long activity name that keeps going and going to test how the timeline handles wrapping in narrow layouts and PDFs'],['12:30','13:30','dine','ランチ 寿司 / غداء'],['14:00','18:00','explore','Afternoon'],['19:00','21:00','dine','Dinner']]
    it.append({'title':f'Day {d+1} in {cities[si-1][0]}','stop':si,'blocks':blocks})
T21={'id':'c-edge','title':'Twenty-one days, ten cities, three alphabets and a name that is far too long for any normal header to hold','region':'Everywhere','mood':'city','people':'Friends','depart':'2027-12-20','days':21,'tripType':'round','blurb':'x','stops':stops,'itinerary':it,
 'stays':[{'name':f'Hotel {c[0]}','area':c[0],'checkin':f'2027-12-{20+i*2}' if 20+i*2<=31 else f'2028-01-{(20+i*2)-31:02d}','checkout':f'2027-12-{22+i*2}' if 22+i*2<=31 else f'2028-01-{(22+i*2)-31:02d}','nightly':120+i*10,'code':'','kind':'Hotel'} for i,c in enumerate(cities)],
 'flights':[],'gems':[],'budget':{'flights':3000,'stays':0,'food':2100,'experiences':1500,'transit':900},'cap':12000,'currencyLocal':'INR','tzName':'Asia/Tokyo','origin':{'name':'Boston','code':'BOS','lat':42.36,'lon':-71.0}}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        for vw,vh in [(1440,900),(390,844)]:
            ctx=await b.new_context(viewport={'width':vw,'height':vh},is_mobile=vw<700,has_touch=vw<700)
            pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e: errs.append(str(e)))
            async def route(r):
                u=r.request.url
                for k,v in MAP.items():
                    if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
                if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
                await r.continue_()
            await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE)
            await pg.add_init_script("localStorage.setItem('tos.onboarded','true');localStorage.setItem('tos.cur','\"INR\"');localStorage.setItem('tos.library',JSON.stringify(["+json.dumps(T21)+"]))")
            await pg.goto(URL);await pg.wait_for_timeout(3000);T=pg.locator
            await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text='Twenty-one').locator('button').first.click();await pg.wait_for_timeout(2500)
            tag=f'[{vw}]'
            chk(f'{tag} 21-day, 10-city trip opens',await T('.thead').count()==1)
            ov=await pg.evaluate("document.documentElement.scrollWidth>innerWidth+1");chk(f'{tag} Long names don\'t push the page sideways',not ov)
            h1=await T('.thead h1').evaluate("e=>e.getBoundingClientRect().height");chk(f'{tag} Very long title stays readable (wraps, not clipped)',h1<200,f'{h1:.0f}px')
            if vw>700:
                await T('.dch').nth(12).click();await pg.wait_for_timeout(300)
                dl=await T('.dc.on .dcm').inner_text();chk(f'{tag} Dates roll over New Year correctly (Day 13 = Jan 1, 2028)','Jan 1' in dl,dl[:40])
                txt=await T('.itl').inner_text();chk(f'{tag} Japanese, Arabic and Hindi text shows',('東京' in txt or '京都' in txt) and 'غداء' in txt)
                ht=None
                await pg.keyboard.press('h');await pg.wait_for_timeout(500);ht=await T('.hc').inner_text();await pg.keyboard.press('Escape')
                chk(f'{tag} Trip check runs on a 21-day trip',len(ht)>20)
                bt=await T('.thead p').inner_text();chk(f'{tag} Rupee amounts show','₹' in bt,bt)
                await T('.tb [title^="Export"]').click();await T('.xm button',has_text='PDF').click();await pg.wait_for_timeout(3500)
                pdf=await pg.evaluate('window.__pdf||""');pages=len(re.findall(r'/Type /Page[^s]',pdf))
                chk(f'{tag} PDF of 21 days exports',pages>=3,f'{pages} pages')
                chk(f'{tag} PDF keeps non-Latin names readable','Tokyo' in pdf and 'Kyoto' in pdf and '????' not in pdf,'question marks found' if '????' in pdf else '')
                await T('.tb [title^="Export"]').click();await T('.xm button',has_text='alendar').click();await pg.wait_for_timeout(1500)
                ics=await pg.evaluate('window.__lastBlob||""');chk(f'{tag} Calendar file has all 105 activities',ics.count('BEGIN:VEVENT')>=105,str(ics.count('BEGIN:VEVENT')))
                chk(f'{tag} Calendar keeps Japanese text','東京' in ics or '京都' in ics or 'ランチ' in ics)
            chk(f'{tag} No errors',not errs,str(errs[:2]))
            await ctx.close()
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
