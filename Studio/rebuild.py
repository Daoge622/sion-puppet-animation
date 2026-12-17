"""Rebuild previews, all 4 exports, QA sheets and gallery. Existing films stay unless --replace is explicit."""
from pathlib import Path
import os,sys,json,subprocess,argparse
os.chdir(Path(__file__).resolve().parent)
parser=argparse.ArgumentParser()
parser.add_argument('keys',nargs='+',help='all or two-digit keys')
parser.add_argument('--replace',action='store_true',help='replace the four existing films for the selected keys')
a=parser.parse_args()
def call(script,*args):
 subprocess.run([sys.executable,'-u',script+'.py',*args],check=True)
shots=json.loads(Path('scenes.json').read_text())
keys=[s['key'] for s in shots] if a.keys==['all'] else a.keys
for k in keys:
 scene=next(s for s in shots if s['key']==k)
 name=k+'_'+scene['name']
 if not a.replace and any(Path('../Films',name).glob(name+'_*')):
  print('Existing output, skipped',k,'use --replace to refresh',flush=True);continue
 call('render',k,*(['--replace'] if a.replace else []))
 call('audit',k)
 call('stills',k)
 call('coverage',k)
 call('closeups',k,'--refresh')
 call('reproduce',k)
if all((Path('../Review',s['key']+'_'+s['name'])/'art.json').exists() for s in shots):
 call('gallery')
