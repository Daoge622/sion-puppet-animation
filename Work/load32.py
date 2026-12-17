from pathlib import Path
import os,json,sys,shutil,subprocess,zipfile
from PIL import Image,ImageDraw
import numpy as np,cv2 as cv
root=Path(__file__).resolve().parent.parent
os.chdir(root)
src=Path('D:/Puppet_Animation_Batch_22')
skill=Path(__file__).resolve().parents[1]/'workflow/sion-puppet'
rows=json.loads(Path('Studio/scenes.json').read_text())
for i,p in enumerate(sorted(src.glob('*_Puppet_Project')),1):
 name=p.name[:-15];key=f'{i:02d}'
 d=Path('Studio')/key
 if d.exists() and any(r['name']==name and r['key']==key for r in rows): continue
 print(key,name,flush=True)
 m=json.loads((p/'layers.json').read_text(encoding='utf-8-sig'))
 if not d.exists():
  subprocess.check_call([sys.executable,str(skill/'scripts/new_project.py'),str(p),str(d)],stdout=subprocess.DEVNULL)
  for x in ['fit.py','timing.py','poses.json','controls.json','landmarks.json','requirements.txt']:
   (d/x).unlink()
 shutil.copy2(p/'layers.json',d/'source.json')
 im=Image.open(d/'original.png')
 assert im.tobytes()==Image.open(src/'source'/(name+'.png')).convert('RGBA').tobytes()
 assert im.tobytes()==Image.open(p/'original/original.png').convert('RGBA').tobytes()
 w,h=im.size
 bg=Image.new('RGB',(w,h),'#5b6874');bg.paste(im,(0,0),im)
 bg.resize((min(1024,w),round(h*min(1024,w)/w)),Image.Resampling.LANCZOS).save(f'Work/{key}.jpg',quality=95)
 alpha=Image.new('RGBA',(w,h))
 bl=Image.new('RGB',(800,132*((len(m['layers'])+3)//4)),'#414955')
 draw=ImageDraw.Draw(bl)
 for j,r in enumerate(m['layers']):
  pi=Image.open(d/('part_%03d.png'%j))
  assert pi.size==im.size
  alpha.alpha_composite(pi)
  pi=pi.crop(pi.getbbox());pi.thumbnail((194,110))
  x=j%4*200;y=j//4*132
  bl.paste(pi,(x,y),pi);draw.text((x+2,y+111),f"{j} {r['id']}")
 bl.save(f'Work/{key}parts.jpg',quality=92)
 def pre(img):
  a=np.array(img,'f4');a[:,:,:3]*=a[:,:,3:]/255.;return a
 a=pre(im);b=pre(alpha);err=np.abs(a-b);errpix=err.max(2)
 Image.fromarray(np.minimum(255,errpix*4).astype('uint8')).resize((512,320)).save(f'Work/{key}diff.png')
 n,ids,stats,c=cv.connectedComponentsWithStats((a[:,:,3]>8).astype('uint8'))
 row=dict(key=key,name=name,canvas=im.size,layers=len(m['layers']),mae=float(err.mean()),bad=int((errpix>32).sum()),hole=int(((b[:,:,3]<32)&(a[:,:,3]>245)).sum()),islands=n-1,alpha_area=float(a[:,:,3].mean()/255),big=sorted(stats.tolist()[1:],key=lambda x:-x[-1])[:5])
 rows.append(row);rows.sort(key=lambda r:int(r['key']))
 Path('Studio/scenes.json').write_text(json.dumps(rows,indent=1))
import json
from pathlib import Path
items=json.load(open('Studio/scenes.json'))
blinks=[
[1.26,5.68,8.66],[.94,4.45,8.72],[1.77,6.83],[],[1.60,4.85,8.94],[2.18,7.3],[.98,4.89,8.1],[1.6,6.7],[1.08,5.17,8.86],[1.9,6.53],[2.07,7.1],[1.99,5.8,9.08],[1.55,6.46],[.85,4.46,8.48],[1.5,6.26],[1.19,5.58,8.73],[1.89,6.74],[1.55,5.72,9.2],[1.15,5.91],[.77,4.63,8.91],[],[2.94,7.57]]
blinks.extend([[],[],[],[],[],[1.57,6.32],[],[],[],[]])
for i,row in enumerate(items):
 slow=i+1 in (9,10,13,14,17,18,19,22)
 speed=1.18 if slow else 1
 b=blinks[i]
 def beat(n,t):
  return [t,round(speed*(.125+.014*(n%2)),3),.075 if n!=1 else .09,round((.205+.025*(n%2))*speed,3)]
 cfg=dict(wind=1.,cloth=1.,life=1.,blinks=[beat(n,t) for n,t in enumerate(b)],partner=([beat(0,3.6),beat(1,8.76)] if i+1 in (11,13) else []),
      looks=[[round(t+.09,3),round(min(t+1.54,9.77),3),[.68,-.61,.43][n]*(-1 if i+1 in (5,8,16) else 1)] for n,t in enumerate(b)])
 p=Path('Studio',row['key'],'controls.json')
 if not p.exists():p.write_text(json.dumps(cfg,indent=1))
