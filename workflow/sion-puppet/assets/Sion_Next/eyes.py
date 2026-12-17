import numpy as np,cv2 as cv
from motion import sm
def color(hexadecimal):
 return np.frombuffer(bytes.fromhex(hexadecimal.lstrip('#')),np.uint8).astype('f4')
def blend(a,b,w):
 return a+(b-a)*w[:,:,None]
def polygon(x,y,points,scale=3):
 h,w=x.shape;mask=np.zeros((h*scale,w*scale),'uint8')
 xy=(np.asarray(points)-[x[0,0],y[0,0]])*(2*scale)+(scale-1)*.5
 cv.fillPoly(mask,[np.rint(xy).astype('i4')],255)
 return cv.resize(mask,(w,h),interpolation=cv.INTER_AREA).astype('f4')/255
class Lid:
 def __init__(self,scene,bounds,line,depth,skin,ink='372339',width=1,outer=-1,
              fringe=(),lashes=None,channel='blink',pupil=None,bow=.10,shade=None,hair=None,span=.84,offset=0,cover_paint=(),rim=0):
  self.channel=channel;self.span=span;self.offset=offset
  self.outer=outer
  self.scene=scene
  self.ink=color(ink)
  vertices=np.asarray(bounds)
  l,t=np.maximum(np.floor(vertices.min(0)*2).astype('i4')-6,0)
  r,b=np.minimum(np.ceil(vertices.max(0)*2).astype('i4')+6,scene.size)
  self.box=(int(l),int(t),int(r-l),int(b-t))
  y,x=(np.mgrid[t:b,l:r].astype('f4')+.5)*.5
  self.orig=scene.base[t:b,l:r].copy()
  self.mask=cv.GaussianBlur(polygon(x,y,bounds),(0,0),.77)
  p0,p1,p2=np.array(line,'f4')
  mid=(p0+p2)/2
  L=np.linalg.norm(p2-p0)*.5
  ax,ay=(p2-p0)*.5/L
  self.u=u=((x-mid[0])*ax+(y-mid[1])*ay)/L
  self.v=v=-(x-mid[0])*ay+(y-mid[1])*ax
  self.L=L
  self.depth=depth
  self.top=(-(p1[0]-mid[0])*ay+(p1[1]-mid[1])*ax)*(1-u*u)
  self.closed=depth*(.83-.34*u*u)-L*bow*u*u
  self.stroke=max(.72,L*.049)*width
  self.gaze=pupil or [float(mid[0]-ay*depth*.27),float(mid[1]+ax*depth*.27),float(L*.76),float(max(2.,.69*depth))]
  if isinstance(skin,str):skin=[skin,skin]
  mix=sm(-1,1,u)
  if shade is not None:
   x0,y0,x1,y1,w=shade
   mix=sm(-w,w,((x-x0)*(y1-y0)-(y-y0)*(x1-x0))/np.hypot(x1-x0,y1-y0))
  self.skin=blend(color(skin[0]),color(skin[1]),mix)
  self.skin-=np.exp(-np.square((v-self.top)/max(L*.4,1)))[:,:,None]*[17,21,20]
  # Keep cheek and temple gradients right up to the moving lid.
  # Dissolve the boundary where the two skin samples agree, never across the iris.
  delta=np.max(np.abs(self.orig[:,:,:3].astype('f4')-self.skin),axis=2)
  dist=cv.distanceTransform((self.mask>.5).astype('uint8'),cv.DIST_L2,5)*.5
  soft=sm(0,max(L*.30,1.5),dist)
  skin_sample=(1.-sm(27,65,delta))*(1.-self.mask)
  # Diffuse neighbouring skin, not the sclera or glints within the old eye.
  radius=max(2.,L*.34)
  smooth=cv.GaussianBlur(skin_sample,(0,0),radius)
  donor=cv.GaussianBlur(self.orig[:,:,:3].astype('f4')*skin_sample[:,:,None],(0,0),radius)
  self.skin=blend(self.skin,donor/np.maximum(.00001,smooth[:,:,None]),sm(.006,.22,smooth)*(.94-.48*soft))
  self.cover=np.zeros_like(u)
  self.hair=self.skin.copy()
  for pts,pigment in fringe:
   a=polygon(x,y,pts)
   phase=sm(pts[0][1],pts[-1][1]+.01,y)
   paint=blend(color(pigment[:6]),color(pigment[-6:]),phase)
   edge=np.maximum(0,a-cv.erode(a,np.ones((3,3),'uint8')))
   paint*=1.-.22*edge[:,:,None]
   self.hair=blend(self.hair,paint,a)
   self.cover=np.maximum(self.cover,a)
  if hair is not None:
   for i in hair:
    from PIL import Image
    a=np.asarray(Image.open(scene.path/('part_%03d.png'%i)).crop((l,t,r,b)).convert('RGBA'))
    layer=a[:,:,:3].astype('f4')
    # Recover hair tone from above the eye where the dark lash was baked in.
    pos=np.mgrid[:layer.shape[0],:layer.shape[1]].astype('f4')
    donor=cv.remap(layer,pos[1],pos[0]-max(.10*L*2,2),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    match=sm(1.5,10,layer.mean(2))*sm(10,28,donor.mean(2)-layer.mean(2))*sm(-5,3,v-self.top)
    layer=blend(layer,donor,.60*match)
    self.hair=blend(self.hair,layer,a[:,:,3].astype('f4')/255)
    self.cover=np.maximum(self.cover,a[:,:,3].astype('f4')/255)
  for pts,pigment in cover_paint:
   a=cv.GaussianBlur(polygon(x,y,pts),(0,0),1.5)
   self.hair=blend(self.hair,color(pigment),a)
   self.cover=np.maximum(self.cover,a)
  if lashes is not None:
   protect=scene.alpha(lashes)[t:b,l:r].astype('f4')/255
   self.hair=blend(self.hair,self.orig[:,:,:3],protect)
   self.cover=np.maximum(self.cover,protect)
  if rim:
   core=sm(0,rim,dist)
   # At a painted boundary taper only where there is neither ink nor a glint.
   inked=sm(60,128,delta)*sm(.2,1.8,dist)
   blend_in=sm(-.08*L,.05*L,v-self.top)
   self.mask*=np.maximum(core,np.maximum(inked,.94*blend_in*sm(.22,1.55,dist)))
  self.last=False
 def pixels(self,b):
  if b<.0001:
   if not self.last:return None
   self.last=False;return self.orig
  self.last=True
  u=self.u;v=self.v;L=self.L
  k=sm(0,.95,b)
  line=self.top*(1-k)+self.closed*k
  z=v-line
  q=(u-self.offset*k)/(1+(self.span-1)*k)
  thick=self.stroke*(1.26-.43*k)*(.91+self.outer*q*.28)*(.06+.94*sm(1.015,.35,abs(q)))
  wing=sm(1.02,.934,abs(q))
  a=max(.41,.008*L)
  lash=sm(thick+a,thick-a,abs(z))*wing
  lid=self.skin-np.exp(-((z+thick*1.3)/np.maximum(1.,thick*2.3))**2)[:,:,None]*[11,16,16]
  # A soft crease falls into shadow as the lid folds.
  crease=np.exp(-((v-.38*line-.62*self.top-1.8)/max(.6,.024*L))**2)*sm(.98,.72,abs(u))
  lid-=crease[:,:,None]*np.array([17,18,16])*sm(.22,.64,k)
  # Lid crosses the iris, dark edges thin out toward both canthi.
  cover=np.maximum(sm(a,-a,z),sm(.72,.92,b))
  cover=np.maximum(cover,sm(.42,.79,b)*sm(.60,.96,abs(q)))
  lid=blend(lid,self.ink,lash*.84)
  lid=blend(lid,self.hair,self.cover*(1.-lash*.38))
  lid=blend(lid,self.ink,.86*lash)
  out=self.orig.copy()
  out[:,:,:3]=np.clip(blend(self.orig[:,:,:3].astype('f4'),lid,np.maximum(self.mask*cover,lash)*sm(0,.145,b)),0,255).round()
  return out

