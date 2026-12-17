"""Periodic, hand-keyed 2D animation. Monotone cubic spacing, no frame blending."""
import numpy as np,json
def track(keys):
 frames,values=np.array(keys,dtype=float).T
 assert frames[0]==0 and frames[-1]==720 and values[0]==values[-1]
 length=np.diff(frames)
 assert (length>0).all()
 slope=np.diff(values)/length
 prev=np.roll(slope,1)
 tangent=np.zeros_like(slope)
 mask=prev*slope>0
 tangent[mask]=2*prev[mask]*slope[mask]/(prev[mask]+slope[mask])
 tangent=np.r_[tangent,tangent[0]]
 x=np.arange(720)
 i=np.searchsorted(frames,x,side='right')-1
 t=(x-frames[i])/length[i]
 k=t*t*(3-2*t)
 return (1-k)*values[i]+k*values[i+1]+t*(1-t)*length[i]*((1-t)*tangent[i]-t*tangent[i+1])
def bake():
 curves=json.load(open('poses.json'))
 a,b,c,d,e=[track(curves[k]) for k in ['long','bend','lock','cloth','tails']]
 lag=np.roll
 return np.stack([a,b,lag(b,12),lag(.67*a+.33*d,10),c,lag(c,13)*.64+.36*b,d,lag(.75*d+.25*e,7),e,lag(.82*e+.18*b,11),.62*a+.38*e,lag(a,7)],1)
