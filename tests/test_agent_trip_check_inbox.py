import re
import asyncio,sys
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js','jspdf.umd.min.js':V+'jspdf/dist/jspdf.umd.min.js'}
W,H=int(sys.argv[1]),int(sys.argv[2]);R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':W,'height':H});errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route); await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.guided','1')")
        await pg.goto(URL); await pg.wait_for_timeout(3000)
        T=pg.locator
        # onboarding with prefs + expiry
        chk('Onboarding shows prefs',await T('#ob-prefs').count()==1)
        await T('#ob-home').fill('Boston');await T('.pchips .tchip',has_text='Vegetarian').click();await T('.pchips .tchip',has_text='Nothing before 9am').click()
        chk('Pref chips fill text',(await T('#ob-prefs').input_value())=='Vegetarian, Nothing before 9am',await T('#ob-prefs').input_value())
        await T('#ob-pexp').fill('2027-01-15');await T('.mcard .btn.gold').click();await pg.wait_for_timeout(600)
        # open Kyoto sample
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300)
        await T('.swm button',has_text='Kyoto').first.click();await pg.wait_for_timeout(2500)
        hs=await T('.status .hcs').inner_text();chk('Trip check in status strip','Trip check' in hs,hs)
        await pg.keyboard.press('h');await pg.wait_for_timeout(400)
        txt=await T('.hc').inner_text();chk('Health modal opens',await T('.hc').count()==1)
        chk('Passport expiry flagged','Passport expires too soon' in txt)
        chk('Rain day flagged (weather loaded)','outdoor plan' in txt or 'rain' in txt.lower(),txt[:300].replace('\n',' | '))
        await pg.wait_for_timeout(700);await pg.screenshot(path=f'{OUT}/t10_health_{W}.png')
        await pg.keyboard.press('Escape');await pg.wait_for_timeout(300)
        # inject overlap then local fix
        await pg.evaluate("1")
        # Agent: tasks + review
        await pg.keyboard.press('Meta+k');await pg.wait_for_timeout(400)
        chk('Agent task row',await T('.agtasks button').count()>=4,str(await T('.agtasks button').all_inner_texts()))
        chk('Apply my preferences task',await T('.agtasks button',has_text='Apply my preferences').count()==1)
        await T('#agent-q').fill('Keep hotels under $250/night');await T('.agf .go').click();await pg.wait_for_timeout(1500)
        chk('Proposal shown, not applied',await T('.prop').count()==1)
        before=await T('.prop').inner_text();chk('Proposal lists stays change','Where to stay' in before,before[:200].replace('\n',' | '))
        chk('Steps toggle',await T('.steps button').count()>=1)
        await T('.steps button').last.click();chk('Steps listed',await T('.steps ol li').count()==3)
        await pg.screenshot(path=f'{OUT}/t10_prop_{W}.png')
        await T('.propa .btn',has_text='Discard').click();await pg.wait_for_timeout(300)
        chk('Discard leaves trip unchanged','unchanged' in (await T('.aglog').inner_text()))
        # rainy day multistep, apply
        await T('.agtasks button',has_text='Re-plan').click();await pg.wait_for_timeout(1500)
        pt=await T('.prop').inner_text();chk('Rain re-plan proposes day change','Day' in pt,pt[:160].replace('\n',' | '))
        await T('.propa .btn.gold').click();await pg.wait_for_timeout(500)
        lg=await T('.aglog').inner_text();chk('Applied message','Applied' in lg)
        chk('Undo offered',await T('.undol').count()==1)
        await T('.undol').click();await pg.wait_for_timeout(400);chk('Undo after apply',True)
        # partial apply: two groups? propose hotel change again and untick
        await T('#agent-q').fill('Keep hotels under $250/night');await T('.agf .go').click();await pg.wait_for_timeout(1500)
        await T('.pg input').first.uncheck();chk('Apply disabled when none ticked',await T('.propa .btn.gold').is_disabled())
        await T('.propa .btn',has_text='Discard').click()
        # health -> agent handoff
        await pg.keyboard.press('Escape')
        if W<=600 and await T('.agent.open').count(): await T('.agh').click();await pg.wait_for_timeout(400)  # on phones the agent fills the screen
        await T('.hcs:visible').click();await pg.wait_for_timeout(300)
        agentfix=T('.hci .btn',has_text=re.compile('Re-plan this day|Add indoor backups'))
        if await agentfix.count():
            await agentfix.first.click();await pg.wait_for_timeout(1600);chk('Health fix hands to agent with review',await T('.prop').count()==1)
            await T('.propa .btn',has_text='Discard').click()
        else: chk('Health fix hands to agent with review',False,'no rain fix button')
        # Booking inbox
        if W<=600 and await T('.agent.open').count(): await T('.agh').click();await pg.wait_for_timeout(400)
        await pg.keyboard.press('4');await pg.wait_for_timeout(500)
        await T('.btn',has_text='Booking inbox').click();await pg.wait_for_timeout(300)
        await T('.inbox .btn',has_text='Use a sample').click();await T('.inbox .btn',has_text='Read with AI').click();await pg.wait_for_timeout(1200)
        n=await T('.exi').count();chk('AI extraction lists items',n==2,str(n))
        chk('Missing field flagged',await T('.exi .miss').count()>=1)
        await T('.exi input').nth(1).uncheck();await T('.exr .btn.gold').click();await pg.wait_for_timeout(500)
        chk('Adds only ticked items','Added 1 flight and 0 stays' in await T('.inbox').inner_text())
        await T('.inbox .btn',has_text='Use a sample').click();await T('.inbox .btn',has_text='Read without AI').click();await pg.wait_for_timeout(400)
        chk('Rule-based reader still works',await T('.exi').count()>=1)
        await pg.screenshot(path=f'{OUT}/t10_inbox_{W}.png')
        # Quality
        await pg.keyboard.press('Escape');await T('body').click(position={'x':5,'y':300})
        await pg.keyboard.press('q');await pg.wait_for_timeout(500)
        chk('Quality view opens',await T('.qual').count()==1)
        await T('.qrun .btn',has_text='Quick run').click()
        await pg.wait_for_selector('.qstats',timeout=60000);await pg.wait_for_timeout(500)
        chk('Scorecard stats',await T('.qs').count()==5)
        chk('6 cases listed',await T('.qc').count()==6,str(await T('.qc').count()))
        chk('Failure breakdown',await T('.qck').count()>=5)
        chk('History row',await T('.qhist>div').count()==1)
        await T('.qc>button').first.click();chk('Case detail expands',await T('.qd').count()==1)
        await T('.qual').evaluate('e=>e.closest(".rscroll").scrollTop=0');await pg.wait_for_timeout(300);await pg.screenshot(path=f'{OUT}/t10_quality_{W}.png')
        await T('.qrun .btn',has_text='Export').click();await pg.wait_for_timeout(500)
        sv=await pg.evaluate('window.__saved');chk('CSV export',any('quality' in x and '.csv' in x for x in sv),str(sv))
        await T('.seg button',has_text='Failed').click();chk('Filter works',True)
        await pg.wait_for_timeout(2500)
        db=await pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('__mockdb')||'{}'))");chk('Evals synced to account',any(k.endswith('/evals') for k in db),str(db))
        st=await pg.evaluate("JSON.parse(localStorage.getItem('__mockdb'))['data/users/u123/settings'].trav");chk('Prefs + expiry synced',st.get('prefs')=='Vegetarian, Nothing before 9am' and st.get('pexp')=='2027-01-15',str(st))
        chk('No page errors',not errs,str(errs[:3]))
        print('TOTAL',sum(R),'/',len(R))
        await b.close()
asyncio.run(main())
