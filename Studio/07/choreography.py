# Daylight streaks are part of the supplied illustration. Keep its soft focus.
from native import *
edge=edge(120,117,90,122)
step=2
@pixels
def common(F):
 from support import torso
 torso(F,(562,441),318,488,2.2,1.24,1.01)
 # Same gentle root for both loose locks at the temple.
 F.move(F.oval(707,213,84,123,-10),('wind',3,-2))
@pixels
def main(F):
 O,X,Y=F.oval,F.X,F.Y
 # Separate movement for the tie, two loops and the tail behind it.
 F.turn(X(352,216)*Y(430,312),(301,161),('wind',-4.1),('silk',-2.6))
 F.move(O(221,69,108,57,-8),('puff',-11,3),('late',5,1))
 F.move(O(129,240,163,102,-12),('tip',18,-11),('silk',-7,-8))
 F.bend(X(237,122)*Y(253,382),(282,192),(11,480),('back',11,1.12),('trail',-9,2.48),rot=.48)
 F.move(X(285,107)*Y(281,431),('bow',13,-14),('wind',-9,3))
 F.move(O(436,137,85,152,-7),('bow',7,2),('wind',-6,1))
 F.move(O(584,157,104,126,-16),('wind',-6,-2),('late',4,3))
 # Follow-through of the curved lock turns across the lower edge.
 F.bend(X(672,822)*Y(193,394),(722,200),(864,495),('wind',-19,1.11),('late',11,2.5),rot=.65)
 F.move(X(680,863)*Y(249,426),('trail',21,-16),('tip',15,12))
 F.move(Y(421,615)*X(679,812),('bow',-21,8),('tip',24,-9))
 # No separate wind on the shirt, shoulder or knot.
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 # Against open air the precise outer line can move independently.
 def trace(F):
  F.bend(F.Y(208,294),(785,168),(988,532),('back',-13,1.15),('tip',-12,2.21),rot=.78)
  F.move(F.Y(246,520),('bow',21,-5),('late',-16,11))
 cut(S,'high filament',[(772,135),(1024,129),(1024,640),(931,640),(910,491),(875,379),(843,302),(817,262),(787,216)],trace,pad=2,edge=(0,0,96,0))
 # Two hairlines between the bow and shoulder.
 def wisps(F):
  F.bend(F.Y(383,451),(325,345),(74,619),('trail',13.5,1.13),('late',-8,1.98),rot=.65)
  F.move(F.Y(409,580),('tip',-21,11),('wind',-12,-7))
 cut(S,'nape wisps',[(0,535),(198,394),(305,354),(349,337),(363,364),(347,433),(311,472),(278,500),(203,544),(128,640),(0,640)],wisps,pad=3,edge=edge)
 top=(y<375)&(x<368)
 S.base[top]=src[top]
 # The inner arc appears over the jacket. Restore the exact sleeve silhouette,
 # matching the original shallow focus under the hair.
 fore=part(S,16);blouse=part(S,3)
 # Only use the thin strand, not every pixel in the adjacent negative space.
 yy=np.arange(340,631,10)
 lo=np.interp(y,yy,[699,701,703,704,704,705,705,704,703,702,700,698,696,693,690,686,682,678,673,668,662,656,651,644,637,629,620,611,601,590])
 hi=np.interp(y,yy,[711,712,712,713,713,714,714,714,713,712,711,709,707,705,702,699,695,691,687,682,676,669,662,655,647,638,629,618,607,596])
 d=np.minimum(x-lo,hi-x)
 track=sm(330,357,y)*sm(625,595,y)
 fore[:,:,3]=np.rint(fore[:,:,3]*sm(-1.,.2,d)*track)
 clear=(d>-3)&(y>345)&(y<546)
 fore[clear]=src[clear]
 # Original alpha on the air side. Softly transition into the same
 # bluish translucent paint at the sleeve, where the original motion blur is baked in.
 rgba=fore[:,:,3].astype('f4')
 f=sm(536,555,y)*sm(-4,0,d)*track
 fade=sm(616,543,y)
 hue=np.zeros_like(src[:,:,:3],dtype='f4')+[141,151,170]
 hue+=sm(2.,9.,x-lo)[:,:,None]*[11,13,13]
 fore[:,:,:3]=np.rint(fore[:,:,:3]*(1-f[:,:,None])+hue*f[:,:,None])
 fore[:,:,3]=np.rint(rgba*(1-f)+f*sm(-1.1,2.,d)*255*(.61+.39*fade))
 S.base[clear&(y>=347)]=0
 lens=blouse.copy()
 col=cv.GaussianBlur(blouse[:,:,:3].astype('f4'),(0,0),3.6)
 dz=np.interp(y,[515,538,547,558,570,580,594,611],[628,648,654,659,664,668,672,675])-x
 edge0=sm(-1.5,1.2,dz)
 # The donor contains a cleaner fabric. Continue the colors of the softer original.
 hole=(d>-6)&(y>527)&(y<620)
 known=~hole
 known&=(blouse[:,:,3]>247)
 weights=cv.GaussianBlur(known.astype('f4'),(0,0),9)
 patch=cv.GaussianBlur(src[:,:,:3]*known[:,:,None].astype('f4'),(0,0),9)
 c=patch/np.maximum(.00001,weights[:,:,None])
 u=sm(.012,.135,weights)
 lens[:,:,:3]=np.clip(np.rint(col*(1-u[:,:,None])+c*u[:,:,None]),0,255)
 lens[:,:,3]=np.rint(edge0*255)
 mixer(S.base,lens,sm(545,546,y)*sm(621,588,y)*sm(-6,-1,d))
 def loop(F):
  F.move(F.Y(382,510)*F.Y(614,507),('wind',-23,4),('trail',-20,9))
  F.move(F.Y(415,569)*F.Y(615,532),('tip',-13,4),('late',7,-4))
 S.parts.append(('loop across collar',fore,pixels(loop),edge))
 lip(S,650,403,13,-.22)
 eye(S,[(482,305),(489,286),(512,278),(570,277),(592,292),(595,316),(583,350),(572,359),(525,368),(505,357)],
  [(486,308),(534,281),(591,300)],61,['9b7a89','fff3f0'],'302435',
  pupil=(541,322,37,36),shade=(505,269,520,360,6),rim=3.2,span=.74,offset=.03,
  fringe=[
   ([(473,276),(490,272),(490,323),(497,380),(482,353)],'464f60465164'),
   ([(492,270),(503,262),(502,339)],'4b51664d5666'),
   ([(508,264),(515,261),(502,308)],'555569576175'),
   ([(560,253),(557,266),(568,328)],'4e5e71535d72'),
   ([(564,248),(566,248),(575,346)],'556074495b71'),
   ([(573,243),(584,251),(573,343)],'627083545c70'),
   ([(615,255),(625,260),(569,346)],'6e7e95556278'),
   ([(573,266),(578,259),(594,337)],'687489556679')])
 eye(S,[(655,296),(664,280),(677,273),(695,274),(699,296),(689,342),(676,347),(662,344)],
  [(658,300),(675,280),(695,279)],51,['fff8f3','ebe7ea'],'434050',
  outer=1,rim=2.5,pupil=(674,311,14,28),span=.67,offset=-.08,fringe=[
   ([(698,258),(717,262),(702,336),(687,352)],'8794a9677892'),
   ([(660,257),(663,262),(654,300)],'8792a6919cb2'),
   ([(680,266),(685,264),(682,313)],'a0a7b78695ae')])
 for a in S.eyes:
  a.hair=cv.GaussianBlur(a.hair,(0,0),.7)
  a.cover=cv.GaussianBlur(a.cover,(0,0),.67)
 S.eyes[-1].ink[:]=[101,99,116]
 S.eyes[0].skin[:]+=np.array([-2,-3,-4])
 # Retain the painted slivers above the eyes, even in the fully shut pose.
 art=part(S,17)
 for i,a in enumerate(S.eyes):
  l,t,w,h=a.box
  orig=art[t:t+h,l:l+w]
  weight=cv.GaussianBlur(orig[:,:,3].astype('f4')/255.,(0,0),.7)
  a.hair=a.hair*(1-weight[:,:,None])+orig[:,:,:3]*weight[:,:,None]
  a.cover=np.maximum(a.cover,weight)
  k=sm(6,-2,a.v-a.top)
  a.skin=a.skin*(1-k[:,:,None]*.26)+np.array(([93,82,103] if not i else [139,152,178]))*k[:,:,None]*.26
  a.mask*=sm(-6,1.7,a.v-a.top)*.27+.73
