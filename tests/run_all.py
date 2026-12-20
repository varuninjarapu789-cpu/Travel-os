"""Runs every Travel OS check in turn and prints one summary line per file."""
import glob,os,re,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__))
files=sorted(glob.glob(os.path.join(HERE,'test_*.py')))
total=passed=0
for f in files:
    r=subprocess.run([sys.executable,f,'1440','900'],capture_output=True,text=True,timeout=600)
    p=len(re.findall(r'^(PASS|ok)\b',r.stdout,re.M));x=len(re.findall(r'^FAIL',r.stdout,re.M))
    total+=p+x;passed+=p
    print(f"{'OK  ' if x==0 and r.returncode==0 else 'FAIL'} {os.path.basename(f):38} {p}/{p+x}")
print(f'\n{passed} of {total} checks passed')
sys.exit(0 if passed==total else 1)
