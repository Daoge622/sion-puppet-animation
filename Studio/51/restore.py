"""Repair the in-picture dialogue box locally from the other stocking and strap.
The control file can switch back to the delivered pixels."""
import numpy as np,cv2 as cv
from motion import sm
def restore(base):
 base[:3,:61]=0  # isolated strip at the top-left canvas border
 p=base[2560:3180,750:1370]
 a=p[:,:,3];rgb=p[:,:,:3].copy();y,x=np.mgrid[2560:3180,750:1370].astype('f4')
 # Remove the frame only where it intersects opaque material.
 mask=((abs(x-847)<4)&(y>=2599))|((abs(y-2604)<4)&(x>844))
 mask|=(abs(x-904)<5)&(y>=2630)&(y<=2676)
 mask|=(y>=2627)&(y<2658)&(x>904)&(x<1235)&(np.min(rgb,axis=2)>224)
 mask=cv.dilate(mask.astype('uint8'),np.ones((3,3),'uint8'))
 pos=(a<40).astype('uint8')
 _,labels=cv.distanceTransformWithLabels(pos,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
 filled=rgb[pos==0][labels-1]
 healed=cv.inpaint(filled,mask,4,cv.INPAINT_NS)
 p[mask>0,:3]=healed[mask>0]
 # Interpolate folds through the thin horizontal border
 for j in range(2599,2610):
  i=j-2560;t=(j-2598)/12
  p[i,94:,:3]=np.rint((1-t)*p[38,94:,:3]+t*p[50,94:,:3])
 # Locally register the opposite leg. Use separate inside and outside guides
 # through the bend at the ankle. No change to this shoe's footprint.
 ys=[2640,2670,2700,2800,2900,2960,3000,3030,3050,3080,3100,3140,3180]
 ip=lambda vals: np.float32(np.interp(y,ys,vals))
 L=ip([802,804,807,813,814,808,791,785,779,774,769,759,763])
 R=ip([929,927,930,928,934,941,945,946,945,941,939,926,915])
 q=np.clip((x-L)/(R-L),0,1)
 inside=ip([662,662,665,654,647,651,657,660,660,666,671,677,670])
 outside=ip([539,536,537,535,527,516,506,502,498,497,496,504,518])
 Y=y-6*sm(2800,2990,y)
 X=inside-4+(outside-inside+6)*q
 # Re-project source a few pixels inside the original silhouette.
 alt=cv.remap(base[:,:,:3],np.float32(np.clip(X,outside+12,inside-14)),np.float32(Y),cv.INTER_CUBIC)
 gain=(.97-.12*q)*sm(2690,2850,y)+(.99-.1*q)*sm(2850,2690,y)
 # Keep the right shoe in the character's shadow.
 gain*=1.-.16*sm(2960,3010,y)
 gain+=.18*sm(3030,3071,y)*sm(3122,3089,y)*sm(.85,.35,q)
 w=sm(2670,2810,y)*sm(3165,3124,y)*sm(761,796,x)*sm(985,955,x)
 p[:,:,:3]=np.clip(np.rint(p[:,:,:3]*(1-w[:,:,None])+alt*(w*gain)[:,:,None]),0,255)
 m=(x>=823)&(x<913)&(y>2654)&(y<2961)
 a[m]=255
 m=(x>=905)&(x<1005)&(y>2848)&(y<3095)
 a[m]=np.rint(255*np.clip(R[m]+1.38-x[m],0,1))
 # Remove only detached text fragments and dust around the repair.
 n,labels,stats,_=cv.connectedComponentsWithStats(np.uint8(a>6))
 a[stats[labels,4]<125]=0
