"""Low sun. The face stays turned away and the hand on her shoulder holds."""
from native import *
edge=edge(305,168,200,234)
step=3
sigh=pulse(1.65,1.52,.73,2.38)+.49*pulse(7.04,.96,.26,1.37)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 F.turn(Y(445,285)*X(945,667),(512,418),(sigh,-1.37),('lean',.49))
 F.move(Y(1118,831),('breath',.45,3.1),(sigh,-1,3.2),('partner',.4,1.55))
 F.move(X(710,960)*Y(1132,501),('partner',1.35,3.4))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 # Golden fringe. The tear highlights belong to the painted face.
 F.turn(X(424,301)*Y(83,240)*Y(482,304),(360,116),('back',3.8),('wind',1.8))
 F.move(O(267,248,48,85,-26),('tip',-4,3))
 F.move(O(361,262,46,65,-30),('late',-4,1))
 F.move(O(422,292,19,24,-5),('partner',-.55,.84),(sigh,.35,1.45))
 F.move(O(458,370,14,18,-32),('breath',.84,1.6),(sigh,1.5,1.67))
 # The resting hand, the contact shadow and her shoulder stay together.
 # The broad sheet of hair and the onlooker behind it remain one silhouette.
 F.bend(X(689,906)*Y(224,589)*Y(1043,794),(679,339),(1012,718),('wind',-8,1.1),('tip',-6.7,2.34),rot=.63)
 F.move(X(665,819)*O(766,615,115,183,-35),('trail',11,-16),('bow',-4,6))
 F.move(O(947,444,154,166,-24),('wind',7,-10))
 # Heavy seated skirt: support at knees and hips, free at the scallop.
 F.move(O(502,1172,129,154,22),('puff',10,-8),('silk',-4,6))
 F.move(O(645,1264,215,102,4),('cloth22',13,-9),('hem',-8,6))
 F.bend(X(724,217)*Y(1121,1396)*X(-70,151),(481,1113),(217,1516),('dress',4.6,1.1),('hem',2.1,2.25),rot=.67)
 F.move(O(400,1442,229,166,26),('silk',-17,7))
 F.move(O(871,1461,237,140,-15),('hem',-9,8))
def thin_hair(S):
 y,x=grid(S)
 t=np.array([(665,485),(680,471),(702,454),(725,438),(741,426),(769,405),(784,395),(806,378),(817,370),(839,355),(851,347),(877,331),(896,322),(915,313.6),(932,308),(944,304.9),(960,301.6),(978,300.1),(987,300.4),(1001,301.6),(1016,304.4),(1028,308.1),(1045,315),(1058,322),(1068,330),(1080,340),(1098,360)])
 center=np.interp(y,t[:,0],t[:,1])
 gate=(y>680)&(y<1095)
 delta=abs(center-x)
 zone=(delta<2.8)&gate
 # This hair crosses a narrow interval of open air between two sleeves.
 v=S.base
 line=v.copy();line[:,:,3]=0
 bare=zone&(y>802)&(y<978)
 line[bare]=v[bare]
 traced=zone&(~bare)
 line[traced,:3]=[250,202,164]
 line[traced,3]=np.rint(sm(1.28,.05,delta)*sm(680,720,y)*sm(1095,1052,y)*221)[traced]
 v[bare]=0
 heal(v,traced&(v[:,:,3]>252),3)
 # Carry the bright sleeve highlight through the departing hair.
 col=np.interp(y,[978,996,1016,1035,1048,1063,1072,1080,1091,1100],[300,300.8,304.5,310,316,325,333,341,355,375])
 m=((abs(col-x)<5.3)&(y>977)&(y<1095)&(v[:,:,3]>245))
 copy=v.copy();heal(copy,m,5)
 v[m]=copy[m]
 v[(x>296)&(x<304)&(y>979)&(y<995),:3]=[255,253,250]
 v[(y>=978)&(y<990)&zone&(x<np.interp(y,[978,984,990],[301,290,276]))]=0
 def fine(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(740,855),(419,753),(319,1048),('wind',10,1.22),('tip',9,2.43),rot=.64)
  F.move(Y(792,1020),('bow',-11,8),('late',-8,1))
 S.parts.append(('lit filament',line,pixels(fine),free))
def prepare(S):
 S.sig['cloth22']=np.roll(S.sig['puff'],14)
 y,x=grid(S);src=S.base.copy()
 thin_hair(S)
 # Extend the small golden fork behind the puffed sleeve, holding its root.
 side=part(S,14)
 cover=part(S,3)
 # Keep the top of the fork attached to the underside of the fingers.
 left=np.interp(y,[558,592,619,640,647,657,668,690,704,723,757,790,813,866],[374,375,373,378,364,356,343,333,335,341,356,368,352,337])
 mask=(y>603)&(y<871)&(x<left+1)
 side[mask]=S.base[mask]
 side[:,:,3]=np.rint(side[:,:,3]*sm(607,620,y))
 removal=sm(623,635,y)*sm(left+2,left-2,x)*sm(875,866,y)
 removal*=sm(803,777,y)+sm(777,803,y)*sm(340,331,x)
 S.base[:,:,3]=np.rint(S.base[:,:,3]*(1-removal))
 joint=(y>648)&(y<769)&(x<left+5)&(x>left-6)
 S.base[joint]=cover[joint]
 # Finish the covered edge with a single narrow crescent.
 xrim=np.interp(y,[608,634,652,670,685,700,717,725,741,759,775,789],[382,383,365,354,344,337,332,330,327,323,320,319])
 dt=x-xrim
 color=np.stack([np.interp(y,[634,765],[255,243]),np.interp(y,[634,765],[188,145]),np.interp(y,[634,765],[133,100])],axis=-1)
 k=sm(-19,-10,dt)*sm(630,671,y)*sm(773,735,y)
 pigment=np.maximum(k,sm(30,7,side[:,:,3].astype('f4')))
 side[:,:,:3]=np.rint(side[:,:,:3]*(1.-pigment[:,:,None])+color*pigment[:,:,None])
 alpha=sm(.75,-.7,dt)*sm(-24,-19,dt)
 side[:,:,3]=np.rint(side[:,:,3]*(1.-k)+255*alpha*k)
 side[:,:,3]=np.maximum(side[:,:,3],np.rint(255*sm(634,664,y)*sm(707,679,y)*alpha))
 side[(x>335)&(y>729)&(y<786)&(dt>2)]=0
 S.base[(x<left-2)&(y>721)&(y<787)]=0
 def fork(F):
  X,Y,O=F.X,F.Y,F.oval
  F.move(O(402,629,88,133,-28,.51),(sigh,1.46,-3),('partner',1,-2))
  F.move(O(400,775,87,92,-26),('puff',-5,-7),('cuff',6,-5))
  F.move(O(578,763,79,169,-41),('breath',4,3),('puff',-4,4))
  F.bend(Y(680,751),(351,632),(293,809),('wind',15,1.08),('trail',11,2.2),rot=.68)
  F.turn(Y(744,839),(305,731),('tip',11),('late',-8))
  F.move(O(253,758,65,96,24)*Y(644,716),('back',-12,-9),('tip',-4,6))
 S.rear.append(('pair of side tips',side,pixels(fork),free))
 # A curl in sunlight and a second curl in shade. Fill beneath them with the
 # original shaded sleeve. Preserve the gap between her forearm and lap.
 under=part(S,5)
 skirt=part(S,4)
 hair=part(S,15)
 a=hair[:,:,3].astype('f4')/255
 # Only the exposed end of each piece can leave the support.
 for j in [0,1]:
  r=sm(599,688,y)*sm(544,511,x) if j==0 else sm(631,735,y)*sm(538,578,x)
  m=a*r
  fg=S.base.copy()
  fg[:,:,3]=np.rint(fg[:,:,3]*m)
  inside=(cv.dilate(a,np.ones((5,5),'uint8'))>.01)&(r>.997)
  if j==0:
   # Complete the held shoulder's edge in the first ten pixels of the reveal.
   layer=under.copy()
   hand=sm(699,682,y)*sm(455,476,x)*sm(552,518,x)
   ramp=np.interp(y,[622,661,676,683,687,692],[1,1,.98,.98,.87,0])*hand
   mixer(layer,src[:,np.clip(np.arange(S.size[0])+59,0,1023)],ramp)
   # Continue the pale streaks beyond the silhouette across the shaded lap.
   # Rejoin the lap to the panel where the sleeve cutout ends.
   mixer(layer,skirt,sm(1038,1045,y)*sm(61,204,skirt[:,:,3].astype('f4')))
   clear=(layer[:,:,3]<251)&(y>1043)
   ramp=cover.copy()
   ramp[:,:,:3]=np.clip(np.rint(cover[:,:,:3]*[1.07,.94,.8]),0,255)
   layer[clear]=ramp[clear]
   # Color-match the pale hidden shoulder area back to the edges of the original weave.
   k=sm(676,696,y)*sm(990,960,y)*sm(390,423,x)*sm(542,506,x)
   k*=sm(26,56,cv.distanceTransform(np.uint8(under[:,:,3]>124),cv.DIST_L2,5))
   k*=sm(558,523,x)
   mixer(S.base,layer,k)
   inside|=(a<.8)&(x>431)&(x<472)&(y>1042)&(y<1062)&(cv.dilate(a,np.ones((9,9),'uint8'))>.3)
   mixer(S.base,layer,inside.astype('f4'))
   # Preserve the two line-thin extensions of the original tips.
   for pts,thick in [([(1039,502),(1050,509),(1060,516.5),(1070,526),(1080,537),(1090,552),(1098,564)],1.31),
    ([(1116,465),(1130,469),(1150,476),(1160,480),(1170,485),(1180,490),(1190,496),(1200,503),(1212,514),(1236,542)],1.22),
    ([(1090,465),(1110,468),(1130,473),(1140,477),(1150,480),(1160,484),(1170,490),(1180,496),(1190,503),(1200,510),(1222,530)],.86)]:
    low=np.interp(y,*np.array(pts).T)
    dd=abs(x-low)
    fall=sm(pts[0][0]-2,pts[0][0]+3,y)*sm(pts[-1][0],pts[-1][0]-18,y)
    bit=sm(thick+.56,thick-.66,dd)*fall
    need=(bit>0)&(fg[:,:,3]<96)
    fg[need,:3]=[177,81,49]
    fg[:,:,3]=np.maximum(fg[:,:,3],np.rint(bit*141))
    heal(S.base,(dd<thick+1.62)&(fall>.04),4)
   # Match skirt color to the painted cast shadow before restoring its
   # unoccluded version. Exclude the hair and bright contours from fitting.
   l,t,rgt,bt=373,995,682,1327
   sub=np.s_[t:bt,l:rgt]
   ref=src[sub].astype('f4')
   bg=skirt[sub].astype('f4')
   gap=(np.max(np.abs(ref[:,:,:3]-bg[:,:,:3]),axis=2)<87)&(a[sub]<.03)&(bg[:,:,3]>250)&(ref[:,:,3]>250)
   sigma=18.
   ratio=np.log((ref[:,:,:3]+19)/(bg[:,:,:3]+19))
   blur=cv.GaussianBlur(gap.astype('f4'),(0,0),sigma)
   scale=cv.GaussianBlur(ratio*gap[:,:,None],(0,0),sigma)/np.maximum(.0001,blur[:,:,None])
   bg[:,:,:3]=(bg[:,:,:3]+19)*np.exp(scale)-19
   restore=np.clip(bg,0,255).astype('u1')
   # Donor 4 misses a six-pixel triangular patch on her lap. Donor 3
   # supplies the continuous edge across it.
   hole=(y[sub]>=1041)&(x[sub]>432)&(x[sub]<469)&(restore[:,:,3]<254)
   restore[hole]=ramp[sub][hole]
   w=sm(1039,1056,y[sub])*sm(1297,1240,y[sub])*sm(379,405,x[sub])*sm(627,563,x[sub])
   w*=sm(131,239,restore[:,:,3].astype('f4'))
   mixer(S.base[sub],restore,w)
   # Protect the small notch between the forearm and the dress.
   g=(x>402)&(x<471)&(y>995)&(y<1044)&(a>.05)
   S.base[g,3]=cover[g,3]
   g=(x>415)&(x<464)&(y>1031)&(y<1056)
   tap=sm(1036,1044,y)*sm(1058,1048,y)*sm(401,425,x)*sm(468,457,x)
   mixer(S.base,ramp,tap)
   S.base[g,3]=cover[g,3]
   clean=(x>400)&(x<476)&(y>995)&(y<1055)&(S.base[:,:,3]<245)&(S.base[:,:,3]>1)
   p=S.base[clean,:3].astype('f4')
   p[:,1]=np.minimum(p[:,1],p[:,0]*.81);p[:,0]=np.maximum(p[:,0],205)
   S.base[clean,:3]=p
   # Soften the silhouette of the traveling fine locks at original res.
   fg[:,:,3]=cv.GaussianBlur(fg[:,:,3],(0,0),.49)
   def near(F):
    X,Y,O=F.X,F.Y,F.oval
    F.bend(Y(681,763),(463,674),(431,1114),('back',15,1.11),('tip',9.6,2.32),rot=.83)
    F.move(Y(740,1078),('bow',-9,6),('late',5,4))
    F.turn(Y(960,1121),(448,961),('trail',9),('tip',-7.6))
   S.parts.append(('sunlit forelock',fg,pixels(near),free))
  else:
   # A second lock passes across costume AND jacket. Use a local continuation
   # for the jacket since it is absent from the costume-only cutout.
   layer=S.base.copy()
   heal(layer,inside,7)
   t=sm(766,679,x)*sm(707,767,y)*sm(1072,977,y)*sm(40,240,under[:,:,3].astype('f4'))
   mixer(layer,under,t)
   mixer(S.base,layer,inside.astype('f4'))
   def long(F):
    X,Y,O=F.X,F.Y,F.oval
    F.turn(Y(700,945),(606,709),('back',5.9),('late',3.8))
    F.bend(X(666,807),(651,954),(1011,1086),('wind',-9.2,1.17),('tip',-7,2.8),rot=.75)
    F.move(O(934,1042,238,118),('trail',8,-16))
   S.parts.append(('dark trailing hook',fg,pixels(long),(0,0,82,0)))
