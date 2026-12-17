"""A single original painted catchlight moves along the wet line on the
cheek. This shot has no visible opened iris. Preserve the downcast profile."""
from native import *
from motion import tau
edge=edge(0,165,161,141)
step=2
class Droplet:
 # Carry original pigment along the path, taking the local cheek tone into
 # account. The bead vanishes into the side lock and never travels uphill.
 box=(538,286,145,161)
 def __init__(self,S):
  self.amount=S.settings.get('tear',1)
  x,y,w,h=self.box
  self.base=base=S.base[y:y+h,x:x+w].copy()
  u,v=np.mgrid[y:y+h,x:x+w].astype('f4')+.5
  self.y,self.x=u,v
  # Smooth cubic interpolation through the wet trail.
  p=np.array([(563.5,334.8),(569,346),(574,355.1),(583,367.6),(593,379),(605,388),(618,396.9),(630,404.4),(644,415),(656,424),(669,432.6),(682,439)],'f4')
  q=np.concatenate([2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]])
  A,B,C,D=[q[j:j+len(p)-1,None] for j in range(4)]
  k=np.linspace(0.,1.,31,endpoint=False)[None,:,None]
  pos=(B+.5*k*(C-A+k*(2*A-5*B+4*C-D+k*(3*B-3*C+D-A)))).reshape(-1,2)
  d=np.r_[0,np.linalg.norm(np.diff(pos,axis=0),axis=1).cumsum()]
  self.path=pos
  self.a=np.arctan2(*np.gradient(pos,axis=0).T[::-1])
  self.d=d/self.denom(d,pos)
  z=base.copy()
  # Only remove the last isolated drop. Keep the curved hair in front of
  # the eye, the translucent tear reservoir and the original wet line.
  a=(v-656)*.81+(u-424)*.59
  b=(u-424)*.81-(v-656)*.59
  shape=(a>-19)&(a<10.4)&(abs(b+.5)<6.2)&(v<664.8)
  heal(z,shape,4)
  alpha=sm(-20,-13,a)*sm(11,7,a)*sm(6.7,4.9,abs(b+.25))*sm(665,663,v)
  self.details=(base[:,:,:3].astype('f4')-z[:,:,:3])*alpha[:,:,None]
  self.dry=base[:,:,:3]-self.details
  # Retain reflected light at the join with the trailing hair.
  self.flash=np.exp(-((v-558.)/8.)**2-((u-312.)/15.)**2)
  self.trace=sm(5.8,0,abs(u-np.interp(v,pos[:,0],pos[:,1])))*sm(567,584,v)*sm(647,637,v)
  self.plate=base.copy()
 def denom(self,d,pos):return np.interp(656,pos[:,0],d)
 def pixels(self,f):
  if f<0 or not self.amount:return self.base
  t=f/60.
  u=float(sm(.18,2.39,t))
  v=float(sm(3.16,9.84,t))
  if t<2.68:
   r=1.+.154*u
   strength=1.-sm(1.34,2.24,t)
  else:
   r=v
   strength=sm(3.26,4.57,t)
  # Subtle and continuous while the new bead collects.
  size=.57+.43*sm(.0,.78,r)
  x=np.interp(r,self.d,self.path[:,0]);y=np.interp(r,self.d,self.path[:,1])
  angle=np.interp(r,self.d,self.a)-np.interp(1.,self.d,self.a)
  a,b=np.cos(angle)/size,np.sin(angle)/size
  X=self.x-x;Y=self.y-y
  ix=656.-.5-self.box[0]+a*X+b*Y
  iy=424.-.5-self.box[1]-b*X+a*Y
  bead=cv.remap(self.details,ix.astype('f4'),iy.astype('f4'),cv.INTER_CUBIC)
  val=(1.-np.cos(2*tau[f]))*.5
  spec=self.flash*(-19*val+10*np.sin(3*tau[f]))+self.trace*(3.*np.sin(2*tau[f])-2.*val)
  M=sm(0,1,self.amount)
  wet=self.dry+bead*(strength*(1-.1*val))+spec[:,:,None]
  self.plate[:,:,:3]=np.rint(np.clip((1-M)*self.base[:,:,:3]+M*wet,0,255))
  return self.plate

@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 # Keep the cheek plane, catchlight and jaw in register.
 F.move(1,('breath',.15,2.4),('lean',1.24,.06))
 w=Y(572,462)*X(1084,861)
 F.turn(w,(693,432),('sigh',-2.05),('lean',.66),('turn',.89))
 F.move(w,('sigh',-2.6,5.9),('breath',-.83,1.24))
 # Motion shared by the cropped left locks as far as their branch.
 k=Y(71,239)*X(521,361)
 F.turn(k,(270,153),('wind',5.65),('bow',-1.68))
 F.move(O(216,224,136,188,-37),('back',-5.12,4.2))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(O(579,436,22,10,-28),('sigh',.52,-1.6),('partner',.85,1))
 F.move(O(557,332,23,42,-3),('sigh',-.1,1.57))
 F.move(O(481,274,64,39,28),('wind',-6,2.2),('trail',-2,1.3))
 F.move(O(561,250,42,117,-13),('trail',-4,.38))
 F.move(O(597,302,33,82,-4),('wind',-7.65,.9),('late',-6,3.1))
 # Deflect the back mass away from the shoulder. The collar keeps its weight.
 long=F.matte(0,26)
 F.turn(X(569,741)*Y(133,438)*X(680,738)*long,(694,212),('back',-6.75),('late',-2.7))
 F.move(X(696,778)*O(753,486,90,202,-9),('trail',16,-6.8),('bow',4.2,2.8))
 F.move(O(883,511,98,242,-20),('wind',21,-8),('late',11.3,-4.1))
 F.move(O(983,464,119,238,-41),('trail',29,-13),('bow',4,-5.4))
 F.move(O(900,213,206,223,-36),('back',8,-4))
 # The shoulder follows the body.

def prepare(S):
 y,x=grid(S)
 S.sig['sigh']=S.settings['life']*(pulse(.67,1.81,1.4,2.52)+.47*pulse(6.42,1.37,.44,1.67))
 S.paints.append(Droplet(S))
 # The side bangs are all split through the open intervals of the original.
 def outer(F):
  F.bend(F.Y(255,314),(224,228),(344,395),('back',17.2,1.2),('trail',16,2.52),rot=.85)
  F.move(F.Y(331,401),('late',-12,3),('tip',-3,6.5))
 def second(F):
  F.bend(F.Y(307,351),(249,245),(370,373),('wind',15.3,1.35),('tip',11.66,2.04),rot=.94)
  F.move(F.Y(311,372),('late',-8.74,5),('bow',1.5,-2))
 def sweep(F):
  F.bend(F.Y(274,318),(318,229),(447,362),('wind',10,1.09),('trail',10,2.74))
  F.move(F.Y(290,372),('back',-5.62,8.42),('late',-2,5.6))
 def short(F):
  F.turn(F.X(363,411)*F.Y(266,315),(351,268),('wind',7.4),('tip',4.2))
  F.move(F.X(368,432)*F.Y(279,314),('trail',-4.2,2.8))
 # Split from the outside inward. Overlap inside the original painted
 # roots only. The four fork points and their margins differ by a few pixels.
 raw=S.base.copy()
 support=np.zeros_like(x,bool)
 left=0.
 for i,(pts,fork,name,fn) in enumerate([
  ([(152,191),(230,211),(266,228),(277,235),(288,243),(300,251),(320,268),(348,296),(365,324),(385,355),(409,398)],267,'outside golden point',outer),
  ([(152,202),(230,238),(290,276),(310,294),(316,301),(323,308),(335,325),(347,349),(355,377),(375,400),(409,431)],316,'split point',second),
  ([(152,274),(207,309),(259,341),(279,358),(283,362),(285,364),(293,372),(302,384),(310,398),(320,416),(336,468),(374,482)],280,'wide third sweep',sweep),
  ([(152,312),(229,355),(242,365),(253,377),(267,393),(284,414),(305,457),(324,484),(376,487)],231,'amber interior point',short)]):
  right=np.interp(y,*np.array(pts).T)
  bound=(y>158)&(y<431)&(x>=left)&(x<right)
  p=raw.copy();p[~bound]=0
  # Leave a short shared contact area to prevent sampling an open seam.
  margin=sm(fork-1,fork-11,y)*3.4
  S.base[bound&(y>167)]=0
  root=(y>158)&(abs(x-right)<margin)
  support|=root
  S.parts.append((name,p,pixels(fn),edge))
  left=right
 S.base[support]=raw[support]

