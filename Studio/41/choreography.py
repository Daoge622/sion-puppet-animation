from standing import *
step=2
edge=(0,0,0,68)
@pixels
def common(F):
 w=F.Y(622,379)
 F.move(w,('breath',.4,3.19),('lean',2.8,0))
 F.turn(w,(481,604),('lean',.46))
 F.turn(F.Y(291,193),(484,272),('turn',1.48))
 F.move(F.Y(296,201),('head',.61,1.8),('blink',0,.23))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 w=X(406,340)*Y(212,349)*Y(476,412)
 F.move(w,("wind",-15,-3),("tip",-10,-5))
 F.move(O(390,326,39,112,14),("late",-5,-1))
 F.move(X(439,336)*Y(381,494),('dress',-12,-3),('hem',-10,-8))
 F.move(O(418,558,60,97),('silk',-6,-4))
 F.move(X(483,375)*Y(509,640),('dress',-6,-3))
 F.move(X(483,532)*X(602,538)*Y(424,579),('silk',-6,-2),('hem',-4,-3))
 F.move(O(490,399,12,50),('silk',-2,.3))
def prepare(S):
 pair(S,(-.13,-.10))
 rear(S,0,1,guide([(230,531),(300,542),(359,553),(421,574),(495,605)]),211,278,bank(1,(528,195),(691,483),1.06),'loose threads',(0,0,0,0))

