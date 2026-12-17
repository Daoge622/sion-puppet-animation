from sidewind import *
from ribbon import lift
step=2
edge=(82,58,0,72)
@pixels
def common(F):parent(F,(448,306),3.54)
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 w=X(288,160)*Y(134,355)
 F.bend(w,(297,129),(53,612),('wind',10.6,1.14),('trail',-7,2.58),rot=.81)
 F.move(w*Y(221,573),('back',-15,-5),('tip',-14,2))
 F.move(O(626,182,121,134,-19),('silk',11,-7),('dress',3,0))
 F.move(O(421,457,62,160,28),('back',6,-2),('tip',2,-2))
 F.move(O(643,460,49,74,-20),('hem',3,-2))
def curl(F):
 X,Y=F.X,F.Y
 # Follow the hook back across the sleeve after the leading arc has lifted.
 path=[(110,663),(194,814),(258,903),(326,937),(407,931),(483,863),(544,718),(600,611),(660,540)]
 lift(F,path,[('back',8.8,1.02),('late',-6.5,2.34)],Y(155,290))
 F.move(Y(135,404),('wind',-19,-20),('trail',7,-7))
 F.move(Y(381,640),('tip',-12,16),('bow',9,-5))
 F.move(F.oval(923,412,120,143,19),('tip',-7,-9))
def prepare(S):
 pair(S,(-.115,-.20))
 y,x=grid(S)
 # The return crosses the cuff on the foreground side. Keep the cuff in the base.
 s=S.base.copy();b=part(S,3)
 fence=np.interp(y,[0,155,235,367,503,550,601,640],[647,724,763,730,705,661,561,510])
 g=sm(0,2,x-fence)*sm(68,122,y)
 # Trace the two edges of the ink where the return strand crosses the cuff.
 knots=[588,597,600,606,612,618,624,630,636,640]
 l=np.interp(y,knots,[593,574,569,560.5,553.6,547.4,542,537.7,534,531.8])
 r=np.interp(y,knots,[605,589,583.5,573.5,566.5,558.7,551.5,546.1,541.6,539.5])
 stroke=sm(-.5,.55,x-l)*sm(-.56,.4,r-x)
 clear=sm(576,580,x)*sm(580,593,y)
 fine=np.maximum(stroke,clear)
 v=np.where(y>588,fine,g)
 patch=s.copy();patch[:,:,3]=np.rint(s[:,:,3]*v)
 fix=np.where(y>588,np.maximum(sm(-3.,0,x-l)*sm(2,-1,x-r),sm(573,579,x)),g)
 mixer(S.base,b,fix)
 S.parts.append(('return curl',patch,pixels(curl),(0,0,56,66)))
