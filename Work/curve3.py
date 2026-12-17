import numpy as np
# Strip follows the painted lock. Column three is half width in source pixels.
control=np.array([[466,330,47],[469,355,42],[473,377,36],[480,400,32],[490,425,26],[503,453,20],[518,485,16],[526,510,14],[529,535,13],[525,558,14],[517,577,15],[502,590,15],[482,596,12],[461,599,10],[446,603,6],[437,610,4],[433,620,3],[434,631,3]],float)
def curve(p):
 a=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
 A,B,C,D=[a[k:k+len(p)-1,None,:] for k in range(4)]
 t=np.arange(15)[None,:,None]/15
 q=B+.5*t*(C-A+t*(2*A-5*B+4*C-D+t*(3*B-3*C+D-A)))
 return np.vstack([q.reshape(-1,3),p[-1]])
q=curve(control)
dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]
s=np.linspace(0,dist[-1],193)
center=np.stack([np.interp(s,dist,c) for c in q[:,:2].T],1)
width=np.interp(s,dist,q[:,2])
delta=np.diff(center,axis=0)
length=np.linalg.norm(delta,axis=1)
angle=np.arctan2(-delta[:,0],delta[:,1])
if __name__=='__main__':print(np.stack((s[:-1],np.degrees(angle)),axis=1)[::10].round())
def strip(angles,arc,mix=1.):
 # angles define the tangent, so length is conserved through the turn
 a=np.radians(np.interp(s[:-1],arc,angles))
 a=np.convolve(np.pad(a,7,mode='edge'),np.ones(15)/15,mode='valid')
 blend=np.clip((s[:-1]-52)/46,0,1)*mix
 z=angle+(a-angle)*blend
 # Soften the join between the pinned section and the moving tangent.
 k=np.exp(-.5*(np.arange(-30,31)/11.000)**2)
 soft=np.convolve(np.pad(z,30,mode='edge'),k/k.sum(),mode='valid')
 factor=np.minimum(1.,np.maximum(0.,(s[:-1]-34)/26))*np.minimum(1.,np.maximum(0.,(156-s[:-1])/30))
 z+=mix*factor*factor*(3-2*factor)*(soft-z)
 xy=np.vstack([center[0],center[0]+np.cumsum(length[:,None]*np.stack([-np.sin(z),np.cos(z)],1),0)])
 # a small amount of foreshortening when the curl reaches toward the viewer
 depth=np.clip((xy[-1,1]-550)/130,0,1)
 k=mix*(.045+.18*depth**2)
 xy[:,1]-=k*np.maximum(0,xy[:,1]-421)
 v=np.r_[z[0],.5*(z[:-1]+z[1:]),z[-1]]
 offset=np.stack([np.cos(v),np.sin(v)],1)*width[:,None]
 return np.float32(xy[:,None,:]+np.linspace(-1,1,17)[None,:,None]*offset[:,None,:])
