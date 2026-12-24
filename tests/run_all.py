"""Runs every Travel OS check in turn and prints one summary line per file."""
import glob,os,re,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__))
files=sorted(glob.glob(os.path.join(HERE,'test_*.py')))
runs=[(f,'1440','900') for f in files]
runs+=[(f,'390','844') for f in files if f.endswith('test_agent_trip_check_inbox.py')]  # also at phone size
total=passed=crashed=0
for f,w,h in runs:
    r=subprocess.run([sys.executable,f,w,h],capture_output=True,text=True,timeout=600)
    p=len(re.findall(r'^(PASS|ok)\b',r.stdout,re.M));x=len(re.findall(r'^FAIL',r.stdout,re.M))
    total+=p+x;passed+=p
    if r.returncode: crashed+=1
    print(f"{'OK  ' if x==0 and r.returncode==0 else 'FAIL'} {os.path.basename(f)+(' (phone)' if w=='390' else ''):42} {p}/{p+x}{'  stopped early: '+r.stderr.strip().splitlines()[-1][:160] if r.returncode and r.stderr.strip() else ''}",flush=True)
    for l in re.findall(r'^FAIL.*',r.stdout,re.M): print('     '+l[:220],flush=True)
print(f"\n{passed} of {total} checks passed"+(f', {crashed} file(s) stopped early' if crashed else ''))
sys.exit(0 if passed==total and not crashed else 1)
