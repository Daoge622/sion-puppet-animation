from pathlib import Path
import os,json,sys,shutil,subprocess,zipfile
from PIL import Image,ImageDraw
import numpy as np,cv2 as cv
root=Path(__file__).resolve().parent.parent
os.chdir(root)
src=Path('D:/Puppet_Animation_Batch_22')
skill=Path(__file__).resolve().parents[1]/'workflow/sion-puppet'
rows=[]
for i,p in enumerate(sorted(src.glob('*_Puppet_Project')),1):
 name=p.name[:-15];key=f'{i:02d}'
 d=Path('Studio')/key
 print(key,name,flush=True)
 m=json.loads((p/'layers.json').read_text(encoding='utf-8-sig'))
 if not d.exists():
  subprocess.check_call([sys.executable,str(skill/'scripts/new_project.py'),str(p),str(d)],stdout=subprocess.DEVNULL)
  for x in ['fit.py','timing.py','poses.json','controls.json','landmarks.json','requirements.txt']:
   (d/x).unlink()
 shutil.copy2(p/'layers.json',d/'source.json')
 im=Image.open(d/'original.png')
 assert im.tobytes()==Image.open(src/'source'/(name+'.png')).tobytes()
 assert im.tobytes()==Image.open(p/'original/original.png').tobytes()
 w,h=im.size
 bg=Image.new('RGB',(w,h),'#5b6874');bg.paste(im,(0,0),im)
 bg.resize((1024,640) if h==1280 else (round(w/2),1495),Image.Resampling.LANCZOS).save(f'Work/{key}.jpg',quality=95)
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
 rows.append(row)
 Path('Studio/scenes.json').write_text(json.dumps(rows,indent=1))

