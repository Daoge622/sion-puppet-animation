"""Two pulses of tension, a smaller response and a long release.
Horizontal streaks and the dark sleeve are already present on the source."""
from native import *
edge=edge(207,150,215,213)
step=3
grip=pulse(.58,.64,1.18,2.24)+.68*pulse(5.23,.82,.78,2.76)
catch=shift(grip,12)
respond=shift(grip,26)
letgo=pulse(2.21,.87,.4,1.09)+.8*pulse(6.96,.92,.52,1.47)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 edgef=X(1076,666)
 held=Y(-49,184)*X(-87,323)
 F.move(held*edgef,(grip,-21,12),(catch,4,-5),('breath',3,5.3),('lean',-6,2))
 F.move(held*X(612,887),(grip,-19,0),('lean',-5,0))
 F.turn(held*edgef,(544,293),(catch,-2.05),('partner',1.16),(letgo,1.28))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 arm=F.matte(2,13);fingers=F.matte(0,18)
 glove=F.matte(1,27);sleeve=F.matte(3,16)
 F.move(O(421,102,195,143,35)*glove,(grip,-9,7),('puff',6,5))
 F.move(O(227,149,101,90,13),('cuff',-6,-8),('partner',-4,-6))
 F.move(O(97,285,173,120,9),('dress',8,5),(grip,7,0))
 F.move(O(457,210,182,114,34)*arm,(grip,-1,1.8),(respond,-2,3))
 for ix,(px,py,amt) in enumerate([(554,434,5.6),(626,395,4.7),(691,355,4.2),(743,317,3)]):
  squeeze=shift(grip,ix*3)
  F.turn(O(px,py,48,82,-29,.34)*arm,(px-34,py-67),(squeeze,amt),(letgo,-.28*amt))
  F.move(O(px,py,41,51,9)*arm,(squeeze,-1,-3.1))
 # The smaller hand closes a beat later, pivoting about the wrist.
 F.turn(X(476,243)*Y(248,411)*fingers,(421,358),(respond,-2.8),(letgo,1.1),('partner',-1.8))
 F.move(O(331,377,150,80,-29)*fingers,(respond,4,4))
 for j,(px,py,a) in enumerate([(78,552,4.0),(160,590,4.5),(269,563,3.3)]):
  F.turn(O(px,py,72,179,23,.31)*fingers,(px+52,436),(shift(respond,4*j),-a),(letgo,1.5))
 F.move(O(310,540,50,84,19)*fingers,(respond,2,-5))
 F.move(sleeve,(grip,-4.1,0),(catch,-2.4,0),('cuff',-3.4,0))
 F.move(O(805,118,100,130,24),('silk',-5.1,.7),('cuff',-2.3,1))
 F.move(O(887,307,127,70,15),('puff',-6,.5))
def prepare(S):
 pass

