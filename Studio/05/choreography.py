# Diagonal composition. Rear pony passes behind the cuff. The front hook turns back.
edge=(72,86,80,73)
step=3
def common(F):
 # The coat buttons, blouse, sternum and sleeve heads share one driver.
 spine=F.X(608,260)
 tilt=F.X(369,215)*F.Y(359,195)
 F.move(spine,('breath',-.93,1.72),('lean',1.37,.8))
 F.turn(tilt,(302,232),('head',.54),('turn',.68))
 F.move(tilt,('blink',0,.25),('head',.42,.73))
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 F.turn(O(378,81,151,137),(319,57),('back',-4.6),('silk',2.5))
 F.move(O(388,113,88,79),('bow',-7,10))
 F.move(O(208,305,48,48,-30),('tip',-3.2,1))
 # The outstretched arm rotates around the shoulder; wrist and fist follow.
 limb=F.zone([(517,225),(576,190),(928,389),(921,500),(754,451),(625,397),(545,329)],42)*X(495,578)
 F.turn(limb,(527,269),('lean',.72),('breath',.27))
 # Free hem only, well below the waist and the wrist.
 skirt=F.matte(3,21)*Y(467,578)*X(476,621)
 F.move(skirt,('dress',-8.2,-8.8),('hem',5.7,8.1))
 F.move(skirt*O(694,586,174,102,17),('silk',-6.4,2.3))
 F.move(O(169,105,93,75,40),('back',-2,-1))
def prepare(S):
 from plates import attach,sm
 def rear(F):
  F.bend(F.Y(4,136),(575,0),(681,271),('wind',-21,1.02),('trail',12.4,2.45),rot=.83)
  F.bend(F.X(667,786),(665,235),(863,363),('tip',-34,1.1),('late',-12,2.4),rot=.94)
  F.move(F.Y(155,365)*F.X(704,650),('bow',27,-4),('tip',12,2))
  F.move(F.Y(222,339)*F.X(729,871),('bow',18,-29))
 def tail(F):
  F.bend(F.Y(303,385),(82,243),(246,604),('back',21,1.24),('late',-14.5,2.62),rot=.31)
  F.move(F.Y(319,594)*F.X(140,313),('trail',-9,-16),('bow',-17,12))
  F.move(F.Y(301,483)*F.X(171,328)*F.Y(617,462),('tip',-12,21))
  F.move(F.Y(321,534)*F.X(173,70),('wind',-23,-6))
 def hook(F):
  F.bend(F.Y(206,287),(328,201),(403,367),('wind',22,1.04),('bow',8,2),rot=.66)
  F.bend(F.Y(257,343)*F.X(375,455),(384,350),(511,386),('trail',-27,1.5),(('tip',-7),-19,1.05),rot=.63)
  F.move(F.Y(276,407),('late',-8,7))
 attach(S,'high pony',[0],[2,3,4,5],[(475,0),(952,0),(952,471),(492,456)],rear,rear=True,edge=(0,72,0,0))
 attach(S,'long left',[0],[2,3,4,5],[(0,239),(147,245),(210,340),(393,506),(410,640),(0,640)],tail,rear=True,edge=(125,0,0,170),fade=lambda x,y:sm(249,278,y))
 attach(S,'front curl',[15],[2,4,5],[(250,146),(522,146),(529,427),(272,430)],hook,fade=lambda x,y:sm(190,216,y),clean=3,opaque=True)
 S.eye([(129,237),(144,224),(155,222),(168,225),(190,239),(191,250),(183,263),(174,262),(143,250)],
  [(130,238),(154,226),(188,241)],19,['83492d','e2a083'],'451907',width=.89,
  span=.79,pupil=(165,243,19,15),rim=1.5,fringe=[
   ([(126,224),(139,222),(173,241),(145,237)],'aa643bb37250'),
   ([(134,220),(145,217),(167,234)],'ae603aaf6c41')])
 S.eye([(197,173),(210,151),(235,124),(253,124),(267,133),(274,163),(268,176),(239,201),(222,190),(204,185)],
  [(199,179),(227,143),(264,131)],48,['995b3c','d08e72'],'421905',width=.82,outer=1,
  span=.76,offset=.00,pupil=(239,161,29,27),rim=2.3,fringe=[
    ([(187,156),(200,144),(212,191)],'9d58388e4e34'),
    ([(207,142),(213,141),(226,170)],'ab6242a25836'),
    ([(215,138),(222,132),(235,168)],'925032b26a43'),
    ([(221,131),(226,127),(243,165)],'995330bb7750'),
    ([(238,115),(253,114),(282,164),(272,176)],'733e2aab7657')])

 from puppet import read,poly
 import numpy as np,cv2 as cv
 orig=read(S.path/'original.png')
 y,x=(np.mgrid[:1280,:2048].astype('f4')+.5)/2
 # Preserve the painted outer pixels of the left tail, including its hairlines.
 left=S.rear[1][1]
 free=poly(orig,[(0,264),(105,264),(113,282),(124,299),(167,336),(225,418),(251,450),(338,496),(340,519),(305,556),(296,640),(0,640)])>0
 left[free]=orig[free]
 S.base[free&(y>=278)]=0
 S.base[free&(y<278)]=orig[free&(y<278)]
 # Taper the obscured end into a point so it can travel either side of the wrist.
 zone=(x>284)&(x<410)&(y>554)&(y<621)
 X=x[zone];Y=y[zone]
 k=sm(284,307,X)
 top=np.interp(X,[284,298,309,324,338,351,358,366],[590,592,591,589,585,582,582,584])
 bottom=np.interp(X,[284,298,309,324,338,351,358,366],[615,615,613,608,600,591,587,584])
 z=np.clip((Y-top)/np.maximum(.01,bottom-top),0,1)
 tone=np.array([198,143,115])-np.stack([21*z,23*z,23*z],1)
 tone-=np.exp(-((z-.94)/.041)**2)[:,None]*[62,53,49]
 alpha=sm(-.43,.43,np.minimum(Y-top,bottom-Y))*sm(366,364,X)*255
 cut=np.c_[tone,alpha]
 left[zone]=np.rint(left[zone]*(1.-k[:,None])+cut*k[:,None])
 S.base[(x>282)&(x<np.interp(y,[554,569,585,596,609,621],[325,332,336,333,330,325]))&(y>553)&(y<618)]=0
 # Old glints on the trailing side of the wrist belong to the moving hair.
 crossing=poly(orig,[(318,495),(343,501),(345,510),(342,519),(319,520)])>0
 S.base[crossing]=0
 right=S.rear[0][1]
 sky=poly(orig,[(471,0),(935,0),(928,396),(873,391),(825,393),(789,391),(734,350),(734,322),(676,294),(659,282),(605,254),(626,177),(482,106)])>0
 # Retain the inner curl which extends behind the arm on the supplied plate.
 sky&=((x>705)|(y<249)|(x<619))
 right[sky]=orig[sky];S.base[sky]=0
 m=poly(orig,[(622,120),(644,113),(684,129),(685,257),(669,294),(636,276),(610,209)])>0
 S.base[m]=0
 S.base[(x>808)&(x<859)&(y<np.interp(x,[808,830,859],[396,395,412]))&(y>345)]=0
 # Preserve the clean sleeve silhouette instead of the old hairline baked across it.
 import cv2 as cv
 under=read(S.path/'part_002.png')
 arm=(y>487)&(y<622)&(x>307)&(x<375)
 k=sm(487,497,y)*sm(622,613,y)*sm(372,342,x)*arm
 S.base[arm]=np.rint(S.base[arm]*(1-k[arm,None])+under[arm]*k[arm,None])
 # Draw the occluded continuation of the fine tip to a tangent.
 m=(x>301)&(x<393)&(y>495)&(y<532)
 xx=x[m];yy=y[m]
 curve=514.7-.0037*(xx-358)**2
 h=sm(368,310,xx)*2.1+.36
 ratio=sm(368,356,xx)*sm(h+.60,h-.28,np.abs(yy-curve))
 mix=sm(303,324,xx)
 left[m]=np.rint(left[m]*(1.-mix[:,None])+np.c_[np.tile([190,129,92],(len(xx),1)),ratio*255]*mix[:,None])
 # Remove remnants of the thin strand at the ribbon edge.
 matte=S.parts[0][1][:,:,3]
 thin=cv.subtract(matte,cv.morphologyEx(matte,cv.MORPH_OPEN,np.ones((9,9),'uint8')))
 M=(x>346)&(x<530)&(y>335)&(y<430)
 hole=cv.dilate(np.uint8((thin>12)&M)*255,np.ones((5,5),'uint8'))
 S.base[:,:,:3]=cv.inpaint(S.base[:,:,:3],hole,4,cv.INPAINT_NS)
 from eyelight import silk
 for a in S.eyes:silk(a,1.35,1.03,1.38)
 a=S.eyes[1]
 l,t,w,h=a.box
 yy,xx=(np.mgrid[t:t+h,l:l+w]+.5)*.5
 x0=np.interp(yy,[110,124,135,149,164,180,200],[199,214,227,243,258,273,291])
 x1=np.interp(yy,[110,124,135,149,164,180,200],[224,237,247,259,273,286,303])
 x2=np.interp(yy,[110,124,135,149,164,180,200],[238,249,259,271,283,296,311])
 edge0=sm(-.38,.42,xx-x0)
 edge1=sm(-.62,.56,xx-x1)
 edge2=sm(-.64,.57,xx-x2)
 rose=sm(133,179,yy)
 p=np.array([231,194,166])+(np.array([253,238,221])-np.array([231,194,166]))*rose[:,:,None]
 p=p*(1-edge1[:,:,None])+edge1[:,:,None]*np.array([151,91,60])
 p=p*(1-edge2[:,:,None])+edge2[:,:,None]*np.array([250,239,215])
 p-=np.exp(-((xx-x0)/.84)**2)[:,:,None]*[39,36,29]
 p-=np.exp(-((xx-x2)/.82)**2)[:,:,None]*[33,35,28]
 # Match the hair highlight across the open eye to the original at both ends.
 u=sm(119,136,yy)*sm(183,164,yy)
 fade=sm(12,4,xx-x2)*u
 p=a.orig[:,:,:3]*(1-fade[:,:,None])+p*fade[:,:,None]
 m=sm(-3,0,xx-x0)
 a.hair=a.hair*(1-m[:,:,None])+p*m[:,:,None]
 a.cover=a.cover*(1-m)+edge0*m
