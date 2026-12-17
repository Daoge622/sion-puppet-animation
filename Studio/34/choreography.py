from sion_layers import *
edge=(0,44,60,55)
step=2
@pixels
def common(F):
 torso(F,(761,298),168,361,3.8,2.6,1.39,1.4)
 F.move(F.oval(655,159,86,132),('wind',-4,-1.5))
@pixels
def main(F):pass
def sweep(F):
 X,Y=F.X,F.Y
 F.bend(Y(190,315)*X(730,858),(775,196),(1024,447),('wind',-19,1.02),('trail',7.2,2.64),rot=.72)
 F.move(X(739,1000)*Y(171,418),('tip',9,-26),('back',1,-6))
 F.bend(X(682,530)*Y(192,355),(699,210),(560,560),('back',18,1.06),('late',-10,2.8),rot=.85)
 F.move(X(652,506)*Y(199,445),('trail',-17,-8),('tip',-8,3))
 F.move(Y(259,636)*X(798,659)*X(508,631),('wind',-21,2),('tip',-6,-3))
 F.move(Y(280,628)*X(620,770)*X(909,788),('back',-15,0),('late',-8,-2))
def prepare(S):front(S,0,2,205,271,sweep,(0,0,123,125))
