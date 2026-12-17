# Rose ribbon. The two side locks trade the lead at the crest.
edge=(0,0,99,142)
step=3
from support import torso
def common(F):
 torso(F,(658,406),314,421,2.35,1.3,.7)
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 # The adjacent pink shoulder and neckline are fixed to the rib cage.
 # The wide locks are loose only outside the two points of contact.
 F.bend(X(493,419),(460,211),(418,638),('back',7.7,1.22),(('late',-7),2.2,2.9),rot=.56)
 k=.23 if F.scene.settings.get('edge_stream') else 1.
 F.bend(k*X(832,954),(819,200),(982,617),(('wind',-11),8.1,1.07),('trail',4.6,2.42),rot=.58)
 F.move(k*X(866,983)*Y(299,572),('tip',5.7,-16),('bow',8,6))
 F.move(O(633,173,155,108),('back',1.8,-.6),('tip',.7,.5))
def prepare(S):
 if S.settings.get('edge_stream'):
  from edgehair import rose
  rose(S)
 from plates import strip
 def curl(F):
  F.bend(F.Y(394,474),(444,384),(368,638),(('wind',-9),18,1.36),('trail',14,3.2),rot=.91)
  F.move(F.Y(395,547),('bow',-12,3))
 strip(S,'ribbon of hair',[(382,417,442),(400,412,436),(430,403,423),(460,391,409),(500,377,394),(530,368,385),(550,364.5,379.8),(566,363,376.5),(582,363,374.3),(600,363.9,374.8),(615,366,376.9),(625,368.5,379),(640,374,384.6)],curl,(525,552),-1.57,edge=(0,0,0,70))
 # Preserve the braided edges of the short ties. Only their free ends
 # pass over the fabric, leaving the knot and the ruffled seam untouched.
 from support import ties
 ties(S)
 S.lip=(670,361,16,-.1)
 S.eye([(542,294),(551,277),(574,267),(592,266),(606,269),(620,273),(631,291),(622,294),(623,317),(598,325),(575,330),(563,325),(551,306)],
  [(547,295),(586,273),(629,288)],35,['cc978a','fff6ef'],'321f2c',pupil=(588,299,32,31),rim=3,span=.75,offset=.055,
  fringe=[
   ([(526,254),(548,249),(560,311),(572,338),(559,321)],'927581785867'),
   ([(547,252),(550,254),(555,278),(564,303),(554,282)],'f4ececf0d7da'),
   ([(556,254),(562,253),(566,277),(572,296),(564,281)],'9c838f755662'),
   ([(572,250),(577,249),(586,283),(592,296),(582,283)],'897982a98b97'),
   ([(584,248),(607,252),(610,272),(616,293),(625,301),(609,290),(597,278)],'917c87ab99a3')])
 S.eye([(684,270),(700,256),(722,248),(742,245),(759,246),(773,257),(762,279),(755,301),(748,306),(695,306),(695,281),(686,288)],
  [(686,274),(726,251),(769,260)],39,['fff5eb','f9dfd5'],'301c2c',pupil=(727,279,31,30),rim=2.6,span=.76,outer=1,
  fringe=[
   ([(685,235),(696,230),(690,270),(683,294),(678,306),(685,273)],'967c85a89196'),
   ([(708,231),(717,230),(716,261),(714,274),(712,282),(712,268),(710,253)],'aa91968c727f'),
   ([(718,231),(724,232),(728,262),(729,272),(727,264),(724,254)],'957783866d75'),
   ([(727,230),(751,233),(746,253),(739,275),(735,283),(733,286),(735,275),(734,259)],'ad969f947b87'),
   ([(749,223),(759,229),(757,263),(752,285),(748,298),(751,279),(752,253)],'9d858f987b85'),
   ([(760,231),(785,233),(764,308),(756,310),(762,279)],'c1a9ae967983')])
 from eyelight import silk
 for eye0 in S.eyes:silk(eye0,1.47,1.18,1.33)
 for j,eye0 in enumerate(S.eyes):
  from motion import sm
  import numpy as np
  x,y,w,h=eye0.box
  yy,xx=(np.mgrid[y:y+h,x:x+w]+.5)/2
  if j==0:
   arc=np.interp(xx,[540,548,554,565,577,591,607,618,628],[295,283,279,274,271,270,271,274,283])
  else:
   arc=np.interp(xx,[685,693,704,715,723,737,749,758,772],[273,263,259,254,252,249,247,249,257])
  raw=eye0.orig[:,:,:3].astype('f4')
  # Blend contact only into the light side above the original lashes.
  edge0=sm(8,-2.1,yy-arc)
  eye0.hair=eye0.hair*(1-edge0[:,:,None])+raw*edge0[:,:,None]
  safe=sm(141,215,raw.mean(2))
  edge1=edge0*safe
  eye0.skin=eye0.skin*(1-edge1[:,:,None])+raw*edge1[:,:,None]
  if j==1:
   # Extend the narrow white rim light over the outside corner.
   hair=sm(.5,-.6,abs(xx-(758.5-(yy-251)*.132))-.48)*sm(289,274,yy)
   eye0.hair=eye0.hair*(1-hair[:,:,None])+np.array([254,238,238])*hair[:,:,None]
   eye0.cover=np.maximum(eye0.cover,hair)

 # Bridge the diagonal rear strand across the fully occluded contact patch.
 import numpy as np,cv2 as cv
 y,x=(np.mgrid[1160:1272,690:800].astype('f4')+.5)*.5
 yy=[580,584,588,592,596,600,604,608,612,616,620,624,628,632,636]
 l=np.interp(y,yy,[380,377,374.5,372,369.6,367.2,364.6,362.1,359.9,357.6,355.5,353,351,349.5,347.5])
 r=np.interp(y,yy,[390.5,388.4,386,383.9,381.7,379.5,377.2,375.1,373.3,371.8,370.2,368.9,367.5,366,364.5])
 dx=(x-l)/(r-l)
 origin=S.base[1160:1272,690:800]
 def read_row(y0,x0,w):
  return cv.remap(S.base,(2*(x0+w*dx)-.5).astype('f4'),np.full_like(x,2*y0),cv.INTER_LINEAR).astype('f4')
 w=((y-580)/56)[:,:,None]
 c=read_row(580,380,10.5)*(1-w)+read_row(636,347.5,17)*w
 a=np.clip(np.minimum(y-580,636-y)/6,0,1)*np.clip(np.minimum(x-356,385-x)/4,0,1)
 origin[:]=np.rint(c*a[:,:,None]+origin*(1-a[:,:,None]))
