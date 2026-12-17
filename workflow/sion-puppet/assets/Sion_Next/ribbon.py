"""Small 2D hair tools. Coordinates use the incoming field convention.
A rising y path can have an arbitrary x curvature. Bind only a free plate.
The rest UVs are never changed. Work from the supplied ink and matte."""
import numpy as np,cv2 as cv
from motion import sm

def curve(y,rows,col=1):
 # Hermite interpolation with endpoint slopes. Knots are (y, x, ...).
 knots=np.array(rows,'f4')
 v=knots[:,col];u=knots[:,0]
 assert (np.diff(u)>0).all()
 m=np.gradient(v,u)
 i=np.clip(np.searchsorted(u,y)-1,0,len(u)-2)
 h=u[i+1]-u[i];t=np.clip((y-u[i])/h,0.,1.)
 return v[i]+(v[i+1]-v[i])*t*t*(3.-2*t)+h*t*(1-t)*((1-t)*m[i]-t*m[i+1])

def lift(F,path,keys,falloff=1):
 # Integrate rotated tangent steps, then rotate cross sections. The complete
 # cubic expansion has bounded storage even on very long UHD canvases.
 # The leading and delayed tracks act on the same spine and share the root.
 y0,y1=path[0][0],path[-1][0]
 v=np.linspace(y0,y1,max(42,int(y1-y0)+1))
 x=curve(v,path)
 dx=np.diff(x);dy=np.diff(v);rest=np.hypot(dx,dy)
 a=np.r_[0,np.cumsum(rest)];a/=a[-1]
 u=(a[:-1]+a[1:])/2
 radius=F.x-np.interp(F.y,v,x)
 angles=[(F.signal(s)*np.deg2rad(deg),power) for s,deg,power in keys]
 def add(t,p,k):
  dx1,dy1=dx,dy
  if k%2:dx1,dy1=-dy1,dx1
  cum=lambda ds:np.interp(F.y,v,np.r_[0,np.cumsum(ds*u**p)])
  offset=radius*np.interp(F.y,v,a**p)
  coeff=(1.,-.5,-1/6,1/24)[k-1]
  F.add(t,(cum(dx1)+(offset if k%2==0 else 0))*coeff,(cum(dy1)+(offset if k%2 else 0))*coeff,falloff)
 # Multinomial terms through order four. Limit large angle excursions.
 from itertools import combinations_with_replacement as terms
 from math import factorial
 for order in range(1,5):
  for idx in terms(range(len(angles)),order):
   n=factorial(order)
   for i in set(idx):n//=factorial(idx.count(i))
   add(n*np.prod([angles[i][0] for i in idx],axis=0),sum(angles[i][1] for i in idx),order)

def filament(src,rows,light,dark,opacity=.83):
 # Thin material only. Rows specify (y, x, radius, opacity) in half units.
 shape=np.zeros_like(src);w=shape.shape[1]
 x0=max(0,int(min(p[1]-p[2] for p in rows)*2-14));x1=min(w,int(max(p[1]+p[2] for p in rows)*2+15))
 y0=max(0,int(rows[0][0]*2));y1=min(shape.shape[0],int(rows[-1][0]*2+1))
 y=(np.arange(y0,y1,dtype='f4')[:,None]+.5)*.5
 x=(np.arange(x0,x1,dtype='f4')[None,:]+.5)*.5
 c=curve(y,rows);width=np.maximum(.01,curve(y,rows,2))
 d=x-c
 mat=np.clip(curve(y,rows,3),0,1)*np.clip(.5+(width-np.abs(d))*1.7,0,1)
 shade=sm(-.85,.78,d/np.maximum(.15,width))[:,:,None]
 plate=shape[y0:y1,x0:x1]
 plate[:,:,3]=np.rint(mat*255*opacity)
 plate[:,:,:3]=np.rint(light*(1-shade)+dark*shade)
 return shape
