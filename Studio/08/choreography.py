# Distinct depths. He lifts his arm before her eyes settle; the sleeve follows.
from native import *
edge=edge(0,0,190,154)
step=2
@pixels
def common(F):
 if F.x.max()<610:return
 zone=F.zone([(500,0),(1024,0),(1024,640),(609,640),(603,384),(519,219)],22)
 F.move(zone*F.Y(464,331),('breath',.24,1.65),('lean',1.19,.1))
 F.turn(zone*F.Y(249,186),(711,247),('turn',.98),('smile',-.77))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(O(603,158,61,57,42),('tip',1,1),('wind',.5,-1.1))
 # Support both crossed arms.
 F.bend(X(805,931)*Y(305,408)*Y(574,397),(763,312),(944,387),('dress',-16,1.12),('hem',-13,2.36),rot=.66)
 F.move(O(900,435,82,82,-18),('puff',9,-10),('trail',8,-5))
 F.move(O(790,498,55,102,-18),('hem',20,-9),('silk',-10,3))
 F.bend(Y(371,540)*X(719,854),(805,404),(1014,608),('dress',-12,1.08),('trail',8,2.38),rot=.52)
 F.move(O(912,607,76,84),('hem',14,-6))
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 # There is clean air between the two figures, including between the fingers and the curl.
 arm=poly(src,[(0,0),(183,0),(288,212),(510,312),(602,351),(604,558),(482,640),(0,640)])>0
 fg=src.copy();fg[~arm]=0;S.base[arm]=0
 def hand(F):
  X,Y,O=F.X,F.Y,F.oval
  reach=pulse(.54,1.38,1.82,2.25)+.46*pulse(6.48,.91,.35,1.73)
  F.turn(X(17,231),(77,331),(reach,-2.9),('partner',1.52))
  F.move(X(79,352),(reach,8,-1.2),('partner',3,4))
  F.turn(X(356,444),(428,434),(reach,-3.4),('breath',1.8))
  F.move(X(411,332)*Y(451,520)*O(308,488,142,87,13),('cuff',8,7),('puff',-6,13))
  F.move(Y(486,531)*O(417,531,51,63,6),('silk',-7,10))
  F.move(O(109,365,132,224,-27),('partner',5,6),('breath',6,-3))
  F.move(O(240,599,131,122,-22),('dress',14,8))
 S.parts.append(('reaching sleeve and wrist',fg,pixels(hand),(35,108,0,55)))
 # Use the back-hair plate only on the covered side of the shoulder.
 back=part(S,1);body=part(S,2)
 m=sm(730,786,x)*sm(110,146,y)*sm(424,380,y)
 clear=(cv.dilate(body[:,:,3],np.ones((7,7),'uint8'))<3)&(x>739)

 # Match the cool cast shadow on the newly revealed portion.
 dark=sm(151,282,y)*sm(971,855,x)
 back[:,:,:3]=np.rint(back[:,:,:3]*(1-.47*dark[:,:,None]))
 clean=(cv.dilate(body[:,:,3],np.ones((13,13),'uint8'))<7)
 d=cv.distanceTransform(np.uint8(clean),cv.DIST_L2,5)
 mixer(back,src,sm(0,9,d))
 # Nothing from the original skirt may travel on the far side of the hair.
 cutoff=np.interp(x,[750,808,836,904,950,990,1024],[352,345,333,330,323,368,382])
 m*=np.maximum(sm(cutoff+8,cutoff-2,y),sm(251,12,body[:,:,3].astype('f4')))
 # The isolated lowest tuft projects past this silhouette.
 inair=(x>906)&(x<1008)&(y>305)&(y<365)&clean
 back[inair]=src[inair]
 back[:,:,3]=np.rint(back[:,:,3]*m)
 mixer(S.base,body,sm(759,789,x)*sm(126,161,y)*sm(409,377,y)*sm(254,228,body[:,:,3].astype('f4')))
 # Small overlap at the root conceals the transition between donor and source.
 def fan(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(X(775,866),(754,199),(1007,262),('wind',-21,1.08),('trail',-11,2.56),rot=.75)
  F.move(X(810,995),('bow',4,-24),('tip',5,9))
  F.move(O(944,183,129,66,-9),('back',9,-13),('late',-5,8))
  F.turn(Y(241,362)*X(800,942),(901,321),('tip',-11),('late',8))
 S.rear.append(('far hair',back,pixels(fan),(0,0,48,0)))
 def curl(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(358,418),(623,306),(687,448),('back',-20,1.22),('tip',-14,2.2),rot=.77)
  F.move(Y(361,457),('bow',12,-7),('tip',-5,-4))
  F.turn(Y(412,509),(671,437),('late',-22),('tip',19))
  F.move(O(651,479,32,66,-5),('trail',10,7),('bow',-4,4))
 cut(S,'silver hook',[(506,250),(650,277),(663,318),(658,354),(692,366),(701,376),(711,408),(725,438),(743,481),(750,510),(740,542),(560,534)],curl,pad=1,edge=free)
 lip(S,669,232,6.5,-.51)
 eye(S,[(613,228),(618,222),(630,224),(640,230),(639,244),(631,245),(617,235)],[(616,229),(625,224),(638,232)],13,
  ['9aa0b7','f6f6ff'],'223454',width=.68,span=.75,pupil=(629,234,8,7),rim=1.1,hair=[11])
 eye(S,[(641,191),(656,175),(672,170),(682,185),(678,198),(660,207),(650,202)],
  [(643,193),(656,178),(676,173)],21,['f8f3ff','bec0d6'],'222a4b',width=.82,outer=1,span=.72,pupil=(664,187,11,12),rim=1.4,hair=[11])
