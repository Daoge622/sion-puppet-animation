from nape import *
step=2
edge=edge(0,96,185,193)
bow=pulse(1.33,1.15,1.37,2.76)+.64*pulse(6.88,.86,.42,1.28)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 # Scapula, collar and upper arm share one small breath.
 F.move(1,('breath',.28,2.6),('lean',.85,0))
 head=Y(258,158)
 F.turn(head,(922,242),(bow,-1.42),('turn',.96),('head',.57))
 F.move(head,(bow,-1.2,1.75),('partner',1.46,1.1))
@pixels
def main(F):
 O=F.oval
 F.move(O(924,159,27,49,-5),('back',-2.4,1),('trail',-.7,.4))
 F.move(O(989,179,47,62,-27),('tip',-2.7,1.4),('bow',2,-.7))
def prepare(S):
 short_hair(S,False)
