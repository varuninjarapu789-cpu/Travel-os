"""Booking inbox never double-counts a stay: exact duplicates are skipped, a matching planned stay gets the
confirmation attached, overlaps and confirmed bookings are flagged for review, and Undo reverses the import.
AI reading and built-in reading share the same review path."""
import asyncio,os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL
from playwright.async_api import async_playwright
V=NM;MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
MAIL='Reservation confirmed at Hotel The Celestine Kyoto Gion, Gion, Kyoto\nConfirmation number: KYT48213\nCheck-in 12 Nov 2027 for 4 nights, $290 per night'
OTHER='Kyoto Garden Hotel, Kyoto\nConfirmation number: KY7M24\nCheck-in 13 Nov 2027 for 2 nights, $180 per night'
ADJ='Kyoto Garden Hotel, Kyoto\nConfirmation number: KY7M25\nCheck-in 11 Nov 2027 for 1 nights, $150 per night'
SECOND='Reservation confirmed at Hotel The Celestine Kyoto Gion, Gion, Kyoto\nConfirmation number: ZZ99881\nCheck-in 12 Nov 2027 for 4 nights, $310 per night'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        async def route(r,_q=None):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
        await pg.goto(URL);await pg.wait_for_timeout(2500);E=pg.evaluate
        # matching rules
        r=await E("""(()=>{const S=[{id:'a',name:'Hotel Alpha',checkin:'2027-11-12',checkout:'2027-11-16',code:''},{id:'b',name:'Hotel Beta',checkin:'2027-11-16',checkout:'2027-11-17',code:'B1234'}];
          const k=s=>matchStay(S,s).kind;return{
          dup:k({name:'Hotel Beta',checkin:'2027-11-16',checkout:'2027-11-17',code:'B1234'}),
          attach:k({name:'Hotel Alpha',checkin:'2027-11-12',checkout:'2027-11-16',code:'A9999'}),
          bookedOther:k({name:'Hotel Beta',checkin:'2027-11-16',checkout:'2027-11-17',code:'C5555'}),
          sameCodeOtherDates:k({name:'Hotel Beta',checkin:'2027-11-15',checkout:'2027-11-17',code:'B1234'}),
          overlap:k({name:'Hotel Gamma',checkin:'2027-11-14',checkout:'2027-11-15',code:'G1'}),
          adjacent:k({name:'Hotel Gamma',checkin:'2027-11-17',checkout:'2027-11-18',code:'G2'})}})()""")
        chk('Matching rules: duplicate, planned match, conflicts, overlap and adjacent stays',r=={'dup':'dup','attach':'attach','bookedOther':'conflict','sameCodeOtherDates':'conflict','overlap':'overlap','adjacent':'new'},json.dumps(r))
        # open Kyoto, Where to Stay, Booking inbox
        await E("(()=>{const b=[...document.querySelectorAll('button')].find(x=>/Kyoto in Maple/.test(x.innerText));b.click()})()");await pg.wait_for_timeout(1200)
        await pg.get_by_role('tab',name='Where to Stay').click();await pg.wait_for_timeout(400)
        await pg.get_by_role('button',name='Booking inbox').click();await pg.wait_for_timeout(400)
        chk('Booking inbox opens from Where to Stay',await pg.locator('#mail').is_visible())
        stays=lambda: E("JSON.stringify([...document.querySelectorAll('article.stay')].map(a=>a.innerText.replace(/\\s+/g,' ')))")
        before=await stays()
        async def read(txt,ai=False):
            await pg.fill('#mail',txt);await pg.get_by_role('button',name='Read with AI' if ai else 'Read without AI').click();await pg.wait_for_timeout(500 if not ai else 2500)
        # cancel
        await read(MAIL);await pg.get_by_role('button',name='Cancel',exact=True).click();await pg.wait_for_timeout(300)
        chk('Cancel leaves the trip unchanged',await stays()==before and 'Nothing was added' in await pg.inner_text('.inbox'))
        # planned match -> attach
        await read(MAIL)
        t=await pg.inner_text('.exr')
        chk('A planned stay with the same hotel and dates is offered as a match, with the change shown','Matches a planned stay' in t and 'Not booked yet → KYT48213' in t,t[:200])
        await pg.get_by_role('button',name='Add 1 to trip').click();await pg.wait_for_timeout(400)
        r=await E("""(()=>{const c=[...document.querySelectorAll('article.stay')];return{n:c.length,cel:(c.find(a=>/Celestine/.test(a.innerText))||{}).innerText||''}})()""")
        chk('Attaching adds no second stay, keeps the area and marks it booked',r['n']==2 and 'KYT48213' in r['cel'] and 'Gion, Kyoto' in r['cel'] and '$1,160' in r['cel'],json.dumps(r)[:300])
        nb=await E("document.querySelector('.ss, .stat, .bstat')?document.body.innerText.match(/\\d\\/\\d planned · \\d booked/)[0]:document.body.innerText.match(/\\d\\/\\d planned · \\d booked/)[0]")
        chk('Nights show as booked once, not twice','5/5 planned · 4 booked'==nb,nb)
        # re-import identical
        await read(MAIL);t=await pg.inner_text('.exr')
        dis=await pg.get_by_role('button',name='Nothing new to add').is_disabled()
        chk('Re-importing the same email shows "Already added" and adds nothing','Already added' in t and dis,t[:160])
        await pg.get_by_role('button',name='Cancel',exact=True).click()
        # a second confirmation for the same booked hotel and dates is never a silent replacement
        await read(SECOND);t=await pg.inner_text('.exr');ck=await E("document.querySelector('.exr .exi input').checked")
        chk('A different confirmation for an already-booked hotel is flagged and left unticked','already booked' in t and 'nothing is replaced' in t and not ck,t[:220])
        await pg.locator('.exr .exi input').check();await pg.get_by_role('button',name='Add 1 to trip').click();await pg.wait_for_timeout(400)
        r=await E("[...document.querySelectorAll('article.stay')].map(a=>a.innerText.match(/KYT48213|ZZ99881|Not booked yet/)?.[0]||'')")
        chk('If the traveler adds it anyway, both stays are kept and the original booking is untouched','KYT48213' in r and 'ZZ99881' in r and len(r)==3,str(r))
        await pg.locator('.inbox').get_by_role('button',name='Undo').click();await pg.wait_for_timeout(400)
        r=await E("[...document.querySelectorAll('article.stay')].map(a=>a.innerText.match(/KYT48213|ZZ99881|Not booked yet/)?.[0]||'')")
        chk('Undo removes that import',len(r)==2 and 'ZZ99881' not in r,str(r))
        # different hotel, overlapping dates
        await read(OTHER);t=await pg.inner_text('.exr');ck=await E("document.querySelector('.exr .exi input').checked")
        chk('A different hotel on the same nights asks for a review and starts unticked','Overlaps Hotel The Celestine Kyoto Gion' in t and not ck,t[:200])
        await pg.get_by_role('button',name='Cancel',exact=True).click()
        # adjacent
        await read(ADJ);t=await pg.inner_text('.exr');ck=await E("document.querySelector('.exr .exi input').checked")
        chk('A stay that ends on the day the next begins is not treated as an overlap','Review' not in t and 'Overlaps' not in t and ck,t[:200])
        await pg.get_by_role('button',name='Cancel',exact=True).click()
        # Undo of the attach
        await pg.fill('#mail',MAIL)
        r0=await E("[...document.querySelectorAll('article.stay')].some(a=>/KYT48213/.test(a.innerText))")
        await pg.keyboard.press('Escape');await E("document.querySelector('.tbtn[title^=\"Undo\"]').click()");await pg.wait_for_timeout(400)
        r1=await E("[...document.querySelectorAll('article.stay')].some(a=>/KYT48213/.test(a.innerText))")
        chk('Undo turns the booked stay back into a planned one',r0 and not r1)
        # AI reading goes through the same review: the fake AI returns a Lisbon booking with no stay code
        await read('Any booking email',ai=True);t=await pg.inner_text('.exr')
        chk('AI reading uses the same review list, with missing fields shown','read by AI' in t and 'Missing: code' in t,t[:200])
        await pg.get_by_role('button',name='Cancel',exact=True).click()
        await read('Any booking email',ai=True);await pg.get_by_role('button',name='Add 2 to trip').click();await pg.wait_for_timeout(400)
        await read('Any booking email',ai=True);t=await pg.inner_text('.exr')
        chk('Re-importing the same flight through AI is marked "Already added"',t.count('Already added')>=1,t[:200])
        chk('No errors',not errs,str(errs[:2]))
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
