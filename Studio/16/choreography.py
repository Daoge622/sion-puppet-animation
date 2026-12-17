from occlusion import *
step=2
edge=edge(0,30,45,115)
reach=pulse(.48,1.38,1.75,2.16)+.62*pulse(6.23,1.08,.44,1.65)
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(F.Y(604,442),('breath',.18,1.95),('lean',1.06,-.31))
 F.turn(X(401,485)*Y(397,275),(484,328),(reach,.92),('head',-.65),('turn',.63))
@pixels
def main(F):
 O,X,Y=F.oval,F.X,F.Y
 wrist=Y(299,200)*X(500,420)*X(175,245)
 F.turn(wrist,(356,280),(reach,2.76),('partner',1.42))
 F.move(wrist,(reach,3.7,1.5),('partner',-2,1.7))
 # Palm and spread fingers travel with one rigid wrist rotation.
 # The outer cloth lifts in a slower arc than the curve above it.
 F.turn(X(313,178)*Y(238,418),(411,377),('dress',6),('hem',3.4))
 F.move(O(201,459,94,119,21),('puff',-14,-10),('cuff',4,-9))
 F.move(O(295,592,138,76,22),('silk',15,-17))
 F.move(Y(485,539)*O(472,576,59,132,-4),('hem',14,2),('silk',8,-3))
 F.turn(X(581,819)*Y(162,316),(547,397),('dress',-7),('puff',4))
 F.move(O(753,525,165,134,-36),('hem',15,-18),('silk',8,-6))
 F.move(O(773,284,133,161,15),('dress',19,7),('cuff',5,9))
 F.move(O(562,199,61,81,40),('tip',-1.7,-2.7),('bow',1,1))
 F.move(O(447,276,20,54,11),('wind',-2.7,1.1))
 F.bend(Y(438,546)*X(504,581)*X(724,626),(564,326),(608,634),('wind',-8.2,1.37),('tip',-6,3.2),rot=.52)
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 body=part(S,2)
 def left(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(X(249,151)*Y(338,229),(314,228),(53,277),('wind',16,1.13),('late',-9,2.35),rot=.81)
  F.move(X(224,72)*Y(362,285),('bow',-6,-18),('back',5,-14))
  F.move(O(114,175,151,42,2),('tip',8,-10))
  F.turn(X(171,62)*Y(209,286),(154,224),('trail',14),('tip',-11))
  F.bend(Y(286,358)*X(324,258),(226,273),(230,527),('back',18,1.23),('tip',13.4,2.8),rot=.8)
  F.move(Y(342,506),('bow',-18,3),('trail',6,-6))
  F.move(O(251,397,29,61,12),('tip',-1.8,1.4))
 leftwin=sm(321,302,x)*sm(248,268,y)+sm(242,201,y)*sm(246,181,x)
 leftwin=np.maximum(np.minimum(1.,leftwin),sm(285,251,x)*sm(358,313,y))*sm(555,531,y)
 # Recover the pointed end of the curled lock from the original ink.
 trace=(cv.absdiff(src[:,:,:3],body[:,:,:3]).max(2)).astype('f4')
 tail=sm(8,66,trace)*sm(477,489,y)*sm(538,527,y)*sm(270,257,x)*sm(213,227,x)
 leftwin*=np.maximum(sm(315,283,y),sm(281,266,x))
 strand=lift(S,'left curl',part(S,1),body,leftwin,left,edge=free,detail=2,extra=tail)
 # Feather the restored fold well past the moving hook, but retain the tiny stray ink line beside it.
 plain=sm(322,373,y)*sm(511,450,y)*sm(246,222,x)*sm(1,12,cv.distanceTransform(np.uint8(body[:,:,3]>248),cv.DIST_L2,5))
 a=part(S,1)[:,:,3].astype('f4')/255.
 true_edge=cv.GaussianBlur(cv.dilate(a,np.ones((3,3),'uint8')),(0,0),.53)
 blend=sm(335,371,y)*sm(457,435,y)*sm(225,207,x)
 strand[:,:,3]=np.rint(strand[:,:,3]*(1.-blend*(1.-true_edge)))
 mixer(S.base,body,plain)
 restore=sm(202,185,x)*sm(357,390,y)*sm(464,429,y)
 mixer(S.base,src,restore)
 def flower(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(388,442),(385,374),(366,550),('silk',17,1.13),('hem',-8,2.75))
  F.move(Y(392,544),('puff',-16,-3),('cuff',-5,-2))
  F.turn(Y(471,552),(350,459),('bow',8))
 m=part(S,5)[:,:,3]
 applique(S,'velvet streamer',m,sm(379,407,y)*sm(432,404,x)*sm(577,564,y),flower,edge=free,rad=6)
 def right(F):
  X,Y,O=F.X,F.Y,F.oval
  # Three height bands radiate from one pin at the temple.
  F.bend(Y(361,253)*np.maximum(X(656,709),Y(187,112)),(680,284),(746,62),('wind',-17,1.04),('tip',-9,2.7),rot=.77)
  F.move(O(801,151,57,154,1),('trail',-12,3),('late',-7,-3))
  F.move(O(692,96,58,84,-6),('back',-7,-9))
  F.bend(X(680,802)*Y(291,387)*Y(507,418),(667,374),(968,384),('back',-17,1.2),('late',9.5,2.02),rot=.72)
  F.move(O(906,388,201,111,0,.4),('trail',-5,-17),('tip',9,-8))
  F.bend(X(658,837)*Y(367,528),(652,397),(937,584),('wind',-12.5,1.25),('tip',-10,2.36),rot=.71)
  F.move(X(711,954)*Y(386,563),('bow',-12,-14),('late',8,9))
  F.turn(X(876,979)*Y(466,625),(920,559),('trail',-11))
 slope=np.interp(x,[616,660,706,755,795,812,830],[415,478,543,573,576,589,649])
 rightwin=np.maximum(sm(669,687,x),sm(194,130,y)*sm(644,653,x))*sm(slope+12,slope-4,y)
 lift(S,'high light and fan',part(S,0),body,rightwin,right,detail=2,edge=(0,0,0,66))
 def wisp(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(127,88),(596,142),(573,8),('back',-7,1.2),('tip',-4,2.5),rot=.25)
  F.move(Y(117,45),('bow',-6,-1))
 cut(S,'top filament',[(488,0),(653,0),(647,129),(625,122),(605,106),(558,96),(490,90)],wisp,pad=1)
 lip(S,492,297,11,.76)
 eye(S,[(469,218),(477,211),(492,215),(507,228),(511,247),(496,263),(472,251),(467,240)],
 [(472,214),(493,218),(511,238)],38,['ffede4','fff5ec'],'24191b',width=1.16,pupil=(489,237,17,17),rim=3.3,span=.83,hair=[15],fringe=[([(474,211),(479,210),(472,228)],'59463a443732'),([(498,216),(496,214),(490,234)],'79615b544848')])
 eye(S,[(525,296),(539,279),(548,273),(561,277),(576,291),(579,307),(572,318),(548,322),(537,312)],
 [(531,284),(557,278),(579,301)],36,['fff6ef','ffe5d6'],'39272a',width=1.14,outer=1,pupil=(551,298,19,17),rim=3.5,span=.88,hair=[15],fringe=[([(546,271),(556,272),(531,284)],'8574654d433f'),([(572,287),(579,295),(550,303)],'88776b555053')])
 from eyelight import silk

 for a in S.eyes:
  silk(a,1.25,1.16,1.12)
  # Widen coverage by one ink pixel at the lower edge.
  k=sm(a.depth*.28,a.depth*.71,a.v)*sm(1.,.77,abs(a.u))
  hi=cv.dilate(a.mask,np.ones((5,5),'uint8'))
  a.mask=np.maximum(a.mask,hi*k)
