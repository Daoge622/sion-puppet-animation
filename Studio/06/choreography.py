# A change of grip. The hand and card are one rigid unit.
from motion import pulse
edge=(0,0,0,83)
step=2
def common(F):
 F.move(F.Y(531,339),('breath',.18,1.82),('lean',1.04,.17))
 F.turn(F.Y(247,166)*F.X(415,478),(528,212),('turn',1.26),('head',-.34))
def main(F):
 O,X,Y=F.oval,F.X,F.Y
 coat=F.matte([0,3],13)
 left=F.zone([(248,382),(386,341),(479,331),(425,523),(426,663),(212,675)],36)
 F.bend(left*X(443,378)*Y(337,441),(407,324),(377,627),('dress',13,1.05),('hem',-8.4,2.3),rot=.43)
 F.move(O(407,509,66,119,14)*coat,('back',-7,1),('puff',-2,6))
 # The right sleeve is not an empty coat tail.
 F.move(O(679,555,43,118,-7)*coat*X(665,714),('dress',4,-4))
 # Arm follows a short pause on the second beat. Do not deform the prop.
 arm=Y(369,249)*X(465,402)*X(273,318)
 hand=Y(269,212)*X(444,396)
 raise_card=pulse(1.21,1.15,.84,1.74)-pulse(6.45,.96,.32,1.18)*.59
 if F.scene.settings.get('accent'):
  # Compose rotations at the moving wrist. On the card the two fields sum
  # to a single rigid transform R(a+b) with no change in scale.
  a=-3.85*raise_card+.89*F.signal('breath')
  b=-3.74*raise_card+1.96*F.signal('turn')
  F.turn(arm,(409,343),(a,1.))
  F.turn(hand,(365,223),(a+b,1.))
  F.turn(-hand,(365,223),(a,1.))
 else:
  F.turn(arm,(409,343),(raise_card,-3.3),('breath',.89))
  F.turn(hand,(365,223),(raise_card,-3.45),('turn',1.96))
 F.move(arm,(raise_card,1,-6),('lean',1,-4))
 F.move(O(589,183,32,62,-29),('wind',9,2),('tip',1,-2))
 F.move(O(465,174,29,48,11),('back',5,2),('late',-3,-1))
 F.move(O(509,116,58,39),('trail',2.4,1))
def prepare(S):
 S.eye([(487,152),(494,152),(501,154),(503,158),(503,165),(493,165),(489,161)],
       [(489,154),(497,155),(502,159)],6.1,['493329','977662'],'1c1110',width=.95,
       rim=1,span=.79,pupil=(496,159,6,5.1))
 S.eye([(522,161),(526,154),(533,152),(546,152),(542,163),(538,165),(527,163)],
       [(524,159),(534,154),(545,153)],7.6,['967564','6e5040'],'160f0d',outer=1,width=1.02,
       rim=1,span=.79,pupil=(535,158,8,5))
