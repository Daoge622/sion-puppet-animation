from sidewind import *
@pixels
def common(F):
 torso(F,(392,420),260,454,3.15,2.3,1.12,1.7)
 F.move(F.oval(402,141,136,97,17),('wind',2.8,-1.2))
@pixels
def main(F):
 F.move(F.oval(369,538,37,113,-28),('wind',3.9,-1.2),('tip',1.5,0))
 F.move(F.oval(466,594,29,74,-14),('silk',-3,.43))
def locks(S,cup):
 pair(S,(.31,.48))
 b=1 if cup else 2
 def sweep(F):
  F.bend(F.Y(201,318),(258,194),(79,646),('wind',12.3,1.1),('trail',-7.3,2.48),rot=.83)
  F.move(F.Y(278,619)*F.X(237,84),('tip',-20,-8),('back',-14,-5))
  F.move(F.oval(137,561,66,171,22),('late',-8,3),('bow',6,3))
 rear(S,0,b,guide([(205,230),(381,263),(467,250),(549,229),(640,231)],False),227,328,sweep,'prism',(165,0,0,170))
 def drape(F):
  F.bend(F.Y(265,357),(609,253),(618,638),('back',-14 if cup else -17,1.03),('late',8.9,2.61),rot=.81)
  F.move(F.Y(313,586)*F.X(548,712),('tip',20,-7),('bow',8,-6))
  F.move(F.Y(318,597)*F.X(602,510),('wind',-14,2),('trail',4,-2))
  F.move(F.oval(650,530,47,139),('tip',7,-3))
 rear(S,0,b,guide([(226,585),(359,548),(452,485),(526,490),(640,492)]),278,379,drape,'temple ends',(0,0,0,139))
 # A few pixels of the outer eye tile also belong to the hair fence.
 # Prime the open-eye tile exactly as it will be restored after a blink.
 for e in S.eyes:
  x,y,w,h=e.box
  S.base[y:y+h,x:x+w]=e.orig
 lip(S,433,376,10,.41)
