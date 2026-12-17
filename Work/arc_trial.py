from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from check import *
initctx()
s=Scene('20')
o=next(z for z in s.surfaces if z.name=='painted curl')
h=next(z for z in s.surfaces if z.name=='curl shade')
p=Path('20/arc20.py')
text=p.read_text()
for i,sigma in enumerate([0,5,8,11]):
 change=""" # Soften the join between the pinned section and the moving tangent.
 k=np.exp(-.5*(np.arange(-30,31)/%.3f)**2)
 soft=np.convolve(np.pad(z,30,mode='edge'),k/k.sum(),mode='valid')
 factor=np.minimum(1.,np.maximum(0.,(s[:-1]-34)/26))*np.minimum(1.,np.maximum(0.,(156-s[:-1])/30))
 z+=mix*factor*factor*(3-2*factor)*(soft-z)"""%sigma
 local={}
 source=text.replace(' xy=np.vstack',change+'\n xy=np.vstack') if sigma else text
 exec(source,local)
 poses=np.float32([local['strip'](k,arc,1) for k in angles])*.5
 if i==0:orig=poses
 o.warp=(o.warp[0],poses)
 h.warp=(h.warp[0],poses+sm(404,515,o.rest[:,:,1:]*2)*np.array([2.1,2.9],'f4'))
 m=1;up=1
 for f in range(N):
  a=o.pose(f)
  dx=a[:,1:]-a[:,:-1];dy=a[1:]-a[:-1]
  for u,v,ref in ((dx[:-1],dy[:,:-1],o.area),(dx[1:],dy[:,1:],o.area2)):
   ar=((u[:,:,0]*v[:,:,1]-u[:,:,1]*v[:,:,0])/ref)[o.visible]
   m=min(m,ar.min());up=max(up,ar.max())
 print(i,sigma,m,up,'max change',2*np.abs(orig-poses).max(),flush=True)
 root=Path('../Work')
 (root/('curve%d.py'%i)).write_text(source)
 pieces=[np.array(put(s.img(f).crop((357,358,619,568)))) for f in [218,136,0]]
 a=np.hstack(pieces)
 if i==0:out=a
 else:out=np.vstack([out,a])
Image.fromarray(out).save(root/'compare_curl.png')
