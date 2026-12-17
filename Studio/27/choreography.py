"""The elbow opens, the wrist turns upwards, the fingers uncurl last."""
from native import *
step=2
edge=edge(102,0,0,115)
reach=pulse(.32,1.94,1.86,2.12)+.51*pulse(6.56,1.13,.46,1.63)
openhand=shift(reach,20)
reply=pulse(2.67,1.18,.26,1.58)+.57*pulse(7.51,.61,.38,1.11)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(Y(532,148)*X(-32,142)*X(383,171),('breath',4,5.8),('lean',4,3),(reach,9,-2.6))
 F.turn(X(-17,151)*Y(546,215)*X(392,177),(91,356),(reach,1.6),('partner',-1.24))
 F.move(O(115,309,113,86,31),(reach,5,-4),('puff',.61,-.45))
 F.move(O(116,409,81,43,34),(reply,2.4,2.1),('cuff',1.6,-2.3))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(O(82,526,91,132,-32),('dress',10,5),('puff',-5,-7))
 F.turn(Y(456,609)*X(60,230),(142,447),('hem',5.2),(reach,-2.18),('puff',1.63))
 F.move(O(224,599,104,101,29),('silk',-12,3),('breath',6,4))
def prepare(S):
 y,x=grid(S)
 bound=np.interp(x,[67,130,164,198,207,220,250,280,346,421,560,640],[421,451,460,469,475,484,506,537,586,615,600,586])
 fg=S.base.copy()
 window=sm(96,165,x)*sm(2.,-1.,y-bound)
 fg[:,:,3]=np.rint(fg[:,:,3]*window)
 release=sm(164,194,x)*sm(.1,1.6,bound-y)
 A=S.base[:,:,3].astype('f4')/255
 B=fg[:,:,3].astype('f4')/255
 exact=np.clip((A-B)/np.maximum(.0001,1-B),0,1)
 S.base[:,:,3]=np.rint(np.where(B>.995,A*(1.-release),exact)*255)
 def hand(F):
  X,Y,O=F.X,F.Y,F.oval
  cuff=F.matte(2,14);palm=F.matte(1,12)
  F.turn(X(187,272),(170,397),(reach,-6.7),('breath',1.5),('partner',1.45))
  F.move(X(193,409),(reach,12,-.6),(reply,-4,3))
  F.turn(X(379,441),(426,476),(openhand,-4.75),(reply,2.5),('head',2.4))
  F.move(O(361,421,69,53,6)*cuff,('cuff',2.6,-3.7),(reach,-1.6,-3))
  F.move(O(401,531,59,45)*cuff,('puff',3,4),('silk',2.7,-4))
  F.move(Y(447,515)*O(267,464,99,65,25),('cuff',3.7,-4.6),(reply,-2,3))
  F.turn(X(511,555)*O(556,432,63,47,-22,.39)*palm,(499,469),(openhand,-2.9),(reply,4.1))
  F.move(Y(458,424)*O(486,421,48,30,12,.38),(openhand,1.7,-3.6),(reply,1,2.3))
  F.move(Y(499,522)*O(507,508,47,35,-17),(reply,-1.4,3.7),(openhand,3,-2))
 S.parts.append(('outstretched hand',fg,pixels(hand),free))
