"""Two close portraits. Preserve the glass and the grip as a single rigid region."""
import cv2 as cv,numpy as np
from motion import sm

def parent(F,tilt):
 X,Y,O=F.X,F.Y,F.oval
 from support import torso
 torso(F,(546 if tilt else 562,293),193,314,2.75 if tilt else 2.4,1.4,.89 if tilt else .65)
 # Hands settle with the chest. No ring-shaped deformation around the cup.
 F.move(O(524 if tilt else 542,114,103,65,12),('wind',1.7,-.6))
 F.move(O(628 if tilt else 642,74,69,65,-17),('tip',1.2,.45))
def blouse(F,tilt):
 # The pink sleeves are supported by the forearms. No independent
 # flapping at the wrists. Only the detached rear hair receives a gust.
 pass

def fans(S,tilt):
 from puppet import read
 main=read(S.path/'part_000.png')
 bodice=read(S.path/('part_002.png' if tilt else 'part_001.png'))
 original=S.base.copy()
 y,x=(np.mgrid[:1280,:2048].astype('f4')+.5)*.5
 # The underpainting supplies the colors that become visible behind the fabric.
 # Keep each hair tip in the clear right up to its last translucent pixel.
 openair=cv.dilate(bodice[:,:,3],np.ones((8,8),'uint8'))<6

 def rear(F,side):
  X,Y,O=F.X,F.Y,F.oval
  # The growing cross-section turns away from the shoulder before the tips return.
  if side<0:
   F.bend(Y(181,344),(380,161),(277,628),('wind',14.7 if tilt else 12.8,1.05),('trail',-8.8,2.75),rot=.82)
   F.move(Y(255,493)*X(388,271),('back',-23,-9),('tip',-17,11))
   F.move(O(269,455,75,148,26),('late',-17,-16),('bow',9,-9))
   F.move(X(425,353)*Y(433,634),('bow',7,9),('tip',20,-8))
  else:
   F.bend(Y(182,327),(696,164),(842,632),('back',16.2 if tilt else 14.9,1.11),('late',-11.6,2.78),rot=.77)
   F.move(Y(220,515)*X(718,855),('wind',-27,11),('tip',-27,7))
   F.turn(Y(314,563)*X(756,881),(783,445),('trail',9.2),('tip',-10))
   F.move(O(806,573,110,231,-14),('bow',19,4),('wind',-10,8))
   F.move(O(780,345,56,155,-15),('trail',-7,7))
 for side,title in [(-1,'left fan'),(1,'right fan')]:
  if side<0:
   fence=np.interp(y,[115,270,320,424,516,640],[401,381,371,365,354,397] if tilt else [433,406,392,377,375,416])
   cover=fence-x
  else:
   fence=np.interp(y,[115,270,320,424,516,640],[663,683,697,719,737,705] if tilt else [700,710,720,739,745,707])
   cover=x-fence
  m=sm(-48.,-19.,cover)*sm(114,151,y)
  part=main.copy()
  # A wedge behind the sleeve is in shadow on the original. Extend the
  # shade to the hidden donor stroke, keeping the drawn hair direction.
  if side>0:
   transition=(x-(748 if tilt else 746))-(y-433)*(.146 if tilt else .186)
   inside=sm(26,-5,transition)*sm(420,535,y)*sm(684,715,x)
   if tilt:
    inside=(sm(34,8,transition)*sm(425,543,y)*sm(683,714,x))
  else:
   transition=(382-x)-(y-441)*.09
   inside=sm(34,2,transition)*sm(415,537,y)*sm(435,393,x)
  # Use underpainting for the hidden continuation. Restore the original
  # tips only beyond the occlusion; avoid a hard outline of the sleeve.
  under=main
  cs=under[:,:,:3].astype('f4')
  cs*=1.-inside[:,:,None]*(.42 if tilt else .51)
  untouched=(cv.dilate(bodice[:,:,3],np.ones((29,29),'uint8'))<2)
  blend=sm(0.,1.,cv.GaussianBlur(np.float32(untouched),(0,0),4.2))
  # Keep a continuous shadow through the part of the arc that turns under the cuff.
  blend=np.where((y<338)|(np.abs(x-557)>318),1,blend)
  part[:,:,:3]=np.rint(cs*(1-blend[:,:,None])+original[:,:,:3]*blend[:,:,None])
  pa=under[:,:,3].astype('f4')
  part[:,:,3]=np.rint(pa*(1-blend)+original[:,:,3]*blend)
  part[:,:,3]=np.rint(part[:,:,3]*m)
  # Shift the seam under opaque color before the fan gains speed.
  reveal=sm(0,9,cover)*sm(164,194,y)
  a=sm(252,218,bodice[:,:,3].astype('f4'))*reveal
  pos=a>.0001
  S.base[pos]=np.rint(S.base[pos]*(1-a[pos,None])+bodice[pos]*a[pos,None])
  keep=pos&(bodice[:,:,3]==0)
  S.base[keep,:3]=original[keep,:3]
  S.rear.append((title,part,lambda F,side=side:rear(F,side),(0,60,0,108)))
