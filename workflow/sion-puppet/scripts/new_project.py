"""Stage a new project from PNGs without running supplied code or overwriting any project."""
import argparse, json, shutil, io, zipfile
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('dest',type=Path)
p.add_argument('--original',type=Path,help='external reference PNG')
a=p.parse_args()
src=a.source.resolve()
dst=a.dest.resolve()
if dst.exists(): p.error('Use a fresh destination')
if src.is_dir():
 files={x.relative_to(src).as_posix():x.read_bytes for x in src.rglob('*') if x.is_file() and x.suffix.lower() in ('.png','.json')}
else:
 z=zipfile.ZipFile(src)
 files={k:(lambda k=k:z.read(k)) for k in z.namelist() if k.lower().endswith(('.png','.json'))}
def image(k):
 with Image.open(io.BytesIO(files[k]())) as im:return im.convert('RGBA')
def find(end):
 matches=[k for k in files if ('/'+k.lower()).endswith('/'+end)]
 if len(matches)>1:p.error('Ambiguous '+end)
 return next(iter(matches),None)
key=find('layers.json')
meta=json.loads(files[key]().decode('utf-8-sig')) if key else {}
rows=meta.get('layers',[]) if isinstance(meta,dict) else []
orig=find('original/original.png') or find('original.png') if not a.original else None
if not (orig or a.original):p.error('Specify --original path/to/art.png')
ref=image(orig) if orig else Image.open(a.original).convert('RGBA')
w,h=ref.size
items=[]
if rows:
 for r in rows:
  rel=r['file'].replace(chr(92),'/').lower()
  k=find('layers/'+rel) or find(rel)
  if not k: p.error('Missing '+rel)
  items.append((k,r))
else:
 png=[k for k in files if k.lower().endswith('.png') and k!=orig and not (a.original and (src/k).resolve()==a.original.resolve())]
 for k in sorted([k for k in png if '/layers/' in '/'+k.lower()] or png):
  items.append((k,{}))
if not items:p.error('No layers')
base=Path(__file__).resolve().parents[1]/'assets'/'base'
shutil.copytree(base,dst)
ref.save(dst/'original.png')
data=[]
for i,(k,r) in enumerate(items):
 im=image(k)
 name='part_%03d.png'%i
 im.save(dst/name)
 pos=r.get('position') or {}
 xy=[pos['x'],pos['y']] if 'x' in pos and 'y' in pos else ([0,0] if im.size==ref.size else None)
 data.append(dict(file=name,source=k,id=r.get('id',Path(k).stem),z=r.get('z_order',i),offset=xy,
  bbox_local=im.getchannel('A').getbbox(),pivot_hint=r.get('pivot'),enabled=True,bends=[]))
cfg=dict(canvas=[w,h],order_confirmed=False,layers=data)
(dst/'binding.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf8')
print(dst,ref.size,len(data),'layers. Check offsets and order in binding.json.')
