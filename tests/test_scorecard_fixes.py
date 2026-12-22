"""v22 fixes found by the AI scorecard: sample-trip overlap, nights without a stay, free time,
day swaps done by the app, the agent's day and trip-length guard, and avoiding long drives."""
import asyncio,json
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e: errs.append(str(e)))
        async def route(r,_req=None):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.onboarded','true')")
        await pg.goto(URL);await pg.wait_for_timeout(3000);E=pg.evaluate
        ai="await window.claude.use('sample')"
        # 1 sample trips
        bad=await E("PRESETS.filter(p=>!noOverlap(normalize(p))).map(p=>p.id)")
        chk('No sample trip has overlapping times',bad==[],str(bad))
        # 2 nights without a stay
        r=await E("""(()=>{const t=normalize(PRESETS.find(p=>p.id==='p-kyoto'));const d0=t.depart;
          t.stays=[{name:'A',area:'',nightly:200,checkin:d0,checkout:addDays(d0,2),code:''},{name:'B',area:'',nightly:150,checkin:addDays(d0,3),checkout:addDays(d0,t.days-1),code:'BK1'}];
          const f=fillStayGaps(t);const b=bookStat(f);return{need:b.need,cov:b.covered,A:f.stays[0].checkout,B:f.stays[1].checkin,want:addDays(d0,3),bin:addDays(d0,3)}})()""")
        chk('Every night gets a stay by extending the stay before the gap',r['cov']==r['need'] and r['A']==r['want'],json.dumps(r))
        chk('A booked stay is never moved',r['B']==r['bin'])
        # 3 free time
        r=await E("""(()=>{const t=normalize(PRESETS.find(p=>p.id==='p-kyoto'));t.itinerary.forEach((d,i)=>{d.blocks=d.blocks.filter(b=>b[2]!=='buffer')});
          const f=addFreeTime(t);const mid=f.itinerary.slice(1,-1);const ft=mid.flatMap(d=>d.blocks.filter(b=>b[3]==='Free time'));
          return{mid:mid.length,withRest:mid.filter(d=>d.blocks.some(b=>b[2]==='buffer')).length,inHours:ft.every(b=>mins(b[0])>=540&&mins(b[1])<=1260),ok:noOverlap(f),first:JSON.stringify(f.itinerary[0])===JSON.stringify(t.itinerary[0])}})()""")
        chk('Middle days with a gap get a free-time block',r['withRest']>=r['mid']-1,json.dumps(r))
        chk('Free time stays between 9am and 9pm, with no overlaps',r['inHours'] and r['ok'])
        chk('Arrival and departure days are left alone',r['first'])
        # 4 swap without AI
        r=await E(f"""(async()=>{{window.__prompts=[];const t=normalize(PRESETS.find(p=>p.id==='p-patagonia'));const res=await agentCall({ai},t,'Swap Day 2 and Day 3');
          return{{a:res.trip.itinerary[1].title===t.itinerary[2].title&&res.trip.itinerary[2].title===t.itinerary[1].title,n:window.__prompts.length,s:res.summary,len:res.trip.days===t.days}}}})()""")
        chk('"Swap Day 2 and Day 3" is done by the app, with no AI call',r['a'] and r['n']==0 and r['len'],json.dumps(r))
        # 5 wrong day: first reply edits Day 4, retry edits Day 3
        r=await E(f"""(async()=>{{window.__prompts=[];let n=0;window.__agentReply=(t,req)=>{{n++;const k=n===1?3:2;const d=t.itinerary[k];return{{steps:[],changes:{{itinerary:{{[k+1]:{{...d,blocks:[['10:00','12:00','explore','Museum']]}}}}}},summary:'ok'}}}};
          const t=normalize(PRESETS.find(p=>p.id==='p-iceland'));const res=await agentCall({ai},t,'It is forecast to rain all day on Day 3. Re-plan Day 3 with indoor options.');window.__agentReply=null;
          return{{n,d3:res.trip.itinerary[2].blocks[0][3],d4:sameDay(res.trip.itinerary[3],t.itinerary[3]),retry:/Change only Day 3/.test(window.__prompts.at(-1))}}}})()""")
        chk('Edit on the wrong day triggers one retry that fixes Day 3',r['n']==2 and r['d3']=='Museum' and r['d4'] and r['retry'],json.dumps(r))
        # 6 wrong day twice: other days are put back
        r=await E(f"""(async()=>{{window.__agentReply=(t,req)=>{{const d=t.itinerary[3];return{{steps:[],changes:{{itinerary:{{'4':{{...d,blocks:[['10:00','12:00','explore','Museum']]}}}}}},summary:'ok'}}}};
          const t=normalize(PRESETS.find(p=>p.id==='p-iceland'));const res=await agentCall({ai},t,'Re-plan Day 3 with indoor options');window.__agentReply=null;
          return{{d4:sameDay(res.trip.itinerary[3],t.itinerary[3])}}}})()""")
        chk('If the retry also edits the wrong day, that edit is undone',r['d4'])
        # 7 trip length
        r=await E(f"""(async()=>{{let n=0;window.__agentReply=(t,req)=>{{n++;if(n===1){{t.itinerary=t.itinerary.slice(0,-1);t.days=t.itinerary.length;return{{steps:[],trip:t,summary:'Removed Nara'}}}}t.itinerary[2].blocks=t.itinerary[2].blocks.filter(b=>!/nara/i.test(b[3]));return{{steps:[],trip:t,summary:'Removed Nara'}}}};
          const t=normalize(PRESETS.find(p=>p.id==='p-kyoto'));const res=await agentCall({ai},t,'Remove Nara from the trip');window.__agentReply=null;return{{n,days:res.trip.days,want:t.days}}}})()""")
        chk('An unrequested change to the trip length is retried and kept at the same length',r['n']==2 and r['days']==r['want'],json.dumps(r))
        r=await E(f"""(async()=>{{let n=0;window.__agentReply=(t,req)=>{{n++;t.itinerary=t.itinerary.slice(0,-1);t.days=t.itinerary.length;return{{steps:[],trip:t,summary:'Shortened'}}}};
          const t=normalize(PRESETS.find(p=>p.id==='p-kyoto'));const res=await agentCall({ai},t,'Cut one day from the trip');window.__agentReply=null;return{{n,days:res.trip.days,want:t.days-1}}}})()""")
        chk('A requested length change goes through with no retry',r['n']==1 and r['days']==r['want'],json.dumps(r))
        # 8 day numbers
        pr=await E("""(async()=>{window.__prompts=[];const t=normalize(PRESETS.find(p=>p.id==='p-kyoto'));await agentCall(await window.claude.use('sample'),t,'Add a slow morning to every day').catch(()=>0);return window.__prompts.at(-1)})()""")
        chk('The agent is told to number days the way travelers do','Day 1 is "1"' in pr)
        # 9 long drives
        r=await E(f"""(async()=>{{window.__prompts=[];window.__buildReply=()=>({{trip:{{title:'Iceland',region:'Iceland',mood:'alpine',stops:[{{name:'Keflavik',code:'KEF',lat:63.98,lon:-22.6,kind:'hub'}},{{name:'Reykjavik',lat:64.14,lon:-21.94,kind:'stay'}},{{name:'Vik',lat:63.42,lon:-19.0,kind:'stay'}}]
          ,itinerary:[{{title:'Arrive',stop:0,blocks:[['08:00','10:00','transit','Land']]}},{{title:'South',stop:2,blocks:[['09:00','11:30','transit','Drive to Vik'],['12:00','14:00','explore','Black sand beach']]}},{{title:'Back',stop:1,blocks:[['09:00','10:00','explore','Walk'],['14:00','16:30','transit','Return to Reykjavik']]}},{{title:'Home',stop:0,blocks:[['09:00','10:00','transit','Fly home']]}}],budget:{{flights:900,food:300}},tz:0,tzName:'Atlantic/Reykjavik'}}}});
          window.__agentReply=(t,req)=>({{steps:[],trip:t,summary:'ok'}});
          await buildTrip({ai},{{q:'Reykjavik',start:addDays(ymd(new Date()),60),D:4,people:'Couple',fname:'Boston',code:'BOS',tripType:'round',budget:''}},{{id:'x',prefs:'Avoid long drives'}});window.__buildReply=null;window.__agentReply=null;
          const fx=window.__prompts.find(x=>/AI travel agent/.test(x))||'';return{{asked:/avoid long drives/.test(fx),d2:/Day 2/.test(fx)&&/150 minutes/.test(fx),d3:/Day 3/.test(fx)}}}})()""")
        chk('With "Avoid long drives", drives over 2 hours on middle days are sent back to be fixed',r['asked'] and r['d2'] and r['d3'],json.dumps(r))
        chk('No errors',not errs,str(errs[:2]))
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
