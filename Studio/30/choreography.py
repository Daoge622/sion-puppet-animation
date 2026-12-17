"""Reaching into the light. Release the fingers one at a time.
Drive the phalanges from the palm, with a distinct, soft pink cuff."""
from native import *
edge=edge(0,0,118,120)
step=2
def prepare(S):
 # A hesitation and a smaller echo. The second gesture starts with the thumb.
 life=S.settings['life']
 lift=(pulse(.39,1.53,1.14,2.14)+.67*pulse(5.81,1.49,.43,1.64)-.32)*life
 curl=(pulse(2.17,1.23,.68,1.43)+.55*pulse(7.08,.81,.15,1.47)-.32)*life
 offer=shift(lift,13)
 S.sig.update(raisehand=lift,fold=curl,offer=offer)
 def finger(hinge,tip,angle,lag,shorten,opening):
  def arc(F):
   dx,dy=np.subtract(tip,hinge)
   t=((F.x-hinge[0])*dx+(F.y-hinge[1])*dy)/(dx*dx+dy*dy)
   g=sm(.01,.40,t);u=sm(.27,.88,t)
   F.turn(g,hinge,(('fold',lag),angle),(('offer',lag),opening),('partner',.64))
   F.bend(g,hinge,tip,(('fold',lag+10),angle*.62,1.64),(('offer',lag+7),.84*opening,1.78),rot=.84)
   F.move(u,(('fold',lag+15),-dx*shorten,-dy*shorten))
  return arc
 cut(S,'index',[(405,0),(552,0),(551,100),(527,193),(514,249),(514,277),(398,271)],finger((472,253),(518,24),3.94,12,.025,-1.7),pad=2)
 cut(S,'middle',[(552,0),(680,0),(679,106),(634,188),(597,251),(589,272),(588,297),(519,284),(510,213)],finger((551,272),(644,28),-.86,8,.032,.62),pad=2)
 cut(S,'ring',[(685,67),(762,75),(752,180),(682,278),(645,321),(629,336),(570,291),(591,276),(628,190)],finger((621,299),(730,110),-4.77,3,.044,1.05),pad=2)
 cut(S,'little',[(628,345),(656,303),(715,249),(781,208),(818,270),(669,405)],finger((646,341),(774,253),-7.8,-2,.065,1.57),pad=2)
 cut(S,'thumb',[(194,254),(360,276),(397,322),(400,398),(328,425),(230,387)],finger((364,365),(249,306),6.73,1,.032,-2.35),pad=2)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 u=Y(674,471)
 F.move(u,('raisehand',-15.1,-6.2),('breath',4.5,5.8),('lean',-7.1,1.9))
 F.turn(Y(640,475),(533,464),('offer',-3.76),('partner',1.79),('fold',1.23))
 F.move(O(506,373,248,204,0,.83),('fold',-.8,1.61),('raisehand',-1.42,-1.36))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 cuff=F.matte(2,13)
 F.turn(X(739,826)*cuff,(792,640),('cuff',-6.85),('offer',-4.75))
 F.move(O(835,542,103,94,-23),('puff',-7,11),('silk',-4,-8.4),('raisehand',-9,5))
 F.move(O(955,593,87,71),('hem',-8,-11.5),('silk',-2,-6))
 F.move(cuff*O(700,617,115,62),('offer',-13.7,2.4),('cuff',-6.5,-9))

