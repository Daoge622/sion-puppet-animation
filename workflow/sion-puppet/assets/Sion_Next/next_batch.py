"""Create independent Sion projects from new layer packs. No execution of input files."""
from intake import pack,inspect,normal,photos,expressions,ROOT,suffix
from pathlib import Path
from PIL import Image,ImageDraw
import io,shutil,sys,argparse,json,re
def dump(path,obj):
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
def import_one(src,out):
 info,files=inspect(pack(src))
 cfg=json.loads(files['layers.json'].decode('utf-8-sig'))
 name=src.stem.removesuffix(suffix) if src.is_file() else src.name.removesuffix(suffix)
 safe=re.sub('[^a-zA-Z0-9_-]+','_',name).strip('_')[:65] or 'shot'
 root=out/(safe+'_'+info['fingerprint'][:12])
 if root.exists():
  manifest=root/'Studio'/'sources.json'
  if manifest.is_file() and json.loads(manifest.read_text(encoding='utf8')).get(name,{}).get('fingerprint')==info['fingerprint']:
   print('保留已有绑定',root);return root
  raise FileExistsError(root)
 W,H=info['canvas']
 data=photos(cfg)
 ref=Image.open(io.BytesIO(files[data[0][0]])).convert('RGBA')
 alpha=ref.getchannel('A')
 if not alpha.getbbox() or alpha.getextrema()[0]==255:raise ValueError('原画需要透明通道')
 if not info['layers']:raise ValueError('没有拆层')
 prepared=[]
 for (k,dst),r in zip(data[1:],cfg['layers']):
  im=Image.open(io.BytesIO(files[k])).convert('RGBA')
  if im.size!=(W,H):
   pos=r.get('position') or {}
   xy=int(pos['x']),int(pos['y'])
   full=Image.new('RGBA',(W,H));full.paste(im,xy);im=full
  prepared.append((dict(file=dst,source=k,id=r.get('id',Path(k).stem),z=r.get('z_order',len(prepared)),offset=[0,0],bbox_local=im.getchannel('A').getbbox(),pivot_hint=r.get('pivot')),im))
 studio=root/'Studio';d=studio/'01';d.mkdir(parents=True)
 for item in ENGINE:shutil.copyfile(ROOT/item,studio/item)
 (d/'original.png').write_bytes(files[data[0][0]])
 (d/'layers.json').write_bytes(files['layers.json'])
 refsheet=Image.new('RGB',(1000,210*((len(prepared)+4)//4)),'#1c2431')
 for i,(r,im) in enumerate([(dict(id='reference'),ref),*prepared]):
  if i:im.save(d/r['file'],compress_level=2)
  tile=im.copy();tile.thumbnail((246,180))
  x=i%4*250;y=i//4*210
  refsheet.paste(tile,(x+(250-tile.width)//2,y+(180-tile.height)//2),tile)
  ImageDraw.Draw(refsheet).text((x+5,y+183),('REF' if not i else '%03d'%(i-1))+'  '+str(r['id']).encode('ascii','replace').decode()[:29],fill='#ffd9af')
 refsheet.save(root/'layers.jpg',quality=95)
 for i,path in enumerate(expressions(cfg)):
  if path not in files:continue
  (d/'expressions').mkdir(exist_ok=True)
  (d/'expressions'/('%03d.png'%i)).write_bytes(files[path])
 dump(d/'binding.json',dict(canvas=[W,H],layers=[r for r,im in prepared],expressions=expressions(cfg)))
 dump(studio/'scenes.json',[dict(key='01',name=safe,canvas=[W,H],layers=info['layers'],alpha_area=1-alpha.histogram()[0]/(W*H))])
 dump(studio/'anchors.json',{'01':{}})
 dump(d/'controls.json',dict(wind=1,cloth=1,life=1,blinks=[],partner=[],looks=[],accent=dict(head=1,turn=1,parts={})))
 dump(d/'fit.json',dict(edge=[0,0,0,0],torso=None,pins=[],zones=[],separate=[],eyes=[]))
 shutil.copyfile(ROOT/'rig_template.py',d/'choreography.py')
 dump(studio/'sources.json',{name:dict(info,key='01')})
 print('新建',root,'可选表情缺失',info['missing'])
 return root
ENGINE="""next_batch.py rig_template.py intake.py requirements.txt Adjust.cmd editor.py motion.py timing.py poses.json landmarks.json
breeze.py ribbon.py puppet.py eyes.py surface.frag surface.vert finish.frag finish.vert check.py
render.py stills.py coverage.py audit.py reproduce.py measure_support.py windcheck.py support.py proof.py travel_points.py 风量与换图.md""".split()
if __name__=='__main__':
 ap=argparse.ArgumentParser(description='导入单个拆层包或整批新素材，每个包在输出目录内独立存放。')
 ap.add_argument('source',type=Path)
 ap.add_argument('output',type=Path)
 ap.add_argument('--batch',action='store_true')
 ap.add_argument('--only-new',action='store_true',help='跳过已交付且指纹一致的原工程')
 args=ap.parse_args()
 packs=[args.source]
 if args.batch:
  packs=[p for p in sorted(args.source.iterdir()) if (p.is_dir() and p.name.endswith(suffix)) or (p.is_file() and p.name.endswith(suffix+'.zip') and not p.with_suffix('').is_dir())]
 if not packs:ap.error('目录内没有 *_Puppet_Project 文件夹或 ZIP')
 db=json.loads((ROOT/'sources.json').read_text(encoding='utf8')) if args.only_new and (ROOT/'sources.json').exists() else {}
 failures=0
 for p in packs:
  try:
   if db and db.get((p.name if p.is_dir() else p.stem).removesuffix(suffix),{}).get('fingerprint')==inspect(pack(p))[0]['fingerprint']:continue
   import_one(p.resolve(),args.output.resolve())
  except Exception as e:
   print('未导入',p,repr(e));failures+=1
 if failures:sys.exit(2)
