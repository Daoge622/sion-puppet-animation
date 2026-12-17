"""Shared support motion. On portraits shoulders and upper chest ride together.
No wind, delayed tracks or textile oscillation in the support plane.
Coordinate units follow the caller (native Pixels or the half-size Field)."""
def torso(F,neck,high,low,breath=2.4,drift=1.15,angle=.72,tip=.88):
 # The neck articulates above the collar. The thorax translates as a unit.
 h=F.Y(low,high)
 F.move(1,('breath',.12*breath,breath),('lean',drift,0))
 F.turn(h,neck,('turn',angle),('head',-.20*angle))
 F.move(h,('head',.34*tip,1.35*tip),('blink',0,.17*tip),('glance',.16*tip,0))
def ties(S):
 import numpy as np,cv2 as cv
 from motion import sm
 # Isolate the scalloped pink tails in the supplied painting. Sample the
 # newly uncovered colonettes of cloth along either edge, in source color.
 for side in [0,1]:
  l,r=(1230,1317) if not side else (1347,1430)
  tile=S.base[1158:,l:r]
  h,w=tile.shape[:2]
  y,x=np.mgrid[:h,:w].astype('f4')
  c=tile[:,:,:3].astype('f4')
  mark=(c[:,:,0]-c[:,:,1]>37)&(c[:,:,2]-c[:,:,1]>-3)
  mark[:,-5:]=False
  mask=np.zeros_like(y);a=[];b=[]
  for i,row in enumerate(mark):
   v=np.flatnonzero(row)
   mid=(57-i*.16 if not side else 28+i*.18)
   v=v[np.abs(v-mid)<34]
   if not len(v):a.append(mid-17);b.append(mid+17);continue
   a.append(v.min()-2.2);b.append(min(w-5,v.max()+2.2))
  def edge(u):
   return cv.GaussianBlur(np.float32(u)[:,None],(1,5),.72)
  L=edge(a);R=edge(b)
  t=sm(-.38,.83,np.minimum(x-L,R-x))*sm(0,8,y)
  q=(x-L)/np.maximum(R-L,1)
  m=sm(0,1,q)[:,:,None]
  def get(v):return cv.remap(c,v+0*x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  col=get(L-1.3)*(1-m)+get(R+1.3)*m
  full=np.zeros_like(S.base)
  full[1158:,l:r]=tile
  full[1158:,l:r,3]=np.rint(tile[:,:,3]*t)
  mix=sm(-.55,1.2,np.minimum(x-L,R-x))[:,:,None]*sm(3,9,y)[:,:,None]
  tile[:,:,:3]=np.uint8(np.rint(c*(1-mix)+col*mix))
  def follow(F,side=side):
   w=F.Y(584,642)
   F.move(w,('silk',-3.5 if side==0 else -2.1,.24),('hem',1.2 if side==0 else -.94,.2))
  S.parts.append(('left tie' if not side else 'right tie',full,follow,(0,0,0,142)))
def exclude(F,fn,protected):
 # Attenuate only an operation's additional displacement, never its parent.
 previous={k:pair[1].copy() for k,pair in F.channels.items()}
 fn(F)
 w=(1-protected)[:,:,None]
 for k,(_,disp) in F.channels.items():
  if k in previous:
   prior=previous[k]
   disp[:]=prior+(disp-prior)*w
  else:disp*=w

