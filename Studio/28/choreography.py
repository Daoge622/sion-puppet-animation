from native import *
edge=edge(0,18,0,182)
step=2
nod=pulse(1.07,1.63,1.47,2.1)+.54*pulse(6.14,1.38,.37,1.74)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 from support import torso
 torso(F,(580,351),267,399,2.25,1.01,.85)
 F.turn(Y(397,290),(579,348),(nod,1.08),('head',.57))
 F.move(Y(393,244),(nod,-1.4,2.25),('lean',-.67,.32))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 hair=F.matte(3,8)
 F.move(O(501,158,41,73,6)*hair,('back',-4,1),('tip',-1,-1.4))
 F.move(O(547,167,44,72,-6)*hair,('wind',-5,1.6),('bow',-2.1,1.5))
 F.move(O(585,157,64,42,14)*hair,('trail',-3,1.1))
 F.move(O(636,235,27,61,15)*hair,('tip',-4.4,1),('bow',-2.4,.5))
 F.move(O(698,216,25,62,7)*hair,('wind',-4,4))
 F.move(O(586,191,51,17,-25),('blink',0,1.5),(nod,1,-1.3),('smile',-.7,.2))
 F.move(O(495,219,31,11,11),('blink',0,1.1),(nod,.2,-1.3))
 F.move(O(596,308,26,15,-25),('smile',1.4,-1))
 # Fixed shoulder girdle. No wind in the fitted shirt or collar.
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 # The single rising lock touches the silhouette only at its hinge.
 def tuft(F):
  F.bend(F.Y(39,22),(623,40),(591,8),('wind',22,1.08),('tip',11.2,2.1))
  F.move(F.Y(26,8),('bow',-4,1.2))
 cut(S,'crown curl',[(568,0),(653,0),(627,41),(614,36),(608,34),(602,24),(570,21)],tuft,pad=1)
 # Individual tips on the left form a cluster above an open margin.
 # Keep the original antialiasing of the perimeter, including subpixel flyaways.
 edgeX=np.interp(y,[116,199,233,252,269,285,306],[453,455,462,468,477,479,484])
 m=(x<edgeX)&(y>108)&(y<322)
 outer=src.copy();outer[~m]=0
 outer[:,:,3]=np.rint(outer[:,:,3]*sm(108,137,y)*sm(edgeX+1,edgeX-3,x))
 S.base[:,:,3]=np.rint(S.base[:,:,3]*(1.-sm(139,147,y)*sm(edgeX-4,edgeX-7,x)*(y<323)))
 clear=m&(y>271)&(x<np.interp(y,[271,280,300],[477,479,482]))
 outer[clear]=src[clear];S.base[clear]=0
 def arc(F):
  X,Y,O=F.X,F.Y,F.oval
  weight=np.maximum(X(449,408),Y(224,306))*X(478,447)
  F.bend(Y(148,212)*weight,(423,157),(446,294),('wind',17,1.06),('late',10,2.51),rot=.78)
  F.move(O(416,213,44,69,-26),('bow',-9,-5),('tip',-2,-3))
  F.move(O(451,293,28,33),('trail',-3,1))
 S.parts.append(('side spikes',outer,pixels(arc),free))
 lip(S,567,314,23,-.18)
 eye(S,[(465,242),(470,236),(486,234),(505,237),(516,247),(514,261),(493,269),(478,265)],
   [(467,241),(490,237),(514,249)],25,['fff1de','fffffa'],'755036',width=.91,rim=2.25,span=.81,bow=.064,pupil=(495,251,15,13))
 eye(S,[(563,240),(566,214),(578,204),(607,194),(626,193),(627,201),(619,220),(606,230),(578,241)],
   [(567,222),(594,202),(625,197)],28,['f5e5db','986e50'],'452816',width=1.,outer=1,rim=2.5,span=.89,pupil=(590,219,20,14),bow=.085,hair=[3],shade=(594,200,615,224,23))
