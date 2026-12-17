"""Moving mattes from supplied locks, preserving exposed linework from original."""
from native import *
def plates(S,left,right,loop,front):
 src=S.base.copy();bg=part(S,3)
 # Suppress the tiny fork left in the wrist underpaint where a fine strand crossed it.
 wrist=bg[811:887,910:960,:3]
 patch=poly(wrist,[(20,17),(27,18),(30,29),(26,36),(17,49),(14,45),(22,32)])
 wrist[:]=cv.inpaint(wrist,patch,4,cv.INPAINT_NS)
 y,x=grid(S)
 def path(rows):
  ys,xs=zip(*rows)
  return np.interp(y[:,:1],ys,xs).astype('f4')
 def take(label,a,action,margin=free):
  plate=src.copy()
  plate[:,:,3]=np.rint(plate[:,:,3]*np.clip(a,0,1))
  if label in ('temple fan','back sweep','outer arc'):
   n,z,stats,_=cv.connectedComponentsWithStats(np.uint8(plate[:,:,3]>5))
   plate[:,:,3][z!=np.argmax(stats[1:,4])+1]=0
  S.parts.append((label,plate,pixels(action),margin))
 def matte(idx):return part(S,idx)[:,:,3].astype('f4')/255
 l,r,t=map(matte,[14,16,15])
 clear=cv.dilate(bg[:,:,3],np.ones((7,7),'uint8'))<1
 # Do not pick up the returning neckline inside the part without a head.
 ls=sm(424,479,y)*sm(737,683,x)
 rs=sm(476,552,y)*sm(1094,1126,x)
 split=path([(575,1147),(632,1143),(661,1151),(692,1165),(736,1186),(775,1202),(810,1206),(854,1257),(921,1305),(980,1321),(1009,1326),(1032,1362),(1090,1382),(1121,1387),(1142,1384),(1199,1413)])
 lb=path([(540,670),(674,648),(695,649),(737,654),(780,650),(810,613),(843,557),(878,528),(908,490),(970,514)])
 rb=path([(606,1105),(690,1075),(733,1118),(775,1126),(810,1140),(848,1161),(871,1157),(892,1132),(908,1134),(924,1164),(974,1214),(1017,1235),(1107,1277),(1199,1300)])
 la=np.maximum(l,clear*sm(2,-1,x-lb))
 # Separate the triangular lock behind the left arm from the curl in
 # front. This rear lock is pinned to the shoulder and narrows to a point.
 diag=path([(688,663),(711,636),(726,622),(750,602),(773,580),(807,560),(834,544),(847,537),(862,531)])
 rear=sm(-1,1,x-diag)*sm(702,718,y)*sm(870,855,y)*sm(668,646,x)
 leftedge=path([(702,662),(724,648),(744,629),(765,611),(785,594),(801,579),(817,566),(829,554),(840,546),(851,538),(860,533)])
 # Limit the separated tip to its own taper, well clear of the arm.
 la*=1-rear
 la*=1-sm(813,842,y)*sm(-1,1,x-path([(810,550),(827,540),(843,536),(853,535),(867,532),(896,531),(923,537),(955,559)]))
 la*=sm(975,948,y)
 # Retain the continuous flyaways in the negative space, but never
 # use an exposed skirt pixel to fill a strand. Preserve AA at contact.
 ra=np.maximum(r,clear*sm(0,4,x-rb))
 gate=path([(790,1151),(858,1164),(904,1196),(969,1237),(1022,1265),(1057,1276),(1100,1284),(1137,1284),(1199,1294)])
 ra=np.where(y>830,np.maximum(r,sm(0,3,x-gate)*clear),ra)
 ra*=1-sm(1136,1154,y)*sm(1378,1367,x)*sm(1302,1333,x)
 # Keep the inner silk thread intact as it crosses the outside hook.
 ra*=1-sm(997,1012,y)*sm(1086,1061,y)*sm(1307,1323,x)*sm(3,0,x-path([(1006,1315),(1035,1332),(1081,1355)]))
 ra=np.maximum(ra,r)
 # Use the two supplied contours between the crossing filaments. The
 # outside arc tapers off before re-entering the narrow inside thread.
 ra*=1-sm(968,990,y)*sm(1088,1066,y)*sm(1320,1333,x)*sm(1374,1354,x)*sm(2,-1,x-path([(991,1341),(1004,1330),(1030,1318),(1058,1284)]))
 ra*=1-sm(974,1010,y)*sm(1093,1065,y)*sm(1263,1277,x)*sm(6,0,x-path([(987,1257),(1034,1284),(1070,1288)]))
 ra*=1-sm(1127,1136,y)*sm(1355,1370,x)*sm(1402,1393,x)
 ra=np.maximum(ra,r)
 ra=np.where((y>979)&(y<1073)&(x>1307)&(x<1399),np.maximum(r,ra*sm(4,1,abs(x-path([(977,1300),(1001,1316),(1015,1324),(1045,1342),(1075,1358)])))),ra)
 ra=np.where((y>1119)&(y<1148)&(x>1362),np.maximum(r,ra*sm(2.5,.5,abs(x-path([(1119,1376),(1132,1380),(1148,1385)])))),ra)
 # Root transitions are fully overlapped before any angle is applied.
 # Taper the two threads where they pass behind the free curl.
 la*=1-sm(784,817,y)*sm(822,804,y)*sm(0,-5,x-diag)*sm(522,552,x)
 la*=1-sm(886,926,y)*sm(955,945,y)*sm(536,558,x)*.18
 take('temple fan',la*sm(0,.5,ls),left)
 outer=sm(-.55,.55,x-split)*sm(619,659,y)
 outer=np.where((y>977)&(y<1109),sm(1371,1393,x),outer)
 outer=np.where((y>=1109)&(y<1148),sm(-.3,1,x-path([(1109,1393),(1126,1386),(1134,1383),(1149,1380)])),outer)
 take('back sweep',ra*sm(0,.5,rs)*(1-outer),right,edge(0,0,0,142))
 narrow=1-sm(908,980,y)*sm(1001,983,y)*sm(1361,1347,x)
 take('outer arc',ra*sm(0,.5,rs)*outer*narrow,loop,edge(0,0,0,118))
 # The small hook is on part 15, separated from 16 by a narrow gap.
 # Rejoin at rest using the pixels already painted in that gap.
 spine=path([(907,1003),(921,1025),(944,1056),(961,1080),(976,1097),(990,1111),(1005,1123),(1018,1131),(1036,1135)])
 width=np.interp(y[:,:1],[912,947,971,993,1011,1028],[6,3,1.75,3.6,6.3,9.5])
 tip=sm(width+1.1,width-.5,abs(x-spine))*sm(920,942,y)*sm(1038,1015,y)
 mid=sm(1103,1075,x)*sm(683,736,y)*sm(983,947,y)
 c=np.maximum.reduce([r*mid,t,tip])
 take('cuff ringlet',c,front)
 # Restore only the revealed cloth. In particular the silhouette of the
 # fingers belongs to the original. The skirt stays behind all four locks.
 replace=np.maximum(sm(.35,1,ls)*np.maximum(sm(5,-2,x-lb),l),sm(.35,1,rs)*np.maximum(sm(-5,2,x-rb),r))
 replace=np.maximum(replace,sm(710,649,x)*sm(740,798,y)*sm(1022,963,y))
 replace=np.maximum(replace,sm(863,913,x)*sm(819,922,y)*sm(1140,1095,y))
 near=cv.GaussianBlur(cv.dilate(c,np.ones((9,9),'uint8')),(0,0),1.8)
 replace=np.maximum(replace,sm(.04,.82,near)*sm(715,751,y))
 replace=np.maximum(replace,sm(665,702,y)*sm(662,643,x)*sm(920,862,y))
 replace=np.maximum(replace,sm(1111,1128,x)*sm(768,836,y))
 replace=np.maximum(replace,sm(625,587,x)*sm(993,949,y)*sm(490,518,y))
 # Restore the rear lock only once, with a tapered end in the hidden area.
 # Close the gap between the sleeve and the lock behind it using the
 # untouched original region. The revealed tip does not need extra paint.
 keep=sm(704,724,y)*sm(868,854,y)*sm(-.5,1.8,x-leftedge)*sm(680,660,x)
 keep=np.maximum(keep,sm(685,701,y)*sm(833,803,y)*sm(653,640,x)*sm(634,643,x))
 keep=np.maximum(keep,sm(582,605,x)*sm(646,624,x)*sm(809,848,y)*sm(901,885,y))
 keep=np.maximum(keep,sm(791,830,y)*sm(866,857,y)*sm(1168,1157,x)*sm(1128,1146,x))
 mixer(S.base,bg,replace*(1-keep))
 # A stray line that crossed the old lock used to stop in mid air.
 # Fade the isolated end only. Keep the surrounding AA on the silhouette.
 a=S.base[806:865,520:595]
 q=(np.arange(520,595)[None,:]-leftedge[806:865])
 a[:,:,3]=np.rint(a[:,:,3]*sm(-1.25,.7,q))
 # The small dark crossing drawn through both left locks should not end
 # with a hard stub on the skirt after the moving curl departs.
 u,v=np.mgrid[837:874,526:568]
 dst=S.base[837:874,526:568,:3]
 m=np.uint8((np.abs(u-(850+(v-534)*.68))<2.8)&(v>534)&(v<551))*255
 dst[:]=cv.inpaint(dst,m,3,cv.INPAINT_NS)
