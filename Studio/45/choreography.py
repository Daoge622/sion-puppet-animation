from sion_layers import *
edge=(40,50,0,60)
step=2
@pixels
def common(F):
 torso(F,(314,383),187,411,3.7,2.3,1.45,1.6)
@pixels
def main(F):pass
def sweep(F):
 X,Y=F.X,F.Y
 F.bend(Y(210,438)*X(448,305),(165,259),(265,486),('wind',-9.7,1.17),('trail',6.7,2.51),rot=.74)
 F.move(Y(305,631)*X(486,230),('wind',21,-3),('tip',15,-5))
 F.move(Y(335,625)*X(222,496),('wind',41,-19),('tip',28,-10))
 F.move(X(388,514)*Y(130,392)*Y(588,466),('back',18,-2),('late',11,4))
 F.move(F.oval(425,311,127,145,-19),('silk',11,-8),('cuff',4,3))
 F.move(F.oval(61,303,85,173,15),('silk',-6,-11),('dress',-3,-4))
def prepare(S):front(S,0,2,139,223,sweep,(40,0,0,148))
