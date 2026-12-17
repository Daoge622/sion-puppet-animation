# A different color key on the standing pose. The original long canvas and
# the cut at the bottom of the painting are retained.
from native import *
edge=edge(0,0,0,95)
step=2
@pixels
def common(F):
 F.move(F.Y(1332,1191),('breath',.2,1.89),('lean',1.2,.12))
 F.turn(F.Y(1306,1189),(488,1255),('lean',.5))
 F.turn(F.Y(1108,1038),(484,1072),('turn',.8),('head',-.26))
@pixels
def main(F):
 from support import exclude
 stay=F.Y(1317,1434)*F.X(409,490)*F.X(671,573)
 exclude(F.f,lambda field: free_end(F),stay)
def free_end(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(O(451,978,63,46),('wind',2,-.5))
 # Tiny wisps along the raised elbow. Leave the hand and arm in contact.
 F.bend(X(412,347)*Y(1254,1141),(386,1003),(317,1180),('back',13,1.15),('late',-8,2.42),rot=.51)
 F.move(X(375,299)*Y(984,1137)*Y(1260,1158),('tip',-14,6),('trail',8,5))
 F.move(O(366,1192,37,42,-17),('trail',-13,3),('late',-6,3))
 # Avoid dragging the leg along with the lower hem.
 release=(1.-X(342,481)*X(692,520)*Y(1291,1435))*Y(1573,1484)
 F.move(Y(1223,1453)*release,('dress',40,-7),('hem',18,9))
 F.bend(X(551,680)*Y(1209,1345)*Y(1550,1390),(500,1287),(746,1372),('dress',-19.5,1.12),('hem',-10,2.28),rot=.53)
 F.move(O(699,1427,137,124,22),('puff',-14,-12),('trail',8,14))
 F.move(O(386,1453,159,172,-19),('hem',-13,17),('cuff',6,-18))
 F.turn(X(476,348)*Y(1257,1391),(437,1311),('silk',7),('late',-7))
 F.move(O(519,1344,108,115,29),('puff',11,-7))
 F.move(O(449,1274,81,141,-13),('silk',6,2))
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 far,body,skirt,coat,silk,fore=[part(S,i) for i in (1,2,3,4,5,14)]
 # Exterior alpha comes from the approved cutout. Use the hidden strands
 # where the sleeve and its falling ruffles overlap.
 outside=(cv.dilate(body[:,:,3],np.ones((8,8),'uint8'))<5)&(x>533)&(y<1328)
 far[outside]=src[outside]
 fringe=(far[:,:,3]>0)&(far[:,:,3]<255)&(x>539)&(y>1092)&(y<1321)&~outside
 color=cv.dilate(far[:,:,:3],np.ones((4,4),'uint8'))
 far[fringe,:3]=color[fringe]
 clean=(far[:,:,3]>0)&(x>530)&(y>1115)&(y<1320)&(~outside)
 green=clean&(far[:,:,1].astype('f4')>(far[:,:,0].astype('f4')+far[:,:,2])*.5-7)
 far[green,:3]=np.maximum(far[green,:3],[103,61,95])
 far[green,1]=np.clip((far[green,0].astype('f4')+far[green,2])*.5-22,10,235)
 far[:,:,3]=np.rint(far[:,:,3]*(1.-sm(1281,1316,y)*sm(645,587,x)))
 far[:,:,3]=np.rint(far[:,:,3]*sm(518,555,x)*sm(979,1016,y)*sm(1336,1321,y))
 rear=sm(536,558,x)*sm(1002,1038,y)*sm(1339,1326,y)
 mixer(S.base,body,rear*sm(255,221,body[:,:,3].astype('f4')))
 # The underskirt donor carries the last three pleats of the bolero.
 # Lift those original pixels out before restoring the dress underneath.
 lace=poly(src,[(579,1309),(586,1303),(596,1299),(601,1294),(611,1287),(622,1283),(625,1298),(618,1302),(612,1306),(609,1313),(604,1314),(599,1319),(589,1323),(578,1326),(570,1324)])>0
 coat[lace]=src[lace]
 # Remove a pink reflection from the unused edge of the underskirt.
 shade=(x>541)&(x<627)&(y>1256)&(y<1333)
 # Diffuse the scalloped trim only within the hidden region.
 h=cv.cvtColor(skirt[:,:,:3],cv.COLOR_RGB2GRAY)
 marks=(cv.morphologyEx(h,cv.MORPH_BLACKHAT,np.ones((7,7),'uint8'))>8)&shade
 marks=(cv.dilate(np.uint8(marks),np.ones((4,4),'uint8'))>0)&(cv.erode(skirt[:,:,3],np.ones((13,13),'uint8'))>240)
 heal(skirt,marks,3)
 # Carry the continuous color bands over the old contact shadow.
 z=skirt[1260:1348,525:654]
 yy=y[1260:1348,525:654];xx=x[1260:1348,525:654]
 high=np.interp(xx,[525,543,559,579,600,614,634],[1276,1298,1311,1291,1286,1283,1305])
 low=np.interp(xx,[525,540,552,571,587,604,620,634],[1334,1343,1342,1339,1330,1320,1313,1309])
 shadow=sm(high-3,high+6,yy)*sm(low+5,low-2,yy)*sm(531,548,xx)*sm(644,618,xx)
 br=sm(1324,1345,yy)
 light=np.exp(-((xx-549-(yy-1272)*.5)/11)**2)
 cloth=np.array([231,201,193])+br[:,:,None]*[14,13,13]+light[:,:,None]*[19,39,44]
 cloth-=sm(585,616,xx)[:,:,None]*sm(1334,1290,yy)[:,:,None]*[16,30,34]
 z[:,:,:3]=np.clip(np.rint(z[:,:,:3]*(1-shadow[:,:,None])+cloth*shadow[:,:,None]),0,255)
 coat[:,:,3]=np.rint(coat[:,:,3]*sm(1161,1187,y))
 mixer(S.base,skirt,sm(1182,1209,y)*sm(1342,1336,y)*np.maximum(sm(1209,1220,y),sm(382,400,x))*np.maximum(sm(493,516,x),sm(434,417,x)))
 yy=y[1188:1347,335:451];xx=x[1188:1347,335:451]
 outer=np.interp(yy,[1188,1207,1227,1244,1266,1291,1314,1335,1346],[423,417,411,404,398,387,380,375,372])
 end=np.interp(yy,[1188,1255,1285,1313,1336,1346],[429,428,415,399,387,378])
 t=sm(1188,1207,yy)*sm(1346,1332,yy)*sm(end,end-3,xx)
 tone=np.array([255,254,253])-sm(16,0,xx-outer)[:,:,None]*[8,14,14]
 tone-=sm(1220,1197,yy)[:,:,None]*[13,27,28]
 tone-=np.exp(-((xx-outer)/.77)**2)[:,:,None]*[59,77,68]
 patch=S.base[1188:1347,335:451]
 mixer(patch,np.uint8(np.clip(np.dstack([tone,255*sm(-.61,.6,xx-outer)]),0,255)),t)
 # Foreground chest lock with the fine loop continued over clear air.
 fore[:,:,3]=np.rint(fore[:,:,3]*sm(1064,1091,y)*sm(516,508,x))
 fore[:,:,:3]=src[:,:,:3]
 raw=cv.dilate(fore[:,:,3],np.ones((4,4),'uint8'))
 mixer(S.base,body,sm(1078,1102,y)*sm(1,30,raw.astype('f4')))
 freeair=(body[:,:,3]<5)&(x>387)&(x<422)&(y>1158)&(y<1201)
 freeair&=~(((x<403)&(y<1172))|((x>405)&(y>1166)))
 fore[freeair]=src[freeair]
 S.base[freeair]=0
 # The highlighted arc ends on the pink jacket.
 trace=poly(src,[(396,1189),(406,1193),(415,1198),(417,1208),(407,1211),(397,1206)])>0
 w=trace&(body[:,:,3]>251)
 fore[w,3]=np.clip(np.rint((body[w,:3].mean(1)-src[w,:3].mean(1))*1.9),0,255)
 fore[w,:3]=[83,67,96]
 coat[w,:3]=body[w,:3];S.base[w,:3]=body[w,:3]
 rear_l=(x<389)&(x>339)&(y>1151)&(y<1217)&(body[:,:,3]<5)
 S.base[rear_l]=src[rear_l]
 # Retain only the moving copy of the arc below the knot.
 air0=poly(src,[(391,1176),(407,1164),(422,1179),(412,1196),(381,1192)])>0
 S.base[air0&(body[:,:,3]<20)]=0
 # Clean isolated margin pixels that belong to the underlying bow.
 hair=fore[:,:,3];nc,lbl,stats,_=cv.connectedComponentsWithStats(np.uint8(hair>0))
 for i in range(1,nc):
  if stats[i,4]<28:fore[lbl==i]=0
 silk[:,:,3]=np.rint(silk[:,:,3]*sm(1134,1162,y)*sm(450,463,x+sm(1142,1187,y)*38)*sm(484,475,x))
 strip=cv.dilate(silk[:,:,3],np.ones((6,6),'uint8'))
 heal(S.base,(strip>3)&(y>1154),5)
 def fan(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(X(480,618),(531,1014),(752,1196),('wind',-22,1.15),('tip',-11,2.75),rot=.77)
  F.move(X(544,676),('trail',7,-25),('late',-8,13))
  F.move(O(705,1083,145,81,-9),('bow',7,-21),('tip',7,4))
  F.turn(Y(1136,1308),(584,1152),('late',-16),('back',-9))
  F.move(Y(1128,1298),('bow',13,-6))
 def lock(F):
  F.bend(F.Y(1081,1121),(493,1064),(409,1165),('back',21,1.1),('trail',14,2.15),rot=.62)
  F.turn(F.Y(1119,1165),(453,1141),('late',-14),('bow',7))
 def flare(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(1177,1244)*X(461,393),(441,1178),(328,1311),('dress',-18,1.16),('silk',-15,2.45),rot=.65)
  F.move(Y(1189,1307)*X(461,391),('cuff',7,8),('hem',11,5))
  F.bend(Y(1178,1232)*X(480,579),(538,1173),(661,1271),('dress',-21,1.15),('hem',-21,2.64),rot=.65)
  F.move(Y(1188,1310)*X(498,603),('puff',10,-17),('silk',14,10))
  F.move(O(586,1306,79,69,2),('cuff',9,14))
 def stream(F):
  F.bend(F.Y(1146,1174),(470,1134),(434,1213),('silk',29,1.22),('late',12,2.4),rot=.63)
 S.rear.append(('starlit ends',far,pixels(fan),free))
 S.parts.append(('scalloped jacket',coat,pixels(flare),free))
 S.parts.append(('bow',silk,pixels(stream),free))
 S.parts.append(('silver lock',fore,pixels(lock),free))
 lip(S,453,1056,5.3,-.03)
 eye(S,[(426,1025),(435,1021),(445,1026),(447,1042),(437,1047),(430,1044)],[(428,1027),(436,1024),(444,1028)],16,['dfc4c1','fff5ec'],'432842',width=.73,rim=1.2,pupil=(437,1035,7,9),hair=[15])
 eye(S,[(466,1017),(476,1010),(497,1007),(503,1012),(499,1035),(474,1034)],[(469,1019),(485,1010),(502,1013)],19,['ead1ce','faf1e4'],'36223e',width=.79,outer=1,rim=1.1,pupil=(489,1022,13,11),fringe=[
  ([(465,1004),(475,1002),(469,1023)],'998193835e75'),
  ([(476,1003),(484,1001),(478,1021)],'7f657f70526d'),
  ([(489,1004),(493,1003),(492,1018)],'644962513657'),
  ([(500,1004),(510,1006),(498,1037)],'7c5a7a553c60')])
 from eyelight import silk
 for lid in S.eyes:silk(lid,1.18,1.16,1.22)
 # Shift a short strip of the same fabric past the crossing blades.
 # Keep the painted edge, antialiasing, colour key and source crop.
 if S.settings.get('clear_grass',True):
  trim=S.base[1588:1692,510:614]
  v,u=np.mgrid[1588:1692,510:614].astype('f4')
  knot=[1588,1596,1604,1612,1625,1641,1658,1675,1689]
  l=np.interp(v,knot,[522.7,524.8,526.7,528.7,531.6,535.4,538.4,540.7,542])
  r=np.interp(v,knot,[581.7,584.3,586.7,589.3,592.5,597,601.4,604.5,606.3])
  seam=np.interp(v,knot,[560,561,562.4,563.55,565.35,567.12,568.83,570.27,571.57])
  refy=1560.+(v-1588)*.21
  srcl=515.+(refy-1560)*.27
  srcr=570.8+(refy-1560)*.38
  srcs=555.46+(refy-1560)*.169
  srcx=srcs+(u-seam)*np.where(u<seam,(srcs-srcl)/(seam-l),(srcr-srcs)/(r-seam))
  srcx=np.minimum(srcr-2.5,np.maximum(srcl+2.5,srcx))
  col=cv.remap(src[:,:,:3],srcx.astype('f4'),refy.astype('f4'),cv.INTER_CUBIC).astype('f4')
  col+=sm(l+8,l+24,u)[:,:,None]*np.array([2,4,10],'f4')
  col+=sm(1643,1690,v)[:,:,None]*np.array([0,-3,0],'f4')
  w=sm(1587,1595,v)[:,:,None]
  trim[:,:,:3]=np.clip(np.rint(trim[:,:,:3]*(1-w)+col*w),0,255)
