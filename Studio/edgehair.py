"""Wind across two cropped edges. Keep all hidden extensions outside of the neutral crop."""
import numpy as np,cv2 as cv
from motion import sm
from ribbon import lift,curve
from backwind import extra
def rose(S):
 src=S.base
 reg=np.s_[480:,1550:]
 y,x=(np.mgrid[480:1280,1550:2048].astype('f4')+.5)*.5
 a=src[reg].copy()
 # Trace both edges through the crossing so there is clean ink under it.
 lines=[(244,817,835,823),(279,830,846,834),(320,842,859,847),(365,857,876,862),(405,871,891,874),
 (430,879,902.6,881),(450,886,912,886.3),(460,890.4,917,889),(470,895,922.1,891.7),(480,900,927.55,894.4),
 (490,905.5,933.3,897.4),(500,910.6,939.2,901.4),(510,915.9,945.14,905),(520,922.3,951.63,908.25),(530,929.4,958,911.8),(540,936.3,964.8,915.5),
 (550,943.25,971.55,919.45),(560,950.6,978.58,924),(580,966.35,994.35,934),(600,983,1010.27,944),(610,992.23,1018.61,949.52),(620,1001.5,1027,955.44),(640,1023.4,1046,969)]
 left,right,edge=[curve(y,lines,j) for j in range(1,4)]
 track=[(837,379),(849,423.25),(855,436.8),(861,447.6),(870,460.6),(880,472.8),(890,483.8),(898,491.35),(908,500.8),(918,508.55),(927,515.15),(935,520.13),(945,526.8),(955,533.16),(965,539.1),(975,544.58),(985,549.75),(995,555.15),(1005,560.25),(1015,565.28),(1024,569.32)]
 wire=curve(x,track)
 d=y-wire
 cut=np.zeros_like(src)
 tile=cut[reg]
 tile[:]=a
 tile[:,:,3]=np.rint(a[:,:,3]*sm(-.38,.42,x-left)*sm(246,300,y))
 f=sm(479,493,y)*sm(550,542,y)
 # Use neighbouring clean cross sections on either side of the intersection.
 u=(x-left)/(right-left)
 def pick(v):
  ref=y*0+v
  l=curve(ref,lines,1);r=curve(ref,lines,2)
  return cv.remap(a,np.float32((l+u*(r-l))*2-1550.5),np.float32(ref*2-480.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 blend=sm(492,546,y)[:,:,None]
 donor=pick(478.1)*(1-blend)+pick(551.3)*blend
 donor[:,:,3]=np.minimum(donor[:,:,3],sm(-.34,.42,x-left)*sm(.45,-.41,x-right)*255)
 f=f[:,:,None]
 tile[:]=np.rint(tile*(1-f)+donor*f)
 tile[:,:,3]=np.rint(tile[:,:,3]*(1.-sm(526,545,y)*sm(1,4,x-right)))
 # Keep the loose strand crossing the hair independent up to the right crop.
 thread=np.zeros_like(src);t=thread[reg];t[:]=a
 t[:,:,3]=np.rint(a[:,:,3]*sm(872,889,x)*sm(3.1,1.13,abs(d)))
 # Shape the AA boundary on the opaque side of the crossing using the
 # painted rose line. Trim away the neighbouring motion plate.
 t[:,:,3]=np.where((x<969)&(x>884),np.rint(t[:,:,3]*sm(2.27,.7,abs(d))),t[:,:,3])
 # Transfer a clean subpixel profile across both crossings, keeping the
 # original tips on either side. Prevent a piece of the broad stripe
 # moving away with this filament.
 w=sm(881,894,x)*sm(986,974,x)*sm(4.5,3,abs(d))
 thickness=1.35-.35*sm(887,942,x)
 ink=cv.remap(a,np.full_like(x,342.),np.float32(574.31+2*d/thickness),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 ink[:,:,3]=np.rint(sm(2.36,1.12,abs(d)/thickness)*255)
 t[:]=np.rint(t*(1-w[:,:,None])+ink*w[:,:,None])
 b=src[reg]
 fade=sm(284,321,y)
 b[:,:,3]=np.rint(a[:,:,3]*(1-fade*sm(-.42,.52,x-edge)))
 # Overlap under the root only. Let the gap open just above the crossover.
 collar=sm(349,409,y)*sm(448,421,y)
 b[:,:,3]=np.maximum(b[:,:,3],np.rint(a[:,:,3]*collar*sm(3,-1,x-edge)))
 def sweep(F):
  path=[(278,838),(361,865),(436,896),(509,930),(575,978),(632,1024),(755,1159)]
  lift(F,path,[(('wind',-6),11.8,1.19),('trail',6.3,2.71)])
  F.move(F.Y(337,603),('back',-5,3),('late',4,-5))
 def flick(F):
  # Length is mostly horizontal towards the edge.
  F.bend(F.X(877,923),(887,481),(1023,569),(('wind',1),-16,1.14),('late',-8,2.38),rot=.84)
 S.parts.append(('porcelain lock',extra(cut,1.01,1019.4),sweep,(0,0,0,0)))
 S.parts.append(('rose filament',extra(thread,1.956,1019.4),flick,(0,0,0,0)))
def sunset(S):
 # The narrow outside glint can move over the warmer fan that rests on
 # the shoulder. Only a narrow overlap needs additional paint.
 reg=np.s_[300:,1360:]
 src=S.base[reg].copy()
 y,x=(np.mgrid[300:1280,1360:2048].astype('f4')+.5)/2
 lines=[(154,762,789),(192,776,803),(232,789,820),(274,805,839),(315,825,859),(360,847,884),(401,872,908),(435,892,930),(466,911,951),(491,927,970),(518,946,992),(550,967,1019),(577,982,1044),(609,999,1073),(640,1015,1100)]
 l,r=[curve(y,lines,j) for j in [1,2]]
 panel=np.zeros_like(S.base)
 tile=panel[reg];tile[:]=src
 tile[:,:,3]=np.rint(src[:,:,3]*sm(-.5,.56,x-l)*sm(158,194,y))
 # Extend the side of the diffuse mass in the direction of its growth.
 # On the lower section the shadow and arm keep their original positions.
 left=l-1.8-cv.min(np.maximum(x-l,0)*.17,5.)
 paint=cv.remap(src,np.float32(2*left-1360.5),2*y-300.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 base=S.base[reg]
 m=sm(188,240,y)*sm(.3,3,x-l)
 base[:,:,:3]=np.rint(src[:,:,:3]*(1-m[:,:,None])+paint[:,:,:3]*m[:,:,None])
 overlap=sm(1.,-.44,x-l-10-6*sm(405,516,y))
 mask=sm(184,228,y)
 base[:,:,3]=np.rint(src[:,:,3]*(1-mask)+255*overlap*mask)
 # Trace just beyond the last warm ink line, excluding the blurred
 # islands of old background attached to the outside of the highlight.
 rim=curve(y,[(161,791),(194,802),(230,816.5),(270,834.5),(310,853.5),(340,868.5),(370,885.5),(400,903.2),(420,915.8),(430,922.3),(450,936.1),(470,950.4),(490,965.5),(510,981.4),(530,998.27),(550,1016.52),(555,1021.4),(580,1045.2),(640,1108)])
 trim=sm(202,255,y)
 tile[:,:,3]=np.rint(tile[:,:,3]*(1-trim+trim*sm(2.16,.91,x-rim)))
 # Roll the shoulder's existing midtone under the moving lower tip.
 target=942+(y-553)*.32
 flat=cv.remap(src,2*target-1360.5,2*y-300.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 fade=sm(520,562,y)*sm(944,960,x)
 base[:,:,:3]=np.rint(base[:,:,:3]*(1-fade[:,:,None])+flat[:,:,:3]*fade[:,:,None])
 base[:,:,3]=np.rint(base[:,:,3]*np.maximum(sm(1023,1021.4,x),sm(603,625,y)))
 def swing(F):
  path=[(175,782),(250,808),(335,852),(435,912),(526,978),(621,1053),(751,1164)]
  lift(F,path,[(('wind',9),8.4,1.22),('trail',4.2,2.46)])
  F.move(F.Y(289,562),('tip',-3.9,2.7),('bow',1.8,-1.4))
 S.parts.append(('copper glint',extra(panel,.806,1020.9),swing,(0,0,0,0)))
