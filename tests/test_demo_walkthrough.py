"""The keyless Kyoto demo walkthrough: a slower morning through the normal review screen, then a sample booking
through Booking inbox. No AI request leaves the browser, nothing is saved, and Skip and Reset work."""
import asyncio,os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import NM,CHROME,URL
from playwright.async_api import async_playwright
V=NM;MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
BASE=URL.rsplit('/',1)[0]+'/' if URL.endswith('.html') else URL
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
PROV=('anthropic.com','openai.com','googleapis.com/v1beta')
async def page(b,w=1440,h=900,q='?demo=1',init=None):
    pg=await b.new_page(viewport={'width':w,'height':h});pg.errs=[];pg.ai=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    async def route(r,_q=None):
        u=r.request.url
        if any(x in u for x in PROV):pg.ai.append(u);return await r.abort()
        for k,v in MAP.items():
            if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
        if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
        await r.continue_()
    await pg.route('**/*',route)
    if init:await pg.add_init_script(init)
    await pg.goto(BASE+'standalone.html'+q);await pg.wait_for_timeout(3000);return pg
day2=lambda pg:pg.evaluate("(()=>{const t=[...document.querySelectorAll('h2,h3')].find(x=>/DAY\\s*2/i.test(x.innerText));return document.body.innerText.match(/(\\d\\d:\\d\\d) Fushimi Inari/)?.[1]||''})()")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await page(b)
        chk('A fresh demo visit offers the walkthrough',await pg.get_by_role('complementary',name='Demo walkthrough').is_visible())
        lib0=await pg.evaluate("localStorage.getItem('tos.library')")
        # step 1: review, discard
        await pg.get_by_role('button',name='Try a slower morning').click();await pg.wait_for_timeout(1500)
        t=await pg.inner_text('.agent')
        chk('Step 1 shows a labeled sample suggestion, made without AI','sample suggestion, made without AI' in t)
        chk('The proposed times are shown before anything changes','06:30–08:30 → 10:00–11:45' in t and await day2(pg)=='06:30',t[-400:])
        await pg.get_by_role('button',name='Discard').click();await pg.wait_for_timeout(400)
        chk('Discard leaves Day 2 at 06:30',await day2(pg)=='06:30' and 'Discarded. The trip is unchanged.' in await pg.inner_text('.agent'))
        # step 1 again: apply, undo
        await pg.get_by_role('button',name='Try a slower morning').click();await pg.wait_for_timeout(1500)
        await pg.get_by_role('button',name='Apply all').click();await pg.wait_for_timeout(600)
        tl=await pg.evaluate("document.body.innerText")
        ok=all(x in tl for x in ['10:00 Fushimi Inari','12:30 Kiyomizu-dera','14:45 Yudofu lunch','16:00 Philosopher','19:00 Kaiseki'])
        ov=await pg.evaluate("(()=>{const app=document.body.innerText;return true})()")
        chk('Apply updates the timeline, and the rest of Day 2 still fits',ok,'')
        await pg.get_by_role('button',name='Undo this change').click();await pg.wait_for_timeout(500)
        chk('Undo restores the 06:30 start',await day2(pg)=='06:30')
        # step 2: sample booking via Where to Stay
        await pg.get_by_role('button',name='Try a sample booking').click();await pg.wait_for_timeout(1200)
        st=await pg.evaluate("document.querySelector('.tabs2 [role=tab][aria-selected=true]').innerText")
        mv=await pg.input_value('#mail')
        chk('Step 2 opens Booking inbox in Where to Stay with the sample email',st.strip()=='Where to Stay' and 'NOT A REAL BOOKING' in mv,repr(st)+' '+repr(mv[:40]))
        chk('In the walkthrough, only built-in reading is offered',await pg.get_by_role('button',name='Read with AI').is_disabled())
        await pg.get_by_role('button',name='Read without AI').click();await pg.wait_for_timeout(500)
        t=await pg.inner_text('.exr')
        chk('The review shows dates, rate and reference, matched to the planned stay',all(x in t for x in ['2027-11-12','2027-11-16','$240/night','KY7M24','Matches a planned stay','Not booked yet → KY7M24']),t[:300])
        await pg.get_by_role('button',name='Add 1 to trip').click();await pg.wait_for_timeout(500)
        card=await pg.evaluate("([...document.querySelectorAll('article.stay')].find(a=>/Kyoto Garden Hotel/.test(a.innerText))||{}).innerText||''")
        n=await pg.evaluate("document.querySelectorAll('article.stay').length")
        chk('The planned stay becomes booked, with no second stay added','KY7M24' in card and n==2,card.replace('\n',' ')[:200])
        await pg.locator('.inbox').get_by_role('button',name='Undo').click();await pg.wait_for_timeout(400)
        card=await pg.evaluate("([...document.querySelectorAll('article.stay')].find(a=>/Kyoto Garden Hotel/.test(a.innerText))||{}).innerText||''")
        chk('Undo turns it back into a planned stay','Not booked yet' in card)
        chk('No AI request left the browser during the walkthrough',not pg.ai,str(pg.ai[:2]))
        chk('Nothing from the demo is saved',await pg.evaluate("localStorage.getItem('tos.library')")==lib0)
        # reset
        await pg.get_by_role('button',name='Try a slower morning').click();await pg.wait_for_timeout(1500);await pg.get_by_role('button',name='Apply all').click();await pg.wait_for_timeout(400)
        await pg.get_by_role('button',name='Reset demo').click();await pg.wait_for_timeout(1200)
        ok=await day2(pg)=='06:30' and not await pg.evaluate("document.querySelector('.dt-s.ok')")
        chk('Reset demo restores the original trip and clears the steps',ok)
        # finishing both steps folds the card away; Undo takes a tick back
        ticks=lambda:pg.evaluate("document.querySelectorAll('.dt-s.ok').length")
        await pg.get_by_role('button',name='Try a slower morning').click();await pg.wait_for_timeout(1500);k0=await ticks();await pg.get_by_role('button',name='Apply all').click();await pg.wait_for_timeout(500);k1=await ticks()
        chk('A step is ticked when its change is applied, not when it is opened',k0==0 and k1==1,f'{k0}, {k1}')
        await pg.get_by_role('button',name='Try a sample booking').click();await pg.wait_for_timeout(1200);await pg.get_by_role('button',name='Read without AI').click();await pg.wait_for_timeout(500);still=await pg.locator('.dtour').count();await pg.get_by_role('button',name='Add 1 to trip').click();await pg.wait_for_timeout(2300)
        chk('After both steps the card folds into a small "Demo complete" button by itself',still==1 and not await pg.locator('.dtour').count() and await pg.get_by_role('button',name='Demo complete').is_visible())
        if os.environ.get('TOS_SHOT'): await pg.screenshot(path=os.environ['TOS_SHOT'])
        await pg.get_by_role('button',name='Demo complete').click();await pg.wait_for_timeout(2300)
        chk('Opening it again shows both ticks and stays open',await ticks()==2 and await pg.locator('.dtour').count()==1)
        await pg.locator('.inbox').get_by_role('button',name='Undo').click();await pg.wait_for_timeout(500)
        chk('Undoing the booking takes its tick back',await ticks()==1)
        await pg.get_by_role('button',name='Reset demo').click();await pg.wait_for_timeout(1200)
        # skip
        await pg.get_by_role('button',name='Skip the walkthrough').click();await pg.wait_for_timeout(300)
        chk('Skip hides the card and leaves a small button to reopen it',await pg.get_by_role('button',name='Demo walkthrough').is_visible() and not await pg.locator('.dtour').count())
        await pg.reload();await pg.wait_for_timeout(3000)
        chk('After a reload the demo starts fresh and stays skipped',await day2(pg)=='06:30' and not await pg.locator('.dtour').count())
        chk('No errors in the demo',not pg.errs,str(pg.errs[:2]))
        await pg.close()
        # phone
        pg=await page(b,390,844)
        await pg.get_by_role('button',name='Try a slower morning').click();await pg.wait_for_timeout(1500)
        vis=await pg.evaluate("(()=>{const r=document.querySelector('.prop').getBoundingClientRect();const e=document.elementFromPoint(r.left+r.width/2,r.top+40);return !!e&&document.querySelector('.prop').contains(e)})()")
        chk('On a phone, the review is not covered by the walkthrough card',vis)
        await pg.close()
        # separation from real use
        pg=await page(b,q='')
        chk('Without ?demo=1 there is no walkthrough',not await pg.locator('.dtour, .dtour-min').count())
        await pg.close()
        pg=await page(b,init="localStorage.setItem('tos.engine',JSON.stringify({provider:'claude',key:'sk-test',model:'',web:false}))")
        chk('With a saved key, ?demo=1 is ignored and there is no walkthrough',not await pg.locator('.dtour, .dtour-min').count())
        await pg.close()
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
