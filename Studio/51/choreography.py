from sidewind import *
from puppet import module
from ribbon import lift
step=5
edge=(0,0,0,0)
@pixels
def common(F):
 z=F.Y(1910,1076)
 F.turn(z,(741,1486),('lean',.62))
 F.move(z,('breath',.86,6.8),('lean',4.3,0))
 F.turn(F.Y(703,491),(737,675),('turn',1.27),('head',-.32))
 F.move(F.Y(718,505),('head',1.2,4.8),('blink',0,.46))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 # Skirt hangs away from the knees. The inner edge at each leg stays at rest.
 w=X(554,153)*Y(1696,2196)
 F.bend(w,(526,1636),(142,2314),('dress',-10.2,1.07),('hem',4.6,2.25),rot=.8)
 F.move(w,('hem',33,31),('puff',8,4))
 r=X(904,1410)*Y(1295,2248)
 F.bend(r,(931,1455),(1414,2318),('dress',10.2,1.19),('cuff',-4.2,2.74),rot=.77)
 F.move(r,('hem',-4,36),('cuff',9,17))
 # Just 15 pixels of padding at the right. The train can fall in, but
 # cannot blow beyond the canvas at the end of a recovery.
 F.move(r,(np.sqrt(.007+F.signal('dress')**2)*.5-F.signal('dress')*.5,-45,0))
 # The weight of the dark overskirt leads the finer white pleats.
 F.move(Y(1732,2278)*Y(2656,2451)*X(20,496)*X(1520,1019),('hem',50,-7),('silk',22,-6))
 F.move(O(412,2202,271,456,11),('silk',19,-14),('puff',16,5))
 F.move(O(1174,2234,321,476,-24),('silk',24,-15),('puff',16,8))
 F.turn(X(538,458)*Y(951,1263)*Y(1810,1692),(503,1031),('lean',.98),('breath',-.29))
 F.move(O(1084,463,126,191,-24),('silk',14,-6),('cuff',8,2))
 F.move(O(440,492,94,147,22),('silk',-13,4))

def prepare(S):
 if S.settings.get('restore_dialogue',True):module(S.path/'restore.py').restore(S.base)
 pair(S,(-.13,-.10));lip(S,765,600,11)
 def temple(F):
  lift(F,[(655,507),(787,472),(904,453),(1026,470),(1150,544),(1265,595)],[('wind',18,1.04),('trail',7.2,2.57)],F.Y(681,804))
  F.move(F.Y(703,1236),('tip',-35,-12),('late',14,-8))
  F.move(F.Y(681,927)*F.X(463,361),('trail',-25,-13),('late',-19,6))
 # Only the isolated hair matte is allowed to travel across the white sleeve.
 # The donor has a clean sleeve but the matte stops short of the tapered tips.
 near=S.base.copy(); under=part(S,3)
 zone=np.s_[640:1340,260:671]
 y,x=np.mgrid[640:1340,260:671].astype('f4')+.5
 m=part(S,16)[zone][:,:,3]/255.
 src=near[zone];p=src[:,:,:3].astype('f4')
 for pts,width in [([(1086,440),(1100,446),(1121,454),(1140,464),(1150,473),(1167,488)],3.1),([(1190,594),(1212,599),(1234,598),(1256,596),(1286,588)],2.15),([(890,530),(915,535),(942,542),(966,549),(978,554)],1.95),([(844,574),(882,585),(909,598),(940,617)],1.64)]:
  yc,xc=zip(*pts)
  d=np.abs(x-np.interp(y,yc,xc))
  t=sm(yc[-1],yc[-2],y)*sm(yc[0],yc[1],y)
  m=np.maximum(m,t*sm(width+.8,.28,d))
 m=np.where(x<np.interp(y,[675,770,925,997,1050,1117],[436,444,431,453,417,410]),sm(1118,1075,y),m)
 # Remove any sleeve edge and use one taper for each filament over the stole.
 m*=1-sm(1102,1140,y)*sm(10,-4,x-np.interp(y,[1100,1168,1200,1300],[424,470,509,531]))
 w=sm(857,905,y)*sm(995,979,y)*sm(511,529,x)
 m=m*(1-w)+w*sm(94,159,p[:,:,1])*sm(641,615,x)
 near[:,:,3]=0
 src[:,:,3]=np.rint(S.base[zone][:,:,3]*m*sm(649,672,y))
 fence=np.interp(y,[650,726,809,937,1035,1137,1258,1340],[605,606,614,653,594,621,653,620])
 mix=sm(660,696,y)*sm(1338,1292,y)*sm(6,-21,x-fence)
 mixer(S.base[zone],under[zone],mix)
 S.parts.append(('near curl',near,pixels(temple),free))
 def curl(F):
  w=F.Y(607,800)*np.maximum(F.X(1077,1274),F.Y(983,1228))
  lift(F,[(548,935),(713,1081),(890,1241),(1037,1349),(1179,1302),(1265,1212),(1347,1250)],[('back',-20.3,1.11),('late',12.4,2.66)],w)
  F.move(w*F.Y(790,1299),('wind',47,-56),('tip',38,9))
  F.move(w*F.Y(745,1101),(np.sqrt(.007+F.signal('wind')**2)*.5+F.signal('wind')*.5,-33,0))
  F.move(w*F.oval(1373,961,116,224,-9),('trail',17,-26))
 # No underpaint from the inner fan may escape under the raised arm.
 # Bind the free hook from the painting itself with the root on the bow.
 cut(S,'swept curl',[(1032,603),(1560,595),(1558,1388),(1101,1388),(1085,1000),(1072,942),(1074,870),(1040,796)],curl,pad=5,edge=free)
