from pathlib import Path
import sys,os,subprocess,time,concurrent.futures as cf,json
folder=Path(__file__).resolve().parent
os.chdir(folder.parent/'Studio')
def call(name,script,parameters):
 with open(folder/(name+'.log'),'w',encoding='utf8') as out:
  result=subprocess.run([sys.executable,'-u',script+'.py']+parameters,stdout=out,stderr=subprocess.STDOUT)
 print(name,'pass' if result.returncode==0 else 'failed',time.strftime('%H:%M:%S'),flush=True)
 return result.returncode
def update(k):
 scene=next(s for s in json.load(open('scenes.json')) if s['key']==k)
 d=Path('../Films',k+'_'+scene['name'])
 outputs=[p.stat().st_mtime_ns for p in d.iterdir() if '.partial.' not in p.name]
 input_mtime=max(p.stat().st_mtime_ns for p in [Path('surface.frag'),Path(k,'choreography.py'),Path(k,'controls.json')])
 if len(outputs)!=4 or min(outputs)<input_mtime:
  print('render',k,time.strftime('%H:%M:%S'),flush=True)
  if call('pass_'+k,'render',[k,'--replace']): return False
 else:print('current',k,flush=True)
 return True
keys=sys.argv[1:] or ['31','32']+[f'{i:02d}' for i in range(1,31)]
with cf.ThreadPoolExecutor(max_workers=1) as pool:
 audit={}
 for k in keys:
  if update(k):audit[k]=pool.submit(call,'verify_'+k,'audit',[k])
 results=[k for k in keys if k not in audit or audit[k].result()]
 print('failed:',results,flush=True)

