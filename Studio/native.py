"""Coordinates in original pixels for the new 1024-pixel paintings."""
from motion import Field, sm, pulse, shift
import cv2 as cv, numpy as np
from puppet import read

def poly(a,pts):
 out=np.zeros(a.shape[:2],'uint8')
 cv.fillPoly(out,[np.rint(np.asarray(pts)).astype('i4')],255)
 return out

def part(s,i):
 return read(s.path/('part_%03d.png'%i))

def grid(s):
 return np.mgrid[:s.size[1],:s.size[0]].astype('f4')+.5

def edge(*args):
 return tuple(float(v)*.5 for v in args)
free=(0,0,0,0)

class Pixels(Field):
 def __init__(self,f):
  self.f=f
  super().__init__(f.xy*2,f.signals,f.scene)
 def add(self,signal,dx,dy,weight=1):
  self.f.add(signal,dx*.5,dy*.5,weight)
 def matte(self,ids,sigma=18):
  return self.f.matte(ids,sigma*.5)
 def zone(self,pts,fade=30):
  return self.f.zone(np.asarray(pts)*.5,fade*.5)
def pixels(f):
 def perform(field):return f(Pixels(field))
 return perform

def eye(s,outline,arch,depth,*args,**kwargs):
 if 'pupil' in kwargs:kwargs['pupil']=tuple(np.array(kwargs['pupil'])*.5)
 for key in ('fringe','cover_paint'):
  if key in kwargs:kwargs[key]=[(np.asarray(pts)*.5,col) for pts,col in kwargs[key]]
 if 'rim' in kwargs:kwargs['rim']*=.5
 if 'shade' in kwargs:kwargs['shade']=np.asarray(kwargs['shade'])*.5
 s.eye(np.asarray(outline)*.5,np.asarray(arch)*.5,depth*.5,*args,**kwargs)
def lip(s,x,y,r,a=0.):
 s.lip=(x*.5,y*.5,r*.5,a)

def cut(s,label,path,action,**kwargs):
 s.cut(label,np.asarray(path)*.5,pixels(action),**kwargs)

def mixer(a,b,t):
 p=(t>.00001)
 if not p.any():return
 alpha=t[p,None]
 aa=a[p].astype('f4');bb=b[p].astype('f4')
 wa=aa[:,3:]*(1-alpha);wb=bb[:,3:]*alpha
 c=np.concatenate([(aa[:,:3]*wa+bb[:,:3]*wb)/np.maximum(.00001,wa+wb),wa+wb],axis=1)
 a[p]=np.clip(np.rint(c),0,255)

def heal(img,cover,rad=4):
 mask=np.uint8(cover)*255
 if not mask.any():return
 x,y,w,h=cv.boundingRect(mask)
 p=img[max(y-rad*3,0):y+h+rad*3,max(x-rad*3,0):x+w+rad*3]
 p[:,:,:3]=cv.inpaint(p[:,:,:3],mask[max(y-rad*3,0):y+h+rad*3,max(x-rad*3,0):x+w+rad*3],rad,cv.INPAINT_NS)

