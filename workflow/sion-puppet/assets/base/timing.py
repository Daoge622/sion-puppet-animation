import numpy as np,json
N=606
def periodic(t,x,y):
 x,y=map(np.array,(x,y))
 b=np.diff(x);m=np.diff(y,axis=0)/b[:,None]
 p=np.roll(m,1,axis=0)
 h=np.zeros_like(m)
 valid=p*m>0
 h[valid]=2*m[valid]*p[valid]/(m[valid]+p[valid])
 h=np.vstack((h,h[0]))
 w=t%x[-1];i=np.searchsorted(x,w,'right')-1
 u=((w-x[i])/b[i])[:,None]
 return y[i]+(y[i+1]-y[i])*u*u*(3-2*u)+u*(1-u)*b[i,None]*((1-u)*h[i]-u*h[i+1])
def bake():
 keys=json.load(open('poses.json'))
 data=json.load(open('landmarks.json'))
 # close the reference across the last half-beat
 xy=np.array(list(data.values())).T
 xy=np.vstack([xy,xy[0]])
 cloth=periodic(np.arange(N)/N*len(xy[:-1]),np.arange(len(xy)),xy)
 # Different lengths for the three measured passes
 phase=np.interp(np.arange(N),[0,187,405,N],[0,84,168,252])
 sheet=np.array(keys['sheet'])
 air=periodic(phase,sheet[:,0],sheet[:,1:])
 poses=np.array(keys['angles'])
 angles=periodic(phase,poses[:,0],poses[:,1:])
 return np.hstack([air,cloth]),angles,np.array(keys['arc'])
