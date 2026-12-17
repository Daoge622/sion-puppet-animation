from sidewind import *
step=2
edge=(0,0,0,60)
@pixels
def common(F):
 # Parent rotation includes the palm at the temple.
 torso(F,(549,330),201,347,3.71,2.38,1.08,1.28)
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(X(688,852)*Y(478,574),('dress',13,-12),('hem',7,-13))
 F.move(X(430,324)*Y(507,625),('hem',-12,-5),('dress',-7,2))
 F.move(O(510,467,48,127,28),('silk',-4,-1),('hem',2,1))
 F.move(X(382,275)*Y(219,366),('back',-10,-2),('tip',-6,1))
 F.move(O(378,514,67,66,-18),('wind',-13,3),('tip',-9,1))
def prepare(S):
 pair(S,(.14,-.09));lip(S,517,290,9,-.13)
 def outer(F):
  X,Y=F.X,F.Y
  F.bend(X(636,787),(606,234),(1011,417),('wind',-18.2,1.11),('trail',8.2,2.74),rot=.78)
  F.move(X(668,970),('back',12,-18),('tip',-2,-21))
  F.move(X(636,936)*Y(449,313),('late',7,-21),('bow',4,11))
  F.move(X(694,947)*Y(416,620),('late',-18,16),('back',-5,3))
 rear(S,0,2,guide([(162,633),(296,667),(360,680),(415,703),(493,683),(545,697),(640,758)]),211,298,outer,'high wind',(0,0,164,192))
