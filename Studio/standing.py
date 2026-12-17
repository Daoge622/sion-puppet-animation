from sidewind import *
def turn(S,small):
 pair(S,(.17,.35))
 k=.624 if small else 1.
 def transform(x,y):return (x*k+(266 if small else 0),y*k+(93 if small else 0))
 def follow(F):
  r=transform(264,210);e=transform(129,636)
  F.bend(F.Y(r[1],r[1]+k*146),r,e,('wind',15.2,1.03),('trail',-7.7,2.5),rot=.78)
  F.move(F.X(r[0],e[0])*F.Y(r[1],e[1]),('tip',-18*k,-9*k),('bow',-11*k,-6*k))
  F.move(F.oval(*transform(184,561),68*k,170*k,17),('late',-15*k,5*k),('back',9*k,-6*k))
 pts=[(199,274),(315,253),(401,224),(452,228),(502,277),(589,247),(640,228)]
 path=[transform(x,y)[::-1] for y,x in pts]
 rear(S,0,2,guide(path,False),transform(0,212)[1],transform(0,310)[1],follow,'rear cascade',(130,0,0,0 if small else 164))
def stand(F,small):
 x,y=(498,278) if small else (366,298)
 w=F.Y(633,357) if small else 1
 h=F.Y(y+21,y-(86 if small else 131))
 F.turn(h,(x,y),('turn',1.52),('head',-.25))
 F.move(h,('head',.54,1.92),('blink',0,.31))
 F.move(w,('breath',.46,2.94 if small else 3.8),('lean',2.7,.2))
 F.turn(w,(x,614),('lean',.45))
def free(F,small):
 X,Y,O=F.X,F.Y,F.oval
 if small:
  F.bend(X(575,626)*Y(558,492),(566,348),(639,526),('back',-15,1.05),('late',7.7,2.67))
  F.move(O(593,344,41,90,-21),('tip',5,0),('back',5,-1))
  F.move(X(448,362)*Y(412,569),('dress',-14,-6),('hem',-10,-5))
  F.move(O(430,575,84,81),('silk',-5,-3),('hem',3,3))
  F.move(X(575,637)*Y(431,588),('hem',7,-3))
  F.move(O(542,391,12,54,-12),('silk',-1.65,.3))
 else:
  F.bend(X(504,597),(496,435),(594,630),('back',-17.5,1.08),('late',8.4,2.65))
  F.move(X(491,565)*Y(221,416),('tip',9,1),('back',6,-4))
  F.move(O(407,482,16,89,-5),('silk',-2.5,.33))
  F.move(O(446,493,16,82,-9),('silk',-2,.34))
  F.move(X(317,227)*Y(524,646),('hem',-8,0),('dress',-4,0))
  F.move(O(349,447,28,106),('wind',-3.3,.2))
