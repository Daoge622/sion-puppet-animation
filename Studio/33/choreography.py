from sidewind import *
step=2
edge=(0,0,0,58)
@pixels
def common(F):parent(F,(423,373),3.8)
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(O(579,268,99,116,-18),('silk',11,-6),('cuff',5,-1))
 F.move(O(247,176,93,92),('silk',-5,4),('dress',-2,2))
 F.move(O(238,303,77,78),('silk',-8,-3))
 F.move(X(565,658)*Y(258,391)*Y(511,414),('back',12,-2),('tip',9,-4))
 F.move(O(495,505,42,187),('wind',2.3,0),('trail',1,-.6))
 F.move(O(418,513,22,64),('silk',-1.5,.1))
def prepare(S):
 pair(S,(-.11,-.17));lip(S,428,351,8,-.21)
 def sweep(F):
  F.bend(F.Y(247,360),(307,230),(172,628),('wind',15.3,1.05),('trail',-7.9,2.7),rot=.81)
  F.move(F.Y(303,618)*F.X(281,138),('tip',-27,-7),('back',-11,-5))
  F.move(F.oval(201,436,66,114,22),('late',-14,-6),('bow',-5,4))
  F.move(F.X(233,316)*F.Y(342,620),('tip',7,-6),('late',-10,-4))
 rear(S,0,2,guide([(254,284),(370,331),(415,324),(471,303),(522,306),(581,344),(640,352)],False),269,372,sweep,'indigo',(166,0,0,174))
