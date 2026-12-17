from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'Studio'))
from check import *
from eyelight import silk
initctx()
for k in sys.argv[1:]:
 s=Scene(k)
 out=[]
 for e in s.eyes:
  def shots():
   frames=[]
   for b in [0,.52,1]:
    im=e.pixels(b)
    if im is None:im=e.orig
    frames.append(np.asarray(put(Image.fromarray(im))))
   return np.vstack(frames)
  a=shots()
  silk(e,1.28,1.26,1.29)
  b=shots()
  out.append(np.hstack([a,b]))
 def norm(z):
  h,w=z.shape[:2]
  factor=min(555/h,695/w,3.75)
  return Image.fromarray(z).resize((round(w*factor),round(h*factor)))
 ims=list(map(norm,out));pic=Image.new('RGB',(sum(p.width+4 for p in ims),max(p.height for p in ims)),(27,35,52))
 x=0
 for p in ims:pic.paste(p,(x,0));x+=p.width+4
 pic.save('../Work/eye_eval_'+k+'.png')
 print(k,flush=True)
 s.release()
