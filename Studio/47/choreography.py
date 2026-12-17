from motion import sm,np
from native import pixels,edge as edges
edge=edges(0,110,0,60)
step=2
def prepare(S):pass
@pixels
def common(F):pass
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 left=X(500,320)*Y(27,318)
 right=sm(599,801,F.x-.35*np.maximum(0,F.y-414))*Y(0,200)
 # Stiff underfold stays attached at the overlap with the shin.
 F.bend(left,(420,35),(228,382),('dress',14,1.03),('hem',-7.4,2.3),rot=.78)
 F.move(left,('hem',-15,-6),('puff',4,-9))
 F.bend(right,(540,37),(884,256),('puff',-14.2,1.02),('cuff',7.2,2.6),rot=.92)
 F.move(right,('hem',8,-19),('dress',2,-10))
 F.move(O(677,387,85,158,18)*X(611,659),('hem',9,-7))
 F.move(O(294,106,120,123),('silk',-11,-9),('cuff',1,6))
 F.move(O(663,110,149,95,-15),('silk',8,-9),('hem',7,3))
 F.move(X(714,830)*Y(188,105),('trail',12,-6),('tip',5,-9))
