import cv2 as cv,numpy as np
from motion import sm

def strip(S,name,edges,act,cross,slope,edge=None,transpose=False,limit=1):
 # Anchor points give (height, left boundary, right boundary) or transposed.
 # Trace from unoccluded ends. Continue the underlying linework along its slope
 # across the hole, and interpolate the hidden colors in premultiplied space.
 base=S.base.transpose(1,0,2) if transpose else S.base
 h,w=base.shape[:2]
 axis,left,right=np.asarray(edges).T
 t=max(int(2*min(axis)),0);b=min(int(2*max(axis)),h)
 l=max(0,int(2*min(left))-6);r=min(w,int(2*max(right))+7)
 sy,sx=(np.mgrid[t:b,l:r].astype('f4')+.5)/2
 L=np.interp(sy,axis,left).astype('f4')
 R=np.interp(sy,axis,right).astype('f4')
 cover=sm(-.36,.36,np.minimum(sx-L,R-sx))
 patch=base[t:b,l:r].copy()
 part=np.zeros_like(base)
 patch[:,:,3]=np.rint(patch[:,:,3]*cover)
 part[t:b,l:r]=patch
 if isinstance(slope,list):
  slope=np.interp(sy,*np.array(slope).T)
 # Estimate where the revealed texture reaches either edge
 def sample(p):
  x=p.copy()
  for it in range(4):
   y=sy+(x-sx)*slope
   x=np.interp(y,axis,left if p is L else right)+(-1.65 if p is L else 1.65)
  v=cv.remap(base,(x*2-.5).astype('f4'),(y*2-.5).astype('f4'),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE).astype('f4')
  v[:,:,:3]*=v[:,:,3:]/255.
  return v
 c=sm(0,1,(sx-L)/(R-L+.001))[:,:,None]
 restored=sample(L)*(1-c)+sample(R)*c
 restored[:,:,:3]*=255/np.maximum(1.,restored[:,:,3:])
 restored[:,:,3]*=sm(cross[0],cross[1],sy)
 replace=sm(-1.25,-.38,np.minimum(sx-L,R-sx))*sm(axis[0]+1,axis[0]+3,sy)
 if axis[-1]*2<h-1 and limit:replace*=sm(axis[-1]-1,axis[-1]-3,sy)
 dst=base[t:b,l:r]
 dst[:]=np.clip(np.rint(dst*(1-replace[:,:,None])+restored*replace[:,:,None]),0,255)
 S.parts.append((name,part.transpose(1,0,2).copy() if transpose else part,act,S.edge if edge is None else edge))

def glint(S,warm=False):
 # A single loose filament lies over the lower left fan on both close-ups.
 def sway(F):
  F.bend(1,(165,108),(57,631),('wind',9.3 if warm else 10.7,1.15),(('trail',3),-8.2,2.7),rot=.85)
  F.move(F.Y(140,416)*F.Y(750,420),('bow',-15,2))
 path=[(92,157,174),(120,145,166),(176,123,141),(225,104,122),(275,85,108),(325,70,96),(375,59,84),(415,52,75),(424,53,72.6)]
 if warm:
  path[-1]=(424,54,74.1)
  path.extend([(443,53.8,71),(460,51.6,69.3),(475,50.5,68.1),(500,49.3,66.1),(525,48.8,64.7),(550,49.3,63.9),(575,50.9,64.6),(600,54.5,65.6),(625,60.6,67.4),(640,64.2,69.7)])
 else:
  path.extend([(441,53.4,69.3),(453,51.6,67.8),(475,49.6,65.5),(500,48.1,64.2),(525,47.8,63.1),(550,48.4,63.4),(575,50.7,64.3),(600,54.8,65.9),(625,60.6,68.5),(640,64.6,70.9)])
 strip(S,'forelock',path,sway,(386,427),[(410,-.93),(460,-.93),(522,-1.02),(558,-1.1),(621,-1.52)],(0,0,0,60))

def stack(S,ids):
 from PIL import Image
 image=Image.new('RGBA',tuple(S.size))
 for i in ids:image=Image.alpha_composite(image,Image.open(S.path/('part_%03d.png'%i)).convert('RGBA'))
 return np.array(image)
def attach(S,name,ids,backs,region,act,rear=False,edge=None,clean=0,opaque=False,fade=None):
 # Prefer original color except where a painted occlusion or edge requires a donor.
 from puppet import poly
 mask=poly(S.base,region)
 src=stack(S,ids)
 under=stack(S,backs)
 src[:,:,3]=np.minimum(src[:,:,3],mask)
 y,x=(np.mgrid[:mask.shape[0],:mask.shape[1]].astype('f4')+.5)/2
 a=src[:,:,3]
 if fade is not None:
  t=fade(x,y)
  a[:]=np.rint(a*t)
 core=cv.dilate(a,np.ones((7,7),'uint8'))
 support=sm(0.,90.,core.astype('f4'))
 if fade is not None:support*=sm(.963,1.,t)
 keep=sm(20,235,a.astype('f4'))*(1-sm(7,30,np.abs(S.base[:,:,:3].astype('f4')-src[:,:,:3]).mean(2)))
 src[:,:,:3]=np.rint(keep[:,:,None]*S.base[:,:,:3]+(1-keep[:,:,None])*src[:,:,:3])
 if rear:
  # Behind an opaque foreground, the layer order alone masks the added hair.
  # Only remove it in the transparent margin and antialiased intersection.
  support*=1.-sm(210.,254.,under[:,:,3].astype('f4'))
 if clean:
  fill=(cv.dilate(a,np.ones((3,3),'uint8'))>0)&(under[:,:,3]<240)
  invalid=fill if opaque else fill&(S.base[:,:,3]>248)&(under[:,:,3]>80)
  if invalid.any():
   rep=cv.inpaint(S.base[:,:,:3],np.uint8(invalid)*255,clean,cv.INPAINT_NS)
   under[invalid,:3]=rep[invalid];under[invalid,3]=255
 p=np.where(support>.0001)
 k=support[p][:,None]
 S.base[p]=np.rint(S.base[p]*(1.-k)+under[p]*k)
 (S.rear if rear else S.parts).append((name,src,act,S.edge if edge is None else edge))
