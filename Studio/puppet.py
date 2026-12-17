import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
from motion import *
from eyes import Lid
import json,sys,math,subprocess,time,importlib.util
import moderngl as gl
from PIL import Image
cv.setNumThreads(2)
FILMS=ROOT.parent/'Films'
TEST=ROOT.parent/'Review'
def module(path):
 spec=importlib.util.spec_from_file_location('pose',path)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 return m
def read(path):
 return np.asarray(Image.open(path).convert('RGBA')).copy()
def pm(a):
 v=a.copy()
 v[:,:,:3]=np.rint(v[:,:,:3]*(v[:,:,3:].astype('f4')/255))
 return v
def smoothmatte(m,pixels):
 return cv.GaussianBlur(m,(0,0),pixels) if pixels else m
def poly(a,pts):
 m=np.zeros(a.shape[:2],'uint8')
 cv.fillPoly(m,[np.rint(np.array(pts)*2).astype('i4')],255)
 return m
def crop(a,rect):
 l,t,r,b=rect
 return a[t:b,l:r]
def meta(key):
 return next(m for m in json.load(open('scenes.json')) if m['key']==key)
def initctx():
 global ctx,P,finish,tri
 ctx=gl.create_standalone_context()
 def shader(p):
  return ctx.program(vertex_shader=Path(p+'.vert').read_text(),fragment_shader=Path(p+'.frag').read_text())
 P=shader('surface');finish=shader('finish')
 tri=ctx.vertex_array(finish,[])
class Surface:
 def __init__(self,owner,name,plate,act,edge,step=4):
  self.owner=owner;self.name=name
  x,y,w,h=cv.boundingRect(plate[:,:,3])
  assert w>0 and h>0,name
  # Align all grids for attached sections of the same artwork.
  l=max(0,(x//(2*step)-1)*2*step);t=max(0,(y//(2*step)-1)*2*step)
  r=min(plate.shape[1],(math.ceil((x+w)/(2*step))+1)*2*step)
  b=min(plate.shape[0],(math.ceil((y+h)/(2*step))+1)*2*step)
  self.origin=(l,t)
  self.box=(l/2,t/2,(r-l)/2,(b-t)/2)
  self.tex=ctx.texture((r-l,b-t),4,pm(plate[t:b,l:r]).tobytes())
  self.tex.repeat_x=self.tex.repeat_y=False
  X=np.r_[np.arange(l,r,2*step),r]*.5;Y=np.r_[np.arange(t,b,2*step),b]*.5
  self.rest=xy=np.stack(np.meshgrid(X,Y),axis=-1).astype('f4')
  self.warp=getattr(owner,"warps",{}).get(name)
  if self.warp is not None:
   self.rest=xy=self.warp[0]
  self.step=step
  field=Field(xy,owner.sig,owner)
  owner.rig.common(field)
  if act:
   import breeze
   field.signals=breeze.surface(owner.sig,name,owner.settings)
   act(field)
  self.mat,self.weights=field.compile(edge)
  self.flat=xy.flatten()
  if self.weights.size:
   # Only keep varying controls for this surface
   keep=np.any(self.weights!=0,axis=1)
   self.weights=self.weights[keep];self.mat=self.mat[:,keep].copy()
  n=xy.shape[1];a=np.arange(xy.size//2,dtype='i4').reshape(xy.shape[:2])[:-1,:-1]
  idx=(a[:,:,None]+np.array([0,1,n,n,1,n+1],dtype='i4'))
  self.buf=ctx.buffer(reserve=xy.nbytes,dynamic=True)
  self.uv=ctx.buffer(xy.tobytes());self.idx=ctx.buffer(idx.tobytes())
  self.vao=ctx.vertex_array(P,[(self.buf,'2f','p'),(self.uv,'2f','rest')],self.idx)
  # Area ratio for both triangles, including the last partial cell
  self.area=np.diff(Y)[:,None]*np.diff(X)[None,:]
  self.area2=self.area
  if self.warp is not None:
   dx=xy[:,1:]-xy[:,:-1];dy=xy[1:]-xy[:-1]
   def area(u,v):return u[:,:,0]*v[:,:,1]-u[:,:,1]*v[:,:,0]
   self.area=area(dx[:-1],dy[:,:-1]);self.area2=area(dx[1:],dy[:,1:])
  self.visible=cv.remap(cv.dilate(plate[:,:,3],np.ones((step*4+1,step*4+1),'uint8')),xy[:-1,:-1]*2,None,cv.INTER_NEAREST)>3
 def pose(self,f):
  if f<0 or not self.weights.size:return self.rest
  base=self.flat if self.warp is None else self.warp[1][f%N].reshape(-1)
  return (base+self.mat[f%N]@self.weights).reshape(self.rest.shape)
 def draw(self,f,i):
  q=self.pose(f)
  self.buf.write(q.tobytes())
  P['box']=self.box;P['part']=i
  self.tex.use(0)
  self.vao.render()
 def release(self):
  for obj in (self.vao,self.idx,self.uv,self.buf,self.tex):obj.release()
class Scene:
 def __init__(self,key,overrides=None,output_root=None):
  self.key=key;self.path=Path(key)
  self.meta=meta(key);self.name=key+'_'+self.meta['name']
  self.test=(Path(output_root)/'Review' if output_root else TEST)/self.name;self.test.mkdir(parents=True,exist_ok=True)
  self.target=(Path(output_root)/'Films' if output_root else FILMS)/self.name
  self.rig=module(self.path/'choreography.py')
  self.settings=json.loads((self.path/'controls.json').read_text(encoding='utf-8-sig'))
  if overrides is not None:self.settings.update(overrides)
  import breeze
  self.sig=breeze.base(signals(int(key),self.settings),self.settings)
  self.base=read(self.path/'original.png')
  self.size=np.array(self.base.shape[1::-1]);self.w,self.h=self.size/2
  self.cache={};self.parts=[];self.rear=[];self.eyes=[];self.paints=[];self.lip=[0]*4;self.framebuffers={}
  self.edge=getattr(self.rig,'edge',(0,0,0,95))
  self.step=getattr(self.rig,'step',4)
  self.rig.prepare(self)
  self.surfaces=[Surface(self,'body',self.base,self.rig.main,self.edge,self.step)]
  for name,art,act,edge in self.parts:
   self.surfaces.append(Surface(self,name,art,act,edge,self.step))
  self.order=list(range(len(self.surfaces)))
  for name,art,act,edge in self.rear:
   self.order.insert(0,len(self.surfaces))
   self.surfaces.append(Surface(self,name,art,act,edge,self.step))
  self.parts.clear();self.rear.clear();self.cache.clear()
  self.base=None
 def alpha(self,ids):
  if isinstance(ids,int):ids=[ids]
  out=None
  for i in ids:
   if i not in self.cache:
    self.cache[i]=np.array(Image.open(self.path/('part_%03d.png'%i)).getchannel('A'))
   a=self.cache[i]
   out=a if out is None else np.maximum(out,a)
  return out
 def eye(self,*args,**kwargs):
  self.eyes.append(Lid(self,*args,**kwargs))
 def cut(self,name,pts,act,edge=None,mask=None,pad=3,heal=False,feather=0):
  # Split only where the hair/cloth is actually free. An overlap left at
  # the attachment prevents pinholes along the shared unbent root.
  m=poly(self.base,pts)
  if mask is not None:m=np.minimum(m,mask)
  cut=self.base.copy()
  cut[:,:,3]=np.rint(cut[:,:,3]*(smoothmatte(m,feather).astype('f4')/255))
  if heal:
   self.base[:,:,:3]=cv.inpaint(self.base[:,:,:3],m,5,cv.INPAINT_NS)
  else:
   if pad:m=cv.erode(m,np.ones((2*pad+1,)*2,'uint8'))
   self.base[:,:,3]=np.rint(self.base[:,:,3]*(1-m.astype('f4')/255))
  self.parts.append((name,cut,act,self.edge if edge is None else edge))
 def frame(self,f,size,debug=False):
  if size not in self.framebuffers:
   self.framebuffers[size]=[ctx.framebuffer([ctx.texture(size,4)]) for _ in range(2)]
  src,dst=self.framebuffers[size]
  src.use();src.clear()
  ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
  P['debug']=int(debug);P['dim']=(self.w,self.h);P['pitch']=self.step*4
  def get(k):return float(self.sig[k][f%N]) if f>=0 else 0.
  b=get('blink');g=get('glance')*(1.-b)
  P['focus']=(g*.096,g*.019)
  P['smile']=get('smile');P['lip']=self.lip
  aim=np.zeros((4,4),'f4')
  body=self.surfaces[0]
  for j,eye in enumerate(self.eyes):
   aim[j]=eye.gaze
   img=eye.pixels(get(eye.channel))
   if img is not None:
    x,y,w,h=eye.box
    body.tex.write(pm(img).tobytes(),viewport=(x-body.origin[0],y-body.origin[1],w,h))
  for patch in self.paints:
   x,y,w,h=patch.box
   img=patch.pixels(f if f<0 else f%N)
   body.tex.write(pm(img).tobytes(),viewport=(x-body.origin[0],y-body.origin[1],w,h))
  P['eyes'].write(aim.tobytes())
  for i in self.order:self.surfaces[i].draw(f,i)
  ctx.disable(gl.BLEND)
  dst.use();src.color_attachments[0].use(0);tri.render(vertices=3)
  return dst.read(components=4)
 def img(self,f,size=None,debug=False):
  size=size or tuple(self.size)
  return Image.frombytes('RGBA',size,self.frame(f,size,debug))
 def release(self):
  for item in self.surfaces:item.release()
  for a,b in self.framebuffers.values():
   for v in (a,b):
    for tex in v.color_attachments:tex.release()
    v.release()
 def dims(self,mode):
  # Preserve original aspect ratio to within rounding to an even pixel.
  portrait=self.h>self.w
  L={'HD':1920,'4K':3840,'watch':1280,'mesh':1280,'sample':1024}[mode]
  if self.key=="51" and mode in ("HD","4K"):
   W=1080 if mode=="HD" else 2160
   return (W,round(W*self.h/self.w/2)*2)
  if portrait:return (round(L*self.w/self.h/2)*2,L)
  return (L,round(L*self.h/self.w/2)*2)
