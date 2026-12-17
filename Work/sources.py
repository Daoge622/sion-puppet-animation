from pathlib import Path
import sys,os
sys.path.insert(0,str(Path.cwd()))
from intake import *
src=Path('D:/Puppet_Animation_Batch_22')
def pixels(data):
 im=Image.open(io.BytesIO(data)).convert('RGBA')
 return im.size,hashlib.sha256(im.tobytes()).digest()
def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
db={}
for r in json.load(open('scenes.json')):
 k=r['key'];d=Path(k);p=src/(r['name']+suffix)
 read=pack(p)
 info,files=inspect(read)
 alt,_=inspect(pack(p.with_suffix('.zip')))
 same=info['fingerprint']==alt['fingerprint']
 meta=json.loads(files['layers.json'].decode('utf-8-sig'))
 assert digest(meta)==digest(json.loads((d/'source.json').read_text(encoding='utf-8-sig')))
 for a,b in photos(meta):
  current=(d/b).read_bytes()
  if files[a]!=current:
   assert pixels(files[a])==pixels(current),(k,a,b)
 for fn in expressions(meta):
  if fn in files:
   f=d/fn
   f.parent.mkdir(exist_ok=True,parents=True)
   if not f.exists():f.write_bytes(files[fn])
   assert f.read_bytes()==files[fn]
 ref=json.loads((d/'binding.json').read_text())
 ref.pop('order_confirmed',None)
 ref['use']='Source inventory. Runtime layer masks and draw order are defined in choreography.py.'
 for layer in ref['layers']:
  for key in ['enabled','bends']:layer.pop(key,None)
 write(d/'binding.json',ref)
 info.update(key=k,zip_matches=same,pixels_checked=len(photos(meta)),expression_files=len(expressions(meta))-len(info['missing']))
 db[r['name']]=info
 print(k,same,info['pixels_checked'],info['expression_files'],info['missing'],flush=True)
write(Path('sources.json'),db)
print('layers',sum(i['layers'] for i in db.values()),'expressions',sum(i['expression_files'] for i in db.values()))
