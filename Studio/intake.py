"""Compare source packages with the delivered set and optionally stage such changes.
The unpacked project takes priority over a matching archive. No inputs are modified."""
import argparse,sys,hashlib,io,json,zipfile
from pathlib import Path,PurePosixPath
from PIL import Image
ROOT=Path(__file__).resolve().parent
suffix='_Puppet_Project'
def normal(s):
 parts=s.replace('\\','/').split('/')
 if any(t in ('','.','..') or ':' in t or t.endswith((' ','.')) for t in parts):raise ValueError(s)
 return '/'.join(parts)
def pack(p):
 if p.is_dir():
  def read(n):
   child=(p/normal(n)).resolve()
   if not child.is_relative_to(p.resolve()):raise ValueError(n)
   return child.read_bytes()
  return read
 z=zipfile.ZipFile(p)
 hits=[i.filename for i in z.infolist() if i.filename=='layers.json' or i.filename.endswith('/layers.json')]
 if len(hits)!=1:raise ValueError('layers.json')
 pre=hits[0][:-len('layers.json')]
 def read(n):
  i=z.getinfo(pre+normal(n))
  if i.file_size>256*1024*1024:raise ValueError(n)
  return z.read(i)
 return read
def photos(js):
 return [('original/original.png','original.png')]+[('layers/'+normal(q['file']),'part_%03d.png'%i) for i,q in enumerate(js['layers'])]
def expressions(js):
 return [normal(z['file']) for z in js.get('expressions',[])]
def digest(paths):
 return hashlib.sha256(json.dumps(paths,sort_keys=True).encode()).hexdigest()
def inspect(read):
 meta=read('layers.json')
 js=json.loads(meta.decode('utf-8-sig'))
 size=tuple(js['project']['canvas_'+d] for d in ['width','height'])
 files={'layers.json':meta}
 hashes={'layers.json':digest(js)}
 missing=[]
 for src,dst in photos(js)+[(n,n) for n in expressions(js)]:
  if not src.lower().endswith('.png'):raise ValueError(src)
  try:data=read(src)
  except (KeyError,FileNotFoundError):
   if src in expressions(js):
    missing.append(src)
    continue
   raise
  im=Image.open(io.BytesIO(data))
  if im.format!='PNG' or (src=='original/original.png' and im.size!=size):raise ValueError(src)
  im.verify()
  files[src]=data
  hashes[src]=hashlib.sha256(data).hexdigest()
 return dict(fingerprint=digest(hashes),canvas=size,layers=len(js['layers']),missing=missing,hashes=hashes),files
def main():
 ap=argparse.ArgumentParser(description='检查新增或替换的木偶工程，优先使用已解压的同名文件夹。')
 ap.add_argument('source',type=Path)
 ap.add_argument('--stage',action='store_true',help='只把新增和变更的原画、图层及清单复制进 Pending')
 opt=ap.parse_args()
 db=json.loads((ROOT/'sources.json').read_text(encoding='utf8'))
 seen=set()
 count={k:0 for k in ['一致','变更','新增','异常','未找到']}
 for p in sorted(opt.source.resolve().iterdir(),key=lambda x:x.name.lower()):
  if p.is_dir() and p.name.endswith(suffix):name=p.name[:-len(suffix)]
  elif p.suffix.lower()=='.zip' and p.stem.endswith(suffix):
   if p.with_suffix('').is_dir():continue
   name=p.stem[:-len(suffix)]
  else:continue
  seen.add(name)
  try:
   info,files=inspect(pack(p))
   old=db.get(name,{})
   status='新增' if not old else '一致' if info['fingerprint']==old['fingerprint'] else '变更'
   if opt.stage and status!='一致':
    pending=ROOT.parent/'Pending'/(name+'_'+info['fingerprint'][:16])
    for path,data in files.items():
     target=pending/normal(path)
     if not target.resolve().is_relative_to((ROOT.parent/'Pending').resolve()):raise ValueError(path)
     target.parent.mkdir(parents=True,exist_ok=True)
     if target.exists() and target.read_bytes()==data:continue
     with target.open('xb') as dst:dst.write(data)
   print(status,old.get('key','--'),name,info['layers'],'层',('缺少可选素材 '+', '.join(info['missing'])) if info['missing'] else '')
   count[status]+=1
  except Exception as ex:
   count['异常']+=1
   print('异常',p.name,ex)
 for n in sorted(set(db)-seen):
  count['未找到']+=1
  print('未找到',n)
 print(count)
 if count['异常']:return 2
 return 0
if __name__=='__main__':sys.exit(main())
