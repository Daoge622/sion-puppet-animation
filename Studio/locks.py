"""Separate foreground hair from the shoulders on tight portraits."""
import numpy as np,cv2 as cv
from motion import sm
from puppet import read
def collar_lock(S):
 # Curves are traced in half resolution. The two similar poses have different
 # colors and a slightly different outline. The right strand lies over a strap.
 cool=S.key=='09';raised=S.key=='14'
 a=1200;b=1660;t=792
 crop=np.s_[t:,a:b]
 source=S.base[crop].copy()
 y,x=(np.mgrid[t:1280,a:b].astype('f4')+.5)*.5
 backing=read(S.path/'part_002.png')[crop].copy()
 if not raised:
  yy=[396,415,435,460,500,540,560,580,600,625,640]
  offsets=-.44 if cool else .05
  left=np.interp(y,yy,[720,716.8,713.8,709.9,701.8,693.9,690.1,686.5,682.9,679.4,678.1])+offsets
  right=np.interp(y,yy,[822,820,817,813.9,806,796.9,791.9,786.5,780.5,773,769])+offsets
  # Keep the ink on the hair, and the folds on the backing.
  d=np.minimum(x-left,right-x).astype('f4')
  mask=sm(-.56,.46,d)
  bleed=sm(-1.4,-.3,d)
  if cool:
   # The underpainting has a pink seam where the original is in cool
   # cast shadow. Continue the visible shoulder tone under the lock.
   pt=(right+np.clip((right-x)*.37+2.1,2.1,11.3))
   border=cv.remap(source,(2*pt-a-.5).astype('f4'),(2*y-t-.5).astype('f4'),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
   w=sm(right-36,right-16,x)[:,:,None]
   backing[:]=np.rint(backing*(1-w)+border*w)
 else:
  raw=read(S.path/'part_016.png')[crop][:,:,3].astype('f4')/255
  mask=cv.GaussianBlur(raw,(0,0),.51)
  bleed=cv.dilate(mask,np.ones((5,5),'uint8'))
 mask*=sm(401,433,y)
 cut=np.zeros_like(S.base)
 cut[crop]=source
 cut[crop][:,:,3]=np.rint(source[:,:,3]*mask)
 # Shoulder contour colors from the supplied underpainting. Blend across
 # the boundary only in RGB; no narrowing of the opaque shoulder.
 split=S.settings.get('split_rear')
 if split and cool:
  correction=np.array([-6,10,24],dtype='f4')+sm(505,623,y)[:,:,None]*np.array([-4,-5,-8])
  tint=sm(left+51,left+20,x)*sm(408,444,y)
  backing[:,:,:3]=np.clip(np.rint(backing[:,:,:3]+correction*tint[:,:,None]),0,255)
 if split and S.key=='10':
  # The supplied backing has a pale duplicate of the fine inner curl.
  needle=np.interp(y,[432,467,499,534,556,580,610,640],[714.7,709.5,703.2,696,692.0,687.5,682.5,678.2])
  # Continue the neckline and strap in their own directions through the join.
  dy=sm(537,544,y)*sm(581,566,y)*1.68-sm(507,518,y)*sm(545,537,y)*.47
  dx=needle-x
  def pick(z):return cv.remap(backing[:,:,:3],(x+z).astype('f4')*2-a-.5,(y+z*dy).astype('f4')*2-t-.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  mix=sm(-3,3,dx)[:,:,None]
  recovered=pick(dx-2.85)*mix+pick(dx+2.85)*(1-mix)
  faint=(sm(2.85,1.38,abs(dx))*sm(451,474,y)*sm(622,614,y))[:,:,None]
  backing[:,:,:3]=np.rint(faint*recovered+(1-faint)*backing[:,:,:3])
 take=(sm(432,452,y) if split else sm(405,441,y))*bleed*sm(197,250,backing[:,:,3].astype('f4'))
 core=S.base[crop]
 core[:,:,:3]=np.rint(source[:,:,:3]+(backing[:,:,:3].astype('f4')-source[:,:,:3])*take[:,:,None])
 def sway(F):
  # The lock hangs from the temple. Give it a secondary arc over the
  # straight neckline, with no displacement of the neck itself.
  if split:
   from ribbon import lift
   path=[(398,770),(459,762),(538,745),(590,731),(641,720)]
   if raised:path=[(395,750),(454,732),(536,700),(583,681),(641,653)]
   # Along a continuous arc across the blouse. Head and free end share
   # the same root. Bind a later response than the exposed rear section.
   lift(F,path,[(('wind',8),-6.5 if raised else -7.85,1.21),('late',-3.4,2.55)],F.Y(432,495))
   F.move(F.Y(453,639),('tip',-1.5,.3),('trail',1.3,-.1))
   return
  ease=F.Y(434,577)
  F.bend(ease,(727,414),(665 if raised else 725,640),('back',-6.7 if raised else -8.2,1.18),('late',-4.4,2.15),rot=.68)
  F.move(F.Y(439,620),('tip',-3.6 if cool else -3,1.14),('bow',1.6,-.77))
 S.parts.append(('forelock over the collar',cut,sway,(0,0,0,96)))
def close_head(F,warm):
 from support import torso
 torso(F,(529 if warm else 517,443),323,453,2.1,1.12,-.65 if warm else .62)
def outer(F,warm):
 X,Y,O=F.X,F.Y,F.oval
 F.bend(X(290,143),(197,107),(185,625),('back',-6.7,1.25),('late',-3.5,3.4),rot=.61)
 F.move(O(110,440,126,208,18),('tip',-15,-21),('bow',6,7))
 # Do not let the back hair move the silhouette of the upper arm.
 if not F.scene.settings.get('split_rear'):
  free=X(754,963)*Y(494,361)+X(940,1028)*Y(433,522)
  F.bend(free,(792,110),(912,638),(('wind',-6),9.2,1.27),('bow',-4.6,2.45),rot=.51)
  F.move(O(960,362,156,179,-18)*free,('back',-8,24),('late',9,-7))
 F.move(O(490,177,231,122),('wind',2.2,.8),('trail',-1.6,.52))
