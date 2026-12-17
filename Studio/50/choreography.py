from sion_layers import *
step=2
edge=(61,0,80,121)
@pixels
def common(F):
 torso(F,(412,296),165,315,3.1,2.7,1.39,1.61)
@pixels
def main(F):
 X,Y=F.X,F.Y
 F.move(F.oval(290,244,64,94,10),('wind',-6,1))
 # Lower arm is a single support. Bend the rightward mass along its diagonal.
 w=X(442,665)*Y(175,440)
 F.bend(w,(513,272),(838,635),('wind',-14,1.06),('trail',6.9,2.7),rot=.84)
 F.move(Y(276,619)*X(456,801),('back',20,-11),('tip',18,-14))
 F.move(Y(221,591)*X(483,677)*X(831,603),('late',-13,3))
 F.move(F.oval(368,560,70,173),('back',4,-1),('tip',3,0))
 F.move(F.oval(173,585,74,97),('hem',-6,-2))
def left(F):
 F.bend(F.X(219,122),(210,299),(4,347),('back',17.7,1.1),('tip',-8,2.65),rot=.83)
 F.move(F.X(221,40),('late',-3,-13),('wind',1,-13))
def prepare(S):
 cut(S,'over the arm',[(0,241),(197,225),(194,302),(171,330),(111,377),(57,391),(35,406),(24,425),(20,432),(0,433)],left,pad=1,edge=(58,0,0,0))
