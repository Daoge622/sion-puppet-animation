# Sideways embrace. The horizontal streamers are free, the hand is weight bearing.
from native import *
edge=edge(97,40,0,112)
step=2
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 together=Y(565,260)*(1-X(279,159)*Y(350,505))
 F.move(together,('partner',-2.3,-3.7),('lean',4.2,1))
 F.turn(together,(403,503),('partner',.49))
 F.move(O(517,268,165,131,14,.61),('breath',-1.5,3.6),('blink',-.4,.1))
 F.turn(O(539,276,134,112,19,.45),(565,327),('head',1.25),('smile',-.84))
 F.turn(Y(251,154)*X(614,679),(719,181),('turn',1.18),('blink2',-.37),('smile',-.87))
 F.move(Y(213,119)*X(609,664),('partner',-1,2),('blink2',0,.46))
 # Bow and roots move with the held head.
 F.move(O(388,235,128,48,-11),('wind',-6,-7),('bow',-1,3))
@pixels
def main(F):
 O,X,Y=F.oval,F.X,F.Y
 F.move(O(696,58,67,51,-18),('back',-5,2),('tip',-2,-3))
 F.move(O(768,45,93,37),('late',-3,1),('trail',-1,-4))
 F.move(O(812,140,69,74,-32),('tip',-2,5))
 F.move(O(612,305,44,67,35),('back',-2,4))
 F.move(O(444,224,30,31,31),('silk',4,-7))
 F.move(O(473,344,30,44,37),('wind',-5,-1))

 # Her legs and his coat underneath bear weight. Leave both shins
 # entirely at rest; only the exposed edge above them takes air.
 upper=X(286,145)*Y(489,359)
 F.turn(upper,(288,389),('dress',4.8),('hem',2.05))
 F.move(upper*Y(405,278),('puff',-5.6,-3.7),('silk',-3.8,-7.5))
 F.move(O(185,371,73,94),('silk',-1.25,.87))
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 # Tall flyaway. Its crossing with the lower fan occurs at x=390.
 def high(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(X(395,341),(418,219),(210,161),('back',19.5,1.11),('tip',15,2.75),rot=.83)
  F.move(X(355,198),('trail',-7,-10),('bow',9,-5))
 cut(S,'single upper hair',[(106,99),(398,112),(407,225),(379,231),(338,226),(297,217),(228,196),(199,188),(114,159)],high,pad=5,edge=free)
 top=S.parts[-1][1]
 top[:,:,3]=np.rint(top[:,:,3]*sm(407,403,x))
 # Lift the main sweep over the pale skirt. Keep the exact antialiased tips.
 skirt=part(S,5)
 rear=part(S,3)
 gate=sm(404,360,x)*sm(356,307,y)
 src2=S.base.copy()
 air=(cv.dilate(skirt[:,:,3],np.ones((5,5),'uint8'))<3)&(x<385)&(y<313)
 rear[air]=src2[air]
 rear[:,:,3]=np.rint(rear[:,:,3]*gate*sm(244,290,x+sm(270,247,y)*220+sm(304,268,y)*208))
 # The upper brush ends in open space. The thinner low hairs end behind the skirt.
 hand_limit=np.interp(x,[245,278,295,312,344,375,412],[322,323,317,308,294,288,262])
 upper=sm(hand_limit+9,hand_limit-4,y)
 exposed=(y<np.interp(x,[0,107,124,135,150,192,221,229,235,255,272,283,291,301,315,340,387,418],[260,260,265,274,279,302,309,315,317,321,325,326,325,320,310,293,287,266]))
 rear[exposed]=src2[exposed]
 # Keep a short overlap with the original at the root for attachment.
 rear[:,:,3]=np.rint(rear[:,:,3]*sm(384,379,x)*upper)
 S.base[:,:,3]=np.rint(S.base[:,:,3]*np.where(exposed,sm(373,377,x),1))
 # Preserve rear hair in the two small gaps by the knuckles.
 finger=(x>283)&(x<389)&(y>277)
 wrist=part(S,16)
 infront=finger&(cv.dilate(wrist[:,:,3],np.ones((3,3),'uint8'))>55)
 S.base[infront]=src2[infront]
 overlap=(((x>123)&(x<156)&(y>267)&(y<293))|((x>224)&(x<258)&(y>312)&(y<323)))&((skirt[:,:,3]>0)|(~exposed))&(src2[:,:,3]>0)
 S.base[overlap]=skirt[overlap]
 rear[overlap&(skirt[:,:,3]>60)]=0
 def flow(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(X(375,296),(378,252),(44,213),('wind',22,1.04),('late',-10,2.52),rot=.74)
  F.move(X(359,159),('bow',-8,-23),('trail',8,-10))
  F.move(O(135,182,113,45,13),('tip',7,-8))
  F.turn(X(299,139)*Y(235,300),(207,271),('tip',9),('late',-6))
 S.rear.append(('hair above hem',rear,pixels(flow),free))
 # Attentive gaze, with local down on screen-left.
 lip(S,524,302,4.1,1.35)
 eye(S,[(534,261),(545,251),(560,251),(566,261),(564,282),(553,288),(540,283)],
   [(553,252),(562,269),(561,285)],24,['877d91','807688'],'142038',width=.86,rim=1.1,span=.80,pupil=(548,269,12,13),hair=[15])
 eye(S,[(540,306),(556,306),(566,307),(568,319),(561,321),(542,319),(538,314)],
   [(562,306),(563,314),(562,320)],23,['7b677d','62556b'],'182137',width=.72,rim=.9,span=.79,outer=1,pupil=(551,314,10,6),hair=[15])
 eye(S,[(675,106),(682,98),(706,94),(700,106),(687,116),(681,118)],
   [(677,106),(688,99),(703,97)],11,['a2a2b9','8189a2'],'264459',width=.69,outer=1,rim=1.,pupil=(689,105,8.5,7),channel='blink2')
