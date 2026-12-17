"""Three authored drawings with a traveling lid. Never replace the face, mouth or hair outside the eye."""
from motion import sm
import json,numpy as np,cv2 as cv
from PIL import Image
class Painted:
 channel='blink'
 def __init__(self,S,box,iris,frames,slope):
  l,t,r,b=box
  w,h=r-l,b-t;cx=(l+r)/2;cy=(t+b)/2
  x0=int(l-.15*w);y0=int(t-.24*h);x1=int(r+.15*w);y1=int(b+.17*h)
  self.box=(x0,y0,x1-x0,y1-y0)
  i,j,k,m=iris
  self.gaze=((i+k)/4,(j+m)/4,w*.198,h*.208)
  self.orig=S.base[y0:y1,x0:x1].copy()
  self.frames=[self.orig[:,:,:3].copy()]
  self.last=False
  y,x=np.mgrid[y0:y1,x0:x1].astype('f4')+.5
  u=(x-cx)/w;v=(y-cy-(x-cx)*slope)/h
  guard=sm(.65,.49,abs(u))*sm(.67,.48,v)*sm(-.74,-.46,v)
  for frame in frames:
   crop=np.asarray(frame.crop((x0,y0,x1,y1)))
   a=(guard*crop[:,:,3]/255)[:,:,None]
   im=np.rint(self.frames[0]*(1-a)+crop[:,:,:3]*a).astype('uint8')
   self.frames.append(im)
  self.x=x-x0-.5;self.y=y-y0-.5;self.h=h
  self.u=u;self.v=v
  self.soft=sm(.63,.36,abs(u))*sm(-.7,-.23,v)*sm(.62,.33,v)
  self.slope=slope
  self.portrait=S.key in ("42","43")
 def pixels(self,b):
  if b<=.00001:
   if self.last:self.last=False;return self.orig
   return None
  self.last=True
  n=min(1,int(b/.39));a=min(1.,(b-.39*n)/(.61 if n else .39))
  qa=self.frames[n];qb=self.frames[n+1]
  # In local lid coordinates carry the ink down to the contact line.
  z0,z1=[(-.39,-.14),(-.14,.20)][n]
  z=z0+(z1-z0)*a
  amp=self.h*(z1-z0)*self.soft
  def sample(tex,delta):
   d=delta*amp
   return cv.remap(tex,self.x+self.slope*d,self.y-d,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
  A=sample(qa,a);B=sample(qb,a-1)
  # Paint skin behind the descending line sooner, leave glints until contact.
  f=sm(-.18,.21,z-self.v)*self.soft
  ratio=np.clip(a+(4*a*(1-a))*(f-.42)*.43,0,1)
  if n:ratio=np.maximum(ratio,sm(.71,.99,a))
  if self.portrait:ratio=sm(.18,.82,ratio)
  out=self.orig.copy()
  out[:,:,:3]=np.rint(A*(1-ratio[:,:,None])+B*ratio[:,:,None])
  return out
def pair(S,slopes=(0,0)):
 layers=json.loads((S.path/'binding.json').read_bytes())['layers']
 def get(name):return [i['bbox_local'] for i in layers if name in i['id']]
 frames=[Image.open(S.path/'expressions'/'blink'/('eyes_'+n+'.png')).convert('RGBA') for n in ('half','closed')]
 for b,i,s in zip(get('lids'),get('iris'),slopes):S.eyes.append(Painted(S,b,i,frames,s))
