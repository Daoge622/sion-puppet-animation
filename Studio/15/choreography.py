# Full length portrait. The head rests on the hand. A wide skirt describes
# a slower arc around the fixed knee, under the shorter scalloped jacket.
import numpy as np, cv2 as cv
from motion import sm
step=3
edge=(0,0,0,110)
def common(F):
 F.move(F.Y(1146,998),('breath',.2,1.82),('lean',1.18,.12))
 F.turn(F.Y(1131,993),(468,1100),('lean',.52))
 F.turn(F.Y(928,861),(472,891),('turn',.76),('head',-.22))
def main(F):
 from support import exclude
 stay=F.Y(1117,1240)*F.X(397,474)*F.X(661,552)
 exclude(F,lambda field: free_end(F),stay)
def free_end(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(O(435,795,71,59),('wind',2,0))
 F.move(O(405,858,16,29,11),('tip',1.6,-1))
 # Brace the two hem waves near the planted leg.
 opening=(1.-X(318,475)*X(695,511)*Y(1100,1240))*Y(1388,1267)
 F.move(Y(1020,1251)*opening,('dress',44,-9),('hem',15,7))
 F.bend(X(539,691)*Y(1009,1150)*Y(1390,1193),(488,1097),(734,1183),('dress',-17.8,1.1),('hem',-12.1,2.42),rot=.59)
 F.move(O(690,1236,136,129,32),('puff',-14,-10),('trail',6,12))
 F.move(O(376,1252,160,200,-21),('hem',-11,18),('cuff',8,-14))
 F.turn(X(459,325)*Y(1078,1229),(420,1125),('silk',9),('late',-5))
 F.move(O(512,1160,112,118,25),('puff',10,-7))
 F.move(O(434,1081,83,137,-17),('silk',5,1))
def prepare(S):
 from puppet import read,poly
 def part(i):return read(S.path/('part_%03d.png'%i))
 src=S.base.copy()
 y,x=(np.mgrid[:src.shape[0],:src.shape[1]].astype('f4')+.5)*.5
 back=part(0);body=part(2);skirt=part(3);coat=part(4)
 # Reveal the painted jacket donor at the intersection. All the tiny
 # translucent wisps in open air come directly from the original.
 region=sm(517,533,x)*sm(801,842,y)*(1-sm(1034,1122,y)*sm(641,577,x))*sm(1148,1136,y)
 air=(cv.dilate(body[:,:,3],np.ones((13,13),'uint8'))<2)&(x>529)&(y<1136)
 back[air]=src[air]
 back[:,:,3]=np.rint(back[:,:,3]*region)
 region2=sm(528,552,x)*sm(837,891,y)*sm(1137,1122,y)
 remove=sm(253,185,body[:,:,3].astype('f4'))*region2
 S.base[:]=np.rint(src*(1-remove[:,:,None])+body*remove[:,:,None])
 # Transfer the two flared parts of the bolero separately from the dress.
 waist=sm(980,1022,y)
 jacket=coat
 bow_zone=poly(coat,[(453,969),(470,969),(461,1005),(443,1021),(415,1032),(414,1013),(426,983)])>0
 jacket[bow_zone]=0
 jacket[:,:,3]=np.rint(jacket[:,:,3]*waist)
 K=sm(996,1023,y)*sm(1148,1141,y)
 patch=((x<421)|(x>472))&(K>0)
 under=skirt
 # Heal a small length of trim left on the clean plate.
 ping=(x>530)&(x<641)&(y>1060)&(y<1146)&(skirt[:,:,0].astype('f4')-skirt[:,:,1]>34)
 under[:,:,:3]=cv.inpaint(skirt[:,:,:3],cv.dilate(np.uint8(ping)*255,np.ones((4,4),'uint8')),5,cv.INPAINT_NS)
 S.base[patch]=np.rint(S.base[patch]*(1-K[patch,None])+under[patch]*K[patch,None])
 # The underskirt originally stopped at the pink hem. Carry about 20 units
 # of its weave into the previously occluded area, tapering to zero at both ends.
 patch=S.base[2010:2304,660:882]
 xx=x[2010:2304,660:882]; yy=y[2010:2304,660:882]
 # Monotonic boundary avoids a bump as the lace lifts.
 outer=np.interp(yy,[1005,1012,1022,1040,1060,1080,1100,1121,1136,1144,1152],[410.5,409,405,396,391,385,376,367,364,359,353.5])
 end=np.interp(yy,[1005,1065,1080,1100,1120,1130,1152],[415,415,408,399,388,382,358])
 inside=np.clip((end-xx)/18,0,1)
 tone=np.array([254,254,253])[None,None,:]-inside[:,:,None]*np.array([22,25,23])[None,None,:]
 tone-=sm(1043,1006,yy)[:,:,None]*[38,46,49]
 tone-=np.exp(-((xx-outer)/.55)**2)[:,:,None]*[62,67,65]
 k=(sm(1005,1021,yy)*sm(1152,1135,yy)*sm(end,end-3,xx))[:,:,None]
 alpha=sm(-.44,.44,xx-outer)
 patch[:]=np.clip(np.rint(patch*(1-k)+np.dstack([tone,alpha*255])*k),0,255)
 # The lifted hand is on the body plate. The two smaller locks are free below the elbow.
 wing=part(14)
 mask=(x<327)&(y>874)&(y<1012)
 wing[mask]=src[mask]
 wing[:,:,3]=np.rint(wing[:,:,3]*sm(829,876,y))
 cross=(x<382)&(y>875)&(y<1012)&(cv.dilate(wing[:,:,3],np.ones((4,4),'uint8'))>0)
 S.base[cross]=body[cross]
 # Keep the fine outline under the outer sleeve.
 short=part(13)
 zone=(x>326)&(x<370)&(y>970)&(y<1029)
 short[zone]=src[zone]
 m=(short[:,:,3]>0)&(y>966)
 S.base[m]=body[m]
 # Recover clean sleeve from its own plate below the crossing.
 patch0=poly(src,[(320,933),(343,961),(367,963),(359,981),(337,982),(322,973)])>0
 S.base[patch0]=body[patch0]
 # Foreground hook and the narrow line trailing from the end.
 front=part(15)
 front[:,:,3]=np.rint(front[:,:,3]*sm(869,904,y)*sm(510,498,x))
 front[:,:,:3]=src[:,:,:3]
 replace=(cv.dilate(front[:,:,3],np.ones((5,5),'uint8'))>0)&(y>894)
 mix=sm(894,915,y)
 S.base[replace]=np.rint(S.base[replace]*(1-mix[replace,None])+body[replace]*mix[replace,None])
 line=poly(src,[(398,973),(405,975),(393,992),(383,1006),(407,1018),(404,1022),(377,1008),(382,990)])>0
 line&=(body[:,:,3]<2)
 front[line]=src[line]
 S.base[line]=0
 # Remove the isolated end of the former thread from the neckline.
 base_m=poly(src,[(381,1005),(403,1011),(405,1021),(391,1014),(379,1010)])>0
 S.base[base_m]=body[base_m]
 # Bridge the thin thread at the turn using just the exposed line in the original.
 free=(x>378)&(x<408)&(y>977)&(y<1017)&(cv.dilate(body[:,:,3],np.ones((3,3),'uint8'))==0)
 front[free]=src[free];S.base[free]=0
 # The fine tip continues across the pink sleeve instead of ending in mid-air.
 tip=(x>394)&(x<402)&(y>1007)&(y<1018)
 jacket[tip,:3]=body[tip,:3]
 fader=cv.GaussianBlur(np.uint8((x>393)&(x<402)&(y>1007)&(y<1018))*255,(5,5),1)
 line_mask=(np.maximum(0,body[:,:,:3].mean(2)-src[:,:,:3].mean(2))/148.*fader)
 chip=tip&(body[:,:,3]>245)
 front[chip,:3]=[81,64,86]
 front[chip,3]=np.clip(np.rint(line_mask[chip]),0,255)
 # One pink ribbon can lift independently over the ivory fabric.
 ribbon=part(5)
 ribbon[:,:,3]=np.rint(ribbon[:,:,3]*sm(941,967,y)*sm(412,419,x)*sm(469,464,x)*sm(439,451,x+sm(962,992,y)*39))
 mc=cv.dilate(ribbon[:,:,3],np.ones((9,9),'uint8'))
 q=sm(957,974,y)*sm(6,32,mc.astype('f4'))
 use=(q>0)&(skirt[:,:,3]>235)
 # Reconstruct the light dress beneath the ribbon rather than reusing its outline.
 clean=cv.inpaint(S.base[:,:,:3],np.uint8((mc>3)&(y>955))*255,7,cv.INPAINT_NS)
 S.base[use,:3]=np.rint(S.base[use,:3]*(1-q[use,None])+clean[use]*q[use,None])
 def fan(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(X(467,603),(517,824),(738,1007),('wind',-25,1.18),('tip',-9,2.64),rot=.81)
  F.move(X(504,664),('trail',4,-23),('late',-9,11))
  F.move(O(678,902,139,75,-7),('bow',7,-17),('tip',7,4))
  F.turn(Y(935,1105),(568,964),('late',-17),('back',-12))
  F.move(Y(928,1101),('bow',14,-5))
 def left(F):
  F.bend(F.Y(853,920),(372,850),(303,1001),('back',15,1.21),('tip',-9,2.35),rot=.71)
  F.move(F.Y(847,980),('bow',-15,-4))
 def tail(F):
  F.bend(F.Y(965,985),(334,962),(363,1024),('trail',26,1.2),('tip',18,2.55),rot=.91)
 def hook(F):
  F.bend(F.Y(897,942),(478,879),(397,972),('back',18,1.03),('trail',12,2.35),rot=.71)
  F.turn(F.Y(930,978),(437,952),('late',-12),('bow',5))
 def flare(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(989,1062)*X(443,378),(425,989),(308,1115),('dress',-18,1.1),('silk',-15,2.23),rot=.72)
  F.move(Y(998,1117)*X(456,360),('cuff',6,8),('hem',10,5))
  F.bend(Y(985,1040)*X(459,565),(523,983),(642,1081),('dress',-17,1.1),('hem',-20,2.45),rot=.62)
  F.move(Y(998,1128)*X(487,589),('puff',10,-17),('silk',11,9))
  F.move(O(567,1115,73,64,4),('cuff',7,11))
 def stream(F):
  F.bend(F.Y(951,983),(458,946),(418,1024),('silk',27,1.19),('late',11,2.2),rot=.53)
 blank=(0,0,0,0)
 S.rear.append(('far locks',back,fan,blank))
 S.rear.append(('elbow lock',short,tail,blank))
 S.parts.append(('flared jacket',jacket,flare,blank))
 S.parts.append(('bow',ribbon,stream,blank))
 S.parts.append(('lifted lock',wing,left,blank))
 S.parts.append(('front lock',front,hook,blank))
 S.lip=(443.5,872,3.5,0)
 S.eye([(416,841),(425,839.5),(432.5,845),(434,858),(426,863),(420,863),(416,854)],
  [(417,843),(424,841.3),(432,846)],16,['e4cac1','fff4e8'],'352131',
  rim=.61,span=.85,pupil=(425,852,6.8,8),hair=[16])
 S.eye([(456,834),(466,829),(481,826),(487,831),(484,854),(466,853),(461,852)],
  [(457,836),(471,829),(486,830)],19,['e1c4b8','edd8c9'],'291828',
  outer=1,rim=.95,span=.81,pupil=(474,841,12,11),fringe=[([(455,828),(460,824),(456,840)],'57454b655560'),([(461,825),(465,822),(463,843)],'5c50596a5960'),([(464,822),(472,821),(466,842)],'4e414e554957'),([(477,819),(480,822),(479,840)],'4a3c4b52404a'),([(484,821),(493,829),(486,846)],'493d474e4147')])
 from eyelight import silk
 for lid in S.eyes:silk(lid,1.18,1.16,1.22)
