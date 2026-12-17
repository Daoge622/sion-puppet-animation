"""Pose library and spatial weight functions. Distances in half source pixels."""
import numpy as np,cv2 as cv
from timing import bake,N
tracks,angles,arc=bake()
f=np.arange(N)
tau=np.pi*2*f/N
sec=f/60.
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def shift(a,d):
 return np.roll(a,int(d))
def pulse(t,a,b,c):
 return sm(t,t+a,sec)-sm(t+a+b,t+a+b+c,sec)
def signals(index,settings):
 q=index*.713
 # Two long breaths. Head reaches the crest a little after the sternum.
 lift=-(np.cos(2*tau+q)*.45+.08*np.sin(4*tau+q)+.045*np.cos(tau))
 gaze=np.zeros(N)
 for t,end,g in settings['looks']:
  gaze+=g*(sm(t,t+.18,sec)-sm(end,end+.26,sec))
 b=sum((pulse(*z) for z in settings['blinks']),np.zeros(N))
 b2=sum((pulse(*z) for z in settings.get('partner',[])),np.zeros(N))
 h,a,c,d,j,k,s,u,p,r,v,y=tracks.T
 # Three lengths and three intensities. Slight changes at each successive crest.
 amp=.97+.088*np.sin(tau+q)+.047*np.cos(2*tau-.4)
 strength=settings['wind']
 cloth=settings['cloth']
 life=settings['life']
 out=dict(wind=(h-.39)*amp,bow=(a-.07)*amp,tip=(c-.38)*amp,back=(d-.43)*amp,
          trail=(j-.4)*amp,late=(k-.41)*amp,
          dress=(s-.34),hem=(u-.34),puff=(p-.4),cuff=(r-.4),silk=(v-.42),
          breath=lift,turn=.3*np.sin(tau-q)+.22*(y-.55)+.16*np.sin(tau*3),head=(y-.49)*.65+shift(lift,6)*.38,
          partner=.42*np.sin(2*tau-q-1.2)+.10*np.cos(tau+q),
          glance=gaze,blink=b,blink2=b2,smile=pulse(2.1,1.6,1.8,2.9),lean=np.sin(tau+q)*.36+.14*np.sin(2*tau+q))
 for name in ('wind','bow','tip','back','trail','late'):
  out[name]*=strength
 for name in ('dress','hem','puff','cuff','silk'):
  out[name]*=cloth
 for name in ('breath','turn','head','partner','lean'):
  out[name]*=life
 return out

class Field:
 def __init__(self,xy,signals,scene):
  self.xy=xy;self.x=xy[:,:,0];self.y=xy[:,:,1]
  self.scene=scene;self.signals=signals;self.channels={}
 def signal(self,key):
  if isinstance(key,str):return self.signals[key]
  if isinstance(key,tuple):return shift(self.signals[key[0]],key[1])
  return key
 def add(self,signal,dx,dy,weight=1):
  s=self.signal(signal)
  key=s.tobytes()
  if key not in self.channels:
   self.channels[key]=[s,np.zeros_like(self.xy)]
  self.channels[key][1][:,:,0]+=dx*weight
  self.channels[key][1][:,:,1]+=dy*weight
 def move(self,weight,*args):
  for a in args:self.add(*a,weight=weight)
 def turn(self,weight,root,*args):
  x,y=root
  for sig,deg in args:
   a=self.signal(sig)*np.radians(deg)
   self.add(np.sin(a),y-self.y,self.x-x,weight)
   self.add(np.cos(a)-1,self.x-x,self.y-y,weight)
 def bend(self,weight,root,tip,*args,rot=.82):
  # Increasing tangent rotation along the strand. Integrate the chord and
  # rotate each cross-section. Independent envelope for the hook at the end.
  dx,dy=tip[0]-root[0],tip[1]-root[1]
  L=np.hypot(dx,dy);ax=dx/L;ay=dy/L
  x=self.x-root[0];y=self.y-root[1]
  a=(x*ax+y*ay)/L;r=(y*ax-x*ay)/L
  t=np.clip(a,0,1);extra=np.maximum(a-1,0)
  # Approximate centerline integrals with terms through second order.
  # The correction is shortened near wide cloth cross sections.
  groups=[]
  for sig,deg,power in args:
   s=self.signal(sig)*np.radians(deg)
   k=t**power
   v=(t/(1+power)+extra)*k
   u=-r*rot*k
   self.add(s,dx*u-dy*v,dy*u+dx*v,weight)
   groups.append((s,power,k))
  for i,(s,p,k) in enumerate(groups):
   for j,(s2,p2,k2) in enumerate(groups[:i+1]):
    u=-(t/(1+p+p2)+extra)*k*k2
    v=-r*rot*k*k2
    self.add(s*s2*(.5 if i==j else 1.),dx*u-dy*v,dy*u+dx*v,weight)
 def X(self,a,b):return sm(a,b,self.x)
 def Y(self,a,b):return sm(a,b,self.y)
 def oval(self,x,y,rx,ry,angle=0,core=.12):
  a=np.radians(angle);dx=self.x-x;dy=self.y-y
  u=(np.cos(a)*dx+np.sin(a)*dy)/rx;v=(np.cos(a)*dy-np.sin(a)*dx)/ry
  return sm(1,core,np.sqrt(u*u+v*v))
 def zone(self,pts,fade=30):
  # Signed distance in drawing coordinates, sampled on the actual mesh
  m=np.zeros((int(self.scene.h)+4,int(self.scene.w)+4),'uint8')
  cv.fillPoly(m,[np.int32(pts)],255)
  dist=cv.distanceTransform(m,cv.DIST_L2,5)-cv.distanceTransform(255-m,cv.DIST_L2,5)
  return sm(-fade,fade,cv.remap(dist,self.x,self.y,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE))
 def matte(self,ids,sigma=18):
  if isinstance(ids,int):ids=[ids]
  a=self.scene.alpha(ids)
  size=(int(np.ceil(self.scene.w/2)),int(np.ceil(self.scene.h/2)))
  a=cv.resize(a,size,interpolation=cv.INTER_AREA).astype('f4')/255
  a=cv.GaussianBlur(a,(0,0),sigma*.5)
  return cv.remap(a,self.x*.5,self.y*.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 def body(self,head,chest,hips,amount=1,region=1,angle=1,tilt=.85):
  # Three anchors form a parent motion for every attached part, including cutouts
  hx,hy=head;cx,cy=chest;bx,by=hips
  def along(a,b):
   dx,dy=b[0]-a[0],b[1]-a[1]
   return ((self.x-a[0])*dx+(self.y-a[1])*dy)/(dx*dx+dy*dy)
  headw=sm(.96,.28,along(head,chest))
  fall=sm(1.08,-.18,along(chest,hips))*region
  self.move(fall,('breath',1.4*amount,4.5*amount),('lean',4*amount,0))
  self.move(fall*headw,('head',1.1*amount,2.7*amount),('blink',0,.6*amount),('glance',.48*amount,0))
  self.turn(headw*region,head,('turn',tilt*angle),('blink',-.098*angle))
  self.turn(fall,hips,('lean',.36*angle))
 def compile(self,edge):
  sx,sy,ex,ey=edge
  for _,d in self.channels.values():
   if sx:d[:,:,0]*=self.X(0,sx)
   if ex:d[:,:,0]*=self.X(self.scene.w,self.scene.w-ex)
   if sy:d[:,:,1]*=self.Y(0,sy)
   if ey:d[:,:,1]*=self.Y(self.scene.h,self.scene.h-ey)
  mat=np.array([s for s,d in self.channels.values()],'f4').T.copy()
  weights=np.array([d.flatten() for s,d in self.channels.values()],'f4')
  return mat,weights

