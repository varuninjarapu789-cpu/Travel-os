"""Checks every relative link, heading anchor and image in the repository's Markdown files,
and that the live demo's entry point still opens the demo. Run: python3 tools/check_links.py"""
import os,re,subprocess,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[]
def anchors(md):
    md=re.sub(r'```.*?```','',md,flags=re.S);out={}
    ids=set(re.findall(r'(?:id|name)="([^"]+)"',md))
    for h in re.findall(r'^#{1,6} (.+)$',md,re.M):
        h=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',h);a=re.sub(r'[^\w\- ]','',h.strip().lower()).replace(' ','-')
        n=out.get(a,0);out[a]=n+1;ids.add(f'{a}-{n}' if n else a)
    return ids
files=subprocess.check_output(['git','ls-files','-co','--exclude-standard'],cwd=ROOT,text=True).split('\n')
files=[f for f in files if f and os.path.exists(os.path.join(ROOT,f))];used=set();count=0
for f in files:
    if not f.endswith('.md'):continue
    p=os.path.join(ROOT,f);s=open(p,encoding='utf-8').read()
    s=re.sub(r'<!--.*?-->','',re.sub(r'```.*?```','',s,flags=re.S),flags=re.S)
    for l in re.findall(r'\]\(([^)\s]+)\)',s)+re.findall(r'(?:href|src)="([^"]+)"',s):
        if l.startswith(('http','mailto:')):continue
        count+=1;path,_,frag=l.partition('#');t=os.path.normpath(os.path.join(os.path.dirname(p),path)) if path else p
        if not os.path.exists(t):bad.append(f'{f}: missing {l}');continue
        used.add(os.path.relpath(t,ROOT))
        if frag and t.endswith('.md') and frag not in anchors(open(t,encoding='utf-8').read()):bad.append(f'{f}: no heading for {l}')
for f in files:
    if f.startswith('screenshots/') and f not in used:bad.append(f'{f}: not used by any page')
if 'src/standalone.html?demo=1' not in open(os.path.join(ROOT,'index.html')).read():bad.append('index.html no longer opens the live demo')
print('\n'.join(bad));print(f'{count} links checked, {len(bad)} problem(s)');sys.exit(1 if bad else 0)
