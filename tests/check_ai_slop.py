import asyncio,re,json,collections
from playwright.async_api import async_playwright
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import FAKE_CLAUDE,NM,CHROME,URL,BASE_URL,OUT,BASELINE,SRC,FIXTURES
V=NM
MAP={'three.min.js':V+'three/build/three.min.js','react.production.min.js':V+'react/umd/react.production.min.js','react-dom.production.min.js':V+'react-dom/umd/react-dom.production.min.js'}
WORDS=r"\b(seamless(ly)?|elevate[sd]?|unlock(s|ed)?|curated|delve|leverag(e|ed|ing)|utiliz(e|ed|ing)|empower(s|ed)?|robust|cutting[- ]edge|game[- ]chang\w*|effortless(ly)?|dive (in|into)|embark|tapestry|vibrant|bustling|nestled|immers(e|ive)|unforgettable|world[- ]class|breathtaking|must[- ]see|ultimate|AI[- ]powered|magic(al)?|supercharge\w*|revolutioni\w*|next[- ]level|in today's|whether you're|look no further|hidden gem|stunning|spearhead\w*|orchestrat\w*|champion(ed)?|dynamic|synerg\w*)\b"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=swiftshader'])
        pg=await b.new_page(viewport={'width':1440,'height':900})
        async def route(r):
            u=r.request.url
            for k,v in MAP.items():
                if u.endswith(k): return await r.fulfill(path=v,content_type='application/javascript')
            if 'fonts.' in u: return await r.fulfill(body='',content_type='text/css')
            await r.continue_()
        await pg.route('**/*',route);await pg.add_init_script(path=FAKE_CLAUDE);await pg.add_init_script("localStorage.setItem('tos.guided','1')")
        await pg.goto(URL);await pg.wait_for_timeout(3500)
        T=pg.locator;texts={}
        COLLECT="""()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_ELEMENT);let n;while(n=w.nextNode()){const r=n.getBoundingClientRect();if(!r.width||!r.height)continue;const cs=getComputedStyle(n);if(cs.visibility==='hidden'||cs.opacity==='0')continue;
          const own=[...n.childNodes].filter(c=>c.nodeType===3).map(c=>c.textContent).join('').trim();if(!own)continue;
          out.push({t:own.slice(0,140),tag:n.tagName,upper:cs.textTransform==='uppercase'||(own.length>3&&own===own.toUpperCase()&&/[A-Z]{3}/.test(own)),mono:/mono|courier/i.test(cs.fontFamily),fs:parseFloat(cs.fontSize),ls:parseFloat(cs.letterSpacing)||0,btn:!!n.closest('button,a')})}return out}"""
        async def grab(name):texts[name]=await pg.evaluate(COLLECT)
        await grab('onboarding');await T('#ob-home').fill('Boston');await T('.mcard .btn.gold').click();await pg.wait_for_timeout(600)
        await grab('discover')
        await T('#d-to').fill('Lisbon');await pg.keyboard.press('Escape');await T('.forgeb').click();await pg.wait_for_timeout(1500);await grab('explore results')
        await T('.tb .swb').first.click();await pg.wait_for_timeout(300);await grab('trip menu')
        await T('.swi',has_text='Kyoto').locator('button').first.click();await pg.wait_for_timeout(2500)
        for k,n in [('1','itinerary'),('2','stays'),('3','gems & events'),('4','transport'),('5','budget & visa')]:
            await pg.keyboard.press(k);await pg.wait_for_timeout(1500);await grab(n)
        await pg.keyboard.press('h');await pg.wait_for_timeout(500);await grab('trip check');await pg.keyboard.press('Escape')
        await pg.keyboard.press('Meta+k');await pg.wait_for_timeout(300);await T('#agent-q').fill('Keep hotels under $250/night');await T('.agf .go').click();await pg.wait_for_timeout(1500);await grab('agent');await pg.keyboard.press('Escape')
        await T('body').click(position={'x':700,'y':400});await pg.keyboard.press('c');await pg.wait_for_timeout(600);await grab('compare')
        await pg.keyboard.press('q');await pg.wait_for_timeout(600);await grab('quality')
        await b.close()
    # analyse
    css=open(os.path.join(SRC,'index.html')).read();src=open(os.path.join(SRC,'app.jsx')).read()
    seen=set();hits=collections.defaultdict(list)
    for scr,items in texts.items():
        for it in items:
            t=it['t'];key=(t,)
            if key in seen: continue
            seen.add(key)
            for m in re.finditer(WORDS,t,re.I): hits['buzzwords'].append(f"[{scr}] {m.group(0)!r} in “{t[:80]}”")
            if t.count(' · ')>=2: hits['dot-joined meta strings (A · B · C)'].append(f"[{scr}] {t[:90]}")
            if re.search(r"\w+ — \w",t) and len(t)<60: hits['“Word — fragment” labels'].append(f"[{scr}] {t[:80]}")
            if it['btn'] and re.search(r"(→|->)\s*$",t): hits['→ appended to buttons/links'].append(f"[{scr}] {t[:60]}")
            if it['upper'] and len(t)>3 and not re.fullmatch(r"[A-Z]{3}( · [A-Z]{3})?|[A-Z0-9 +()&,.-]{1,5}",t): hits['ALL-CAPS labels'].append(f"[{scr}] {t[:60]}")
            if it['mono'] and it['fs']<=12.5: hits['small monospace labels'].append(f"[{scr}] {t[:50]}")
            if re.search(r"!\s*$",t) and not it['btn']: hits['exclamation copy'].append(f"[{scr}] {t[:80]}")
            if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]",t): hits['emoji used as icons'].append(f"[{scr}] {t[:40]}")
    hits['CSS: text-transform:uppercase rules'].append(str(len(re.findall(r"text-transform:\s*uppercase",css))))
    hits['CSS: near-black tints #0B0B0B/#111'].append(str(len(re.findall(r"#0B0B0B|#111\b|#111111",css,re.I))))
    hits['CSS: decorative gradient fills'].append(str(len(re.findall(r"linear-gradient\(",css))))
    hits['CSS: terracotta #D97757'].append(str(len(re.findall(r"#D97757",css,re.I))))
    hits['Eyebrow (Kick) labels in source'].append(str(src.count('<Kick>')))
    for k,v in hits.items():
        print(f"\n## {k}: {len(v) if not v[0].isdigit() else v[0]}")
        if not v[0].isdigit():
            for x in v[:14]: print('  ',x)
            if len(v)>14: print('   … +',len(v)-14)
asyncio.run(main())
