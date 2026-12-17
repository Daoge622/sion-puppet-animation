# Wide shot. The shoes stay planted. The girl's hand follows the shoulder.
from native import *
edge=edge(0,24,0,0)
step=1
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 close=pulse(.59,1.66,1.63,2.18)+.6*pulse(6.08,1.06,.25,1.94)
 man=X(508,557)*Y(374,242)
 F.move(man,('partner',2,2.5),(close,-2.4,.7))
 F.turn(Y(119,63)*X(513,552),(582,80),(close,-2.2),('partner',1.5),('blink2',-.4))
 F.move(X(538,562)*Y(120,57),('blink2',0,.6))
 F.body((493,134),(497,201),(475,298),.51,region=X(562,509),angle=.85)
 F.move(X(572,508)*Y(302,169),(close,2.3,-1.3))
@pixels
def main(F):
 O,X,Y=F.oval,F.X,F.Y
 # His jacket follows the arm.
 F.move(O(561,27,34,21,-22),('tip',-2.8,1.1))
 F.move(O(607,36,19,33),('bow',-1.8,.5))
 F.move(O(451,248,38,35,-35),('hem',-8,-6),('silk',-4,2))
 F.move(O(485,252,26,36),('dress',-4,1))
 # Skirt spreads around both legs, with extra lift on the open left edge.
 F.bend(Y(245,318)*X(553,486),(473,249),(429,366),('dress',11.5,1.04),('hem',8,2.34),rot=.5)
 F.move(Y(239,333)*X(483,382),('cuff',-9,-7),('puff',-5,-5))
 F.move(O(501,335,33,72,-14),('silk',-7,2))
 F.move(O(483,109,26,22),('wind',-1.3,1))
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 leg=part(S,3);dress=part(S,4)
 # The provided leg plate already continues behind the scallop.
 lower=(x<519)&(y>381)
 leg[lower]=src[lower]
 belt=(x<525)&(y>=347)
 use=sm(347,361,y)*sm(525,512,x)
 mixer(S.base,dress,use)
 def legs(F):
  pass # The skirt is on the plate in front.
 S.rear.append(('legs behind pleats',leg,pixels(legs),free))
 # The fine hook passes over the skirt. Reattach its missing antialiased tip.
 lock=part(S,5)
 m=sm(162,184,y)*sm(477,446,x)
 clean=(x<445)&(y>172)&(y<305)&(cv.dilate(dress[:,:,3],np.ones((4,4),'uint8'))<4)
 lock[clean]=src[clean]
 lock[:,:,3]=np.rint(lock[:,:,3]*m)
 S.base[clean&(x<443)&(y>187)]=0
 S.base[(x<429)&(y>208)&(y<251)]=0
 bound=(x<451)&(y>221)&(y<313)&(cv.dilate(lock[:,:,3],np.ones((4,4),'uint8'))>1)
 S.base[bound]=dress[bound]
 # Close interpolation over the four pixels of skirt beneath the hook.
 # Along this interval the contour above and below the crossing is straight.
 gate=(x>392)&(x<430)&(y>279)&(y<304)
 xx=x[gate];yy=y[gate]
 border=700.02-yy
 k=sm(279.,284.,yy)*sm(304.,298.,yy)*sm(430.,425.,xx)*sm(392,403,xx)
 alpha=sm(-.68,.68,xx-border)*255
 shade=sm(296,281,yy)
 color=np.array([255,255,255])-shade[:,None]*[17,16,11]
 tint=sm(419,429,xx)*sm(291,300,yy)
 color-=tint[:,None]*[17,19,20]
 S.base[gate]=np.rint(S.base[gate]*(1.-k[:,None])+np.c_[color,alpha]*k[:,None])
 def fly(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(178,229),(454,165),(383,269),('wind',27,1.13),('trail',-16,2.48),rot=.73)
  F.move(X(452,373)*Y(177,242),('tip',-11,-9),('back',-7,-6))
  F.turn(Y(231,281),(407,252),('tip',15),('late',14))
  F.move(O(425,285,27,39,-9),('bow',-6,6))
 S.parts.append(('left tips',lock,pixels(fly),free))
 eye(S,[(494,127),(499,124),(505,126),(506,134),(500,136)],[(495,128),(500,126),(504,130)],6,
  ['898699','dbd7e7'],'4c4455',width=.48,pupil=(501,130,4,3),span=.84,rim=.55)
 eye(S,[(560,44),(564,40),(568,39),(568,48),(562,50)],[(561,46),(563,42),(567,40)],5,
  ['b0a8ba','fff8f8'],'4f4859',width=.47,outer=1,rim=.43,pupil=(565,44,3,3),channel='blink2')
