from sidewind import *
step=2
edge=(0,0,0,66)
@pixels
def common(F):parent(F,(606,366))
@pixels
def main(F):
 # Keep both sleeves fixed under the hair.
 F.move(F.oval(602,559,26,106,6),('silk',-3,.52))
 F.move(F.oval(651,570,29,95,-7),('silk',-2,.3),('cuff',1.2,.2))
 F.move(F.oval(805,372,39,117,-13),('tip',4,0))
def prepare(S):
 pair(S,(-.24,-.10))
 def left(F):
  w=F.X(484,323)
  F.bend(F.Y(234,361),(474,232),(318,636),('wind',16,1.14),('trail',-9.2,2.74),rot=.83)
  F.move(w*F.Y(246,605),('tip',-25,-8),('bow',-6,-9))
  F.move(F.oval(296,501,152,74,-35),('back',1,-13),('trail',-7,-4))
 # The lower fan crosses the edge at an angle. No sleeve pixels in the tip control.
 rear(S,0,2,guide([(185,446),(334,473),(473,486),(525,490),(579,528),(640,532)],False),243,366,left,'outward sweep',(0,0,0,195))
