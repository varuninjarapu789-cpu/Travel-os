"""Shared settings for the Travel OS browser tests. Override any of these with environment variables."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'src')
FAKE_CLAUDE=os.path.join(HERE,'fake_claude.js')
FIXTURES=os.path.join(HERE,'fixtures')
NM=os.environ.get('NODE_MODULES',os.path.join(HERE,'node_modules'))+'/'
CHROME=os.environ.get('CHROME') or None
BASE_URL=os.environ.get('TOS_URL','http://localhost:8765/')
URL=BASE_URL+'index.html'
OUT=os.environ.get('TOS_OUT',os.path.join(HERE,'output'))
BASELINE=os.path.join(HERE,'baseline')
os.makedirs(OUT,exist_ok=True)
