from nape import *
step=2
edge=edge(0,104,198,214)
bow=pulse(.74,1.58,1.84,2.67)+.59*pulse(6.77,1.06,.51,1.31)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 # Scapula, collar and upper arm share one small breath.
 F.move(1,('breath',.28,2.1),('lean',.85,0))
 head=Y(310,195)
 F.turn(head,(804,285),(bow,-1.42),('turn',.96),('head',.57))
 F.move(head,(bow,-1.2,1.75),('partner',1.46,1.1))
@pixels
def main(F):
 O=F.oval
 F.move(O(805,213,24,61),('wind',-2.8,1.1))
 F.move(O(868,212,46,85,-26),('tip',-3.3,1.6),('late',2,.8))
def prepare(S):
 short_hair(S,True)
