"""One hand settles first. A small pressure from the thumb is returned."""
from native import *
step=2
edge=edge(146,42,171,114)
hold=pulse(.65,1.24,1.5,2.1)+.57*pulse(6.36,1.15,.47,1.41)
answer=shift(hold,23)
release=pulse(2.96,.91,.4,1.66)+.46*pulse(7.9,.65,.12,.75)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 bridge=np.minimum(1.,X(-104,308)*X(1207,644))
 F.move(bridge,(hold,-3,-13),(answer,4,-3.7),('breath',.8,6.8),('lean',-9,3))
 F.turn(bridge,(463,285),(hold,-1.23),('partner',1.64),(release,.78))
 F.turn(X(381,149),(220,254),('breath',-1.9),(hold,-1.29))
 F.move(O(380,383,224,79,-1,.44),(hold,-.1,-2),(answer,1,-.5))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 # An open palm supports four fingertips. Keep the contact next to the nail.
 left=F.matte(0,12)
 right=F.matte(1,10)
 sleeve=F.matte(2,23)
 F.turn(O(449,138,147,57,-6,.48)*left,(313,167),(hold,1.76),(release,-1.09))
 F.move(O(515,124,46,31,-28)*left,(answer,-1.6,1.3))
 F.move(X(413,339)*O(360,242,113,90,-23,.56)*right,(hold,2.6,1.4),(answer,-5.8,.3))
 F.turn(X(408,357)*O(340,252,115,42,-14,.43)*right,(448,211),(answer,-.89),(release,.57))
 F.move(O(371,303,128,32,8,.47)*right,(answer,-2.8,1.3),(release,1.2,0))
 F.move(O(392,360,75,23,16,.38)*right,(shift(answer,9),-2.3,2.1))
 F.move(O(560,277,207,164,19,.77),('partner',3,1),(answer,-2,1.9))
 F.turn(X(665,856),(606,355),(answer,.95),('partner',-2),(release,.57))
 F.move(X(664,742)*O(758,369,135,118,-36,.58),(hold,2,2.6),('breath',-2,2))
 F.move(sleeve*X(695,817),(answer,-1,-1.2),('puff',1.9,-2))
 F.move(O(992,516,151,82,35)*sleeve,('cuff',-8,-5),('puff',-2,4.5))
 F.move(O(80,279,104,208,20)*sleeve,('dress',-4,7),('cuff',4,3))
 F.move(O(81,89,113,72,25)*sleeve,('puff',-2,5))
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 # The hand in front covers the inside of the supporting thumb. Its visible
 # edge is extracted once and laid over the repaired palm.
 v=np.interp(x,[391,445,467,482,497,509,517,526,534,542,550,554,558,562],[437,436,432,426.5,414.6,406,400.1,394.7,389.8,384.5,379.3,376.5,373.4,369.6])
 u=np.interp(x,[392,414,437,443,450,459,473,485,493,503,514,525,538,546,554,559,562],[381,382,382,382,377.7,374,367.1,363.3,361.2,359.2,357.7,357,357.6,359,360.9,363.3,366.1])
 block=sm(421,447,x)*sm(-.67,.33,np.minimum(y-u,v-y))*sm(562.4,561,x)
 fg=src.copy()
 fg[:,:,3]=np.rint(block*src[:,:,3])
 # Recover the warm shadow that follows the supporting hand over the wrist.
 fold=np.interp(x,[454,474,489,505,520,532,562,584],[422,411,404,397,398,404,416,426])
 palm=src.copy()
 distance=fold-y
 depth=sm(5.,27.,distance)
 tone=np.array([157,122,108])+depth[:,:,None]*[98,127,138]
 palm[:,:,:3]=np.rint(tone)
 missing=sm(473,520,x)*sm(582,562,x)*sm(u-7,u-2.1,y)*sm(-.45,1.1,distance)
 mixer(S.base,palm,missing)
 heal(S.base,(x>457)&(x<526)&(y>v-3.3)&(y<v+2.4)&(y<fold-1.3),4)
 shadow=src.copy()
 shadow[:,:,:3]=[87,34,29]
 shadow[:,:,3]=np.rint(122*sm(515,541,x)*sm(568,552,x)*sm(v-5,v+2,y)*sm(v+15,v+6,y)*sm(fold,fold-3,y))
 def thumb(F):
  X,Y,O=F.X,F.Y,F.oval
  F.turn(X(448,508),(449,412),(hold,-3.4),(answer,.65),(release,1.5))
  F.move(X(461,553),(hold,-2.8,-1.4),(answer,-2.1,.6),('partner',-2,1.3))
 S.parts.append(('thumb contact shadow',shadow,pixels(thumb),edge))
 S.parts.append(('thumb',fg,pixels(thumb),edge))
