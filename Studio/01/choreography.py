# Over the shoulder, pale ribbon against the separated front locks.
from native import *
edge=edge(0,0,0,54)
step=2
@pixels
def common(F):
 h=F.Y(333,240)
 F.move(1,('breath',.25,1.94),('lean',1.13,0))
 F.turn(h,(333,290),('turn',.84),('head',-.25))
 # Forward continuation is continuous through the split at x=510.
 F.bend(F.X(423,551),(402,225),(710,555),('wind',-13,1.22),('trail',7,2.4),rot=.54)
@pixels
def main(F):
 O,X,Y=F.oval,F.X,F.Y
 F.move(O(305,189,77,53),('tip',2,2))
 F.turn(O(210,550,138,78,-33,.68),(284,457),('lean',.84),('breath',-.55))
 F.move(Y(589,651)*X(234,112),('silk',-10,-6),('hem',5,-2))
 F.move(Y(504,660)*X(273,429)*X(563,451),('dress',17,4),('hem',13,-6))
 # Lower fan descends behind the waist, independent of the long sunlit hook.
 F.bend(Y(401,503)*X(431,553),(415,356),(626,615),('back',-13,1.12),('late',-13.4,2.38),rot=.58)
 F.move(X(444,615)*Y(403,577),('bow',26,-19),('tip',-17,12))
 F.move(O(480,571,49,144,-20),('trail',6,2))
def prepare(S):
 def glint(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(X(508,581),(506,375),(797,491),('back',-21,1.03),('late',-15,2.72),rot=.86)
  F.move(X(537,747),('bow',8,-26),('tip',-18,7))
  F.turn(X(623,777),(727,439),('tip',-24),('late',17))
  F.move(O(685,375,143,69,-4),('trail',6,14),('wind',-15,-5))
 def near(F):
  Y,X=F.Y,F.X
  F.bend(Y(287,340),(266,240),(153,488),('wind',24,1.18),('trail',-13,2.64),rot=.75)
  F.move(Y(280,445)*X(255,151),('tip',-26,-8),('bow',-10,5))
  F.turn(Y(354,475),(185,402),('late',15))
 def tie(F):
  F.bend(F.X(248,218),(248,433),(181,503),('silk',23,1.11),('late',10,2.56),rot=.68)
  F.move(F.X(244,178),('cuff',-10,-3),('bow',-6,-1))
 cut(S,'long upper hook',[(479,264),(885,294),(894,631),(744,622),(692,541),(627,483),(579,446),(536,422),(477,390)],glint,pad=3,edge=free)
 cut(S,'warm satin',[(242,414),(249,431),(240,457),(229,490),(204,518),(151,518),(171,484),(191,469),(202,463),(205,455)],tie,pad=2,edge=free)
 cut(S,'loose left locks',[(95,231),(281,242),(285,311),(284,329),(278,349),(264,366),(254,384),(246,399),(231,420),(213,442),(205,456),(202,463),(183,466),(163,482),(154,511),(116,516)],near,pad=1,edge=free)
 lip(S,325,268,5.4,-.23)
 eye(S,[(293,226),(301,219),(306,230),(309,245),(301,250),(296,240)],[(294,227),(299,223),(305,229)],17,
  ['d1c0d0','fff7f7'],'805c73',width=.70,rim=.85,pupil=(301,233,5,10),span=.81,
  fringe=[([(291,217),(297,218),(297,236)],'b49aaeae94a9')])
 eye(S,[(326,222),(333,202),(345,195),(365,192),(386,197),(385,210),(366,235),(341,236),(337,221)],
  [(333,215),(351,201),(369,203)],24,['f8eeed','ceb6b2'],'704655',
  outer=1,rim=1.7,span=.74,offset=.07,pupil=(354,216,19,16),fringe=[
   ([(326,192),(337,193),(322,231)],'ceb7bcc1a0ac'),
   ([(334,191),(338,190),(335,221)],'bb9ea8ac8495'),
   ([(342,194),(344,192),(344,212)],'ab8c9a937689'),
   ([(365,187),(366,187),(363,212)],'aa8793826379'),
   ([(353,180),(355,183),(359,204)],'906d7b936e7e')])
 # Restore the narrow translucent fringe across the outer canthus.
 a=S.eyes[1]
 l,t,w,h=a.box
 yy,xx=np.mgrid[t:t+h,l:l+w]+.5
 rim=np.interp(yy,[192,202,213,221,237],[360,362.5,365.2,365,361.5])
 outline=sm(-.47,.75,xx-rim)
 hair=np.zeros_like(a.hair)+[145,122,120]
 hair-=(np.exp(-((xx-rim)/.81)**2)*sm(201,218,yy))[:,:,None]*[41,41,40]
 hair+=(sm(201,186,yy)+sm(224,238,yy))[:,:,None]*[15,10,13]
 # Blend into existing side hair over a few pixels.
 handoff=sm(13,25,xx-rim)
 hair=hair*(1-handoff[:,:,None])+a.orig[:,:,:3]*handoff[:,:,None]
 a.hair=a.hair*(1-outline[:,:,None])+hair*outline[:,:,None]
 a.cover=np.maximum(a.cover,outline)
 bright=sm(202,220,yy)
 a.skin=a.skin*(1.-.72*bright[:,:,None])+np.array([255,248,242])*.72*bright[:,:,None]
 a.mask*=sm(324,334,xx)*sm(237,232,yy)
 a.mask=np.maximum(a.mask,sm(191,201,yy)*sm(237,229,yy)*sm(386,371,xx)*sm(328,343,xx))
 a=S.eyes[0]
 a.skin[:]=[249,238,242]
 a.stroke=.43
 a.span=.66
 l,t,w,h=a.box
 yy,xx=np.mgrid[t:t+h,l:l+w]+.5
 edge0=np.interp(yy,[216,227,239,252],[296,294,297,302])
 aa=sm(-.6,1.2,xx-edge0)*sm(1.,-1.,xx-(304+(yy-219)*.23))*sm(215,223,yy)*sm(252,247,yy)
 a.mask=np.maximum(a.mask,aa)
 a.skin-=sm(6,0,xx-edge0)[:,:,None]*[47,46,31]
 a.ink[:]=[124,95,123]
