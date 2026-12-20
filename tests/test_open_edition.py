import asyncio,json
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
R=[]
def chk(n,ok,x=''):R.append(ok);print(('PASS ' if ok else 'FAIL ')+n,x)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        # canned answers from the fake Claude
        hp=await b.new_page();await hp.goto(BASE_URL+'coast.txt');await hp.add_script_tag(path=FAKE_CLAUDE)
        async def canned(prompt):return await hp.evaluate('async p=>{const s=await window.claude.use("sample");return await s.json(p,{})}',prompt)
        calls=[]
        for prov,host in [('gemini','generativelanguage.googleapis.com'),('openai','api.openai.com'),('claude','api.anthropic.com')]:
            pg=await b.new_page(viewport={'width':1440,'height':900});errs=[];pg.on('pageerror',lambda e: errs.append(str(e)))
            async def route(r,_req=None,prov=prov):
                u=r.request.url
                for k,v in MAP.items():
                    if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
                if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
                if any(h in u for h in ['generativelanguage','api.openai.com','api.anthropic.com']):
                    if r.request.method=='OPTIONS':return await r.fulfill(status=204,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'POST'})
                    body=json.loads(r.request.post_data);hd=r.request.headers;calls.append((prov,u,hd,body))
                    prompt=body.get('input') or (body.get('messages') or [{}])[0].get('content') or body['contents'][0]['parts'][0]['text']
                    ans=await canned(prompt);txt='Here you go:\n```json\n'+json.dumps(ans)+'\n```'
                    if prov=='openai':res={'output':[{'type':'web_search_call'},{'type':'message','content':[{'type':'output_text','text':txt}]}]}
                    elif prov=='gemini':res={'candidates':[{'content':{'parts':[{'text':txt}]}}]}
                    else:res={'content':[{'type':'server_tool_use'},{'type':'text','text':txt}],'stop_reason':'end_turn'}
                    return await r.fulfill(status=200,body=json.dumps(res),headers={'content-type':'application/json','access-control-allow-origin':'*'})
                await r.continue_()
            await pg.route('**/*',route);await pg.add_init_script("localStorage.setItem('tos.onboarded','true');localStorage.setItem('tos.guided','1')")
            await pg.goto(BASE_URL+'standalone.html');await pg.wait_for_timeout(2500);T=pg.locator
            chk(f'[{prov}] AI settings open on first visit',await T('.eng-ov').count()==1)
            chk(f'[{prov}] No sign-in screen in the open edition',await T('.gate').count()==0)
            await T('.eng .seg button',has_text={'gemini':'Gemini','openai':'GPT','claude':'Claude'}[prov]).click()
            await T('#eng-key').fill('test-key-123');await T('.eng .go').click();await pg.wait_for_timeout(2500)
            chk(f'[{prov}] Pill shows the chosen AI',{'gemini':'Gemini','openai':'GPT','claude':'Claude'}[prov] in await T('.eng-pill').inner_text())
            await T('#d-to').fill('Tokyo');await pg.keyboard.press('Escape');await T('.forgeb').click();await pg.wait_for_timeout(6000)
            c=[x for x in calls if x[0]==prov]
            chk(f'[{prov}] Request went to {host}',bool(c) and host in c[0][1])
            if c:
                hd=c[0][2]
                keyok={'gemini':hd.get('x-goog-api-key')=='test-key-123','openai':hd.get('authorization')=='Bearer test-key-123','claude':hd.get('x-api-key')=='test-key-123'}[prov]
                chk(f'[{prov}] Key sent only in the header, not the address',keyok and 'test-key-123' not in c[0][1])
            chk(f'[{prov}] Answer read: destination ideas shown',await T('.aph').count()>0,str(await T('.aph').count()))
            await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
            await pg.keyboard.press('3');await pg.wait_for_timeout(800);n0=len(calls)
            await T('.facts .btn',has_text='Get fun facts').click();await pg.wait_for_timeout(3000)
            fc=[x for x in calls[n0:] if 'fun facts' in json.dumps(x[3])]
            tools=json.dumps(fc[0][3].get('tools',[])) if fc else ''
            chk(f'[{prov}] Web search switched on for fun facts',{'gemini':'google_search','openai':'"web_search"','claude':'web_search_20250305'}[prov] in tools,tools[:80])
            ft=await T('.facts').inner_text();chk(f'[{prov}] Fun facts shown with sources','deer' in ft and await T('.facts a',has_text='Source').count()>=1)
            await pg.wait_for_timeout(1500);st=await pg.evaluate("localStorage.getItem('tos.localdb')||''");chk(f'[{prov}] Trip saved in this browser','deer' in st or 'Kyoto' in st)
            chk(f'[{prov}] No errors',not errs,str(errs[:2]));await pg.close()
        print('TOTAL',sum(R),'/',len(R));await b.close()
asyncio.run(main())
