from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'Studio'))
from check import *
initctx()
arr=[]
for k in sys.argv[1:]:
 s=Scene(k)
 orig=Image.open(s.path/'original.png')
 if not s.eyes:continue
 boxes=np.array([e.box for e in s.eyes])
 xy=boxes[:,:2].min(0);r=(boxes[:,:2]+boxes[:,2:]).max(0)
 rect=tuple(xy-10)+tuple(r+10)
 parts=json.load(open(s.path/'source.json',encoding='utf-8-sig'))
 path=Path('D:/Puppet_Animation_Batch_22')/(s.meta['name']+'_Puppet_Project')
 files=[s.path/'original.png',s.path/('part_%03d.png'%(len(parts['layers'])-1))]+[path/e['file'] for e in parts['expressions'] if 'close' in e['file']][:1]
 canvas=Image.new('RGB',(1500,180),'#4a4a52')
 for i,file in enumerate(files):
  if not file.exists():continue
  im=Image.open(file).convert('RGBA')
  if im.size!=orig.size:continue
  im=im.crop(rect);im.thumbnail((495,179))
  canvas.paste(im,(i*500,0),im)
 arr.append(np.asarray(canvas));s.release()
Image.fromarray(np.vstack(arr)).save('../Work/eyesraw.jpg',quality=96)
