"""Portrait locks behind the supporting shoulder. Distances in half pixels.
Keep the extended strand moving across the crop instead of pinning its cut."""
import numpy as np,cv2 as cv
from motion import sm
from ribbon import curve,lift
# Landmarks from the boundary of the sleeve and the true gap of each flyaway.
sleeve=[
 [(418,710),(440,781),(455,822),(462,839),(469,858.5),(476,873),(483,883.5),(490,892),(497,898),(504,902.5),(511,907.5),(518,911),(525,914.5),(532,917.5),(539,920),(553,925),(567,929),(581,933),(595,936.5),(609,940),(620,943),(630,947),(640,950.5)],
 [(418,701),(440,775),(455,817),(462,834),(469,854),(476,870.5),(483,882),(490,890.5),(497,897),(504,902.5),(511,907),(518,910.5),(525,914),(532,917),(539,919.5),(553,924),(567,928.5),(581,932.5),(595,936),(609,939),(623,944),(640,950)],
 [(346,727),(376,795.5),(383,808),(390,820.5),(397,833.5),(404,847),(411,859.5),(418,871.5),(425,882.5),(432,891),(439,895.5),(446,901),(453,903.5),(467,909),(481,914.5),(495,918.5),(509,922),(523,925),(537,927.5),(551,929.5),(565,931),(579,932),(593,934),(609,935.5),(623,937),(635,937.7),(640,938.1)]]
# y, outside of the large fan, inside of the loose lock
fork=[
 [(226,876,870),(272,893,881),(320,914,897),(360,928,914),(400,945,936.3),(430,958,952.5),(460,971,968.7),(480,980,980.6),(500,988.5,993),(520,998,1006.7),(540,1008.5,1020.7),(565,1023,1038)],
 [(226,876,870),(272,893,881),(320,914,897),(360,928,911),(400,945,932),(430,957,950),(460,970,967),(480,980,978.4),(500,988.3,990.6),(520,997,1003),(540,1007,1018),(568,1023,1040)],
 [(217,862,852),(260,877,863),(300,891,876),(330,898,887),(360,907,903),(380,913.5,915),(400,920.4,925.2),(420,928.5,938.1),(440,936.4,952.3),(460,945.3,968.3),(480,953.8,985.2),(500,963,1003.6),(520,972.3,1023),(555,987.8,1059),(590,1004,1094),(630,1023,1137)]]
def extra(art,slope,right,low=639.1):
 # Continue ink along its last tangent beyond both crop lines.
 y,x=(np.mgrid[300:1500,1360:2352].astype('f4')+.5)/2
 z=np.maximum(np.maximum(y-low,(x-right)/slope),0)
 plate=np.zeros((1500,2352,4),'uint8')
 plate[300:,1360:]=cv.remap(art,(x-z*slope)*2-.5,(y-z)*2-.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 return plate
def bind(S):
 i=['09','10','14'].index(S.key)
 up=i==2
 # Full-resolution RGB in the visible region. Only extrapolate underneath the sleeve.
 y,x=(np.mgrid[300:1280,1360:2048].astype('f4')+.5)/2
 orig=S.base[300:,1360:]
 src=orig.copy()
 shoulder=curve(y,sleeve[i])
 border=curve(y,fork[i])
 separation=curve(y,fork[i],2)
 # Shoulder passes in front of both hair plates.
 inner=curve(y,[(151,800),(237,815),(315,808),(378,798),(454,783),(640,721)] if up else [(151,822),(233,833),(305,829),(373,823),(450,815),(640,763)])
 delta=x-shoulder
 inset=sm(-.3,1.05,delta)*sm(-.8,1.0,x-inner)*sm(165,224,y)
 # Use the sleeve matte as a guide on the flatter crest.
 matte=S.alpha(2)[300:,1360:].astype('f4')/255.
 ramp=sm(383 if up else 451,404 if up else 460,y)*sm(5.5,1,abs(delta))
 inset=inset*(1-ramp)+(1-matte)*ramp*sm(-.8,1.,x-inner)
 orig[:,:,3]=np.rint(orig[:,:,3]*(1-inset))
 # Opaque extensions behind the contact. Do not drag the outlines when revealing.
 opaque=(x<inner+4)|(delta<3)
 # Continue ink down the hidden shoulder by carrying UVs along the grain.
 H,W=x.shape
 px=np.tile(np.arange(W,dtype='f4'),(H,1));py=np.tile(np.arange(H,dtype='f4')[:,None],(1,W))
 continuation=src[:,:,:3].astype('f4')
 for r in range(320 if up else 478,H):
  t=y[r,0]
  stop=max(5.5,11.-.23*(t-(415 if up else 463)))
  limit=max(0,min(W-2,int((shoulder[r,0]-680+stop)*2)))
  if limit<1:continue
  u=px[r,:limit]
  angle=np.interp(x[r,:limit],[720,790,829,858,890,929,980] if up else [716,820,846,865,893,930,980],
     [.01,.08,.16,.21,.30,.35,.44] if up else [0,-.015,.035,.09,.17,.31,.43])
  pos=np.maximum(u-angle,0)
  j=np.int32(pos);b=pos-j
  continuation[r,:limit]=continuation[r-1,j]*(1-b[:,None])+continuation[r-1,j+1]*b[:,None]
  for q in [px,py]:q[r,:limit]=q[r-1,j]*(1-b)+q[r-1,j+1]*b
 aux=cv.remap(src[:,:,:3],px,py,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 # At grazing contact interpolating the UVs could cross the hidden
 # sleeve. Use propagated colours along this last segment instead.
 blend=sm(475 if up else 500,517 if up else 547,y)[:,:,None]
 aux[:]=np.rint(blend*continuation+(1-blend)*aux)
 # Keep the bright line on the front curl alone.
 inner_hair=sm(820 if up else 842,794 if up else 820,x)
 shield=sm(348 if up else 422,392 if up else 456,y)*inner_hair
 innercol=cv.remap(src[:,:,:3],np.full_like(px,2*(818 if up else 834)-1360),np.minimum(py,426 if up else 553),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 aux[:]=np.rint(aux*(1-shield[:,:,None])+innercol*shield[:,:,None])
 bg=src.copy()
 weight=sm(6.8,1.45,delta)
 bg[:,:,:3]=np.rint(src[:,:,:3]*(1-weight[:,:,None])+aux*weight[:,:,None])
 bg[:,:,3]=np.where(opaque,255,src[:,:,3])
 if up:
  # Continue the cool blue shadow through the last cut row.
  cover=sm(624,637,y)*sm(953,942,x)
  sample=cv.remap(bg[:,:,:3],(x-(y-622)*.24)*2-1360.5,np.full_like(y,944),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  bg[:,:,:3]=np.rint(bg[:,:,:3]*(1-cover[:,:,None])+sample*cover[:,:,None])
 gate=sm(150,164,y)*sm(688,709,x)
 # Reserve a few pixels of overlap under the bright outer stroke at the fork.
 d=border-x
 cover=sm(-.43,.54,d)
 shadow=sm(-1,4,x-separation)*sm(210,260,y)*cover
 sx=np.float32(2*(np.minimum(x,separation-2.2)-680)-.5)
 back=cv.remap(bg[:,:,:3],sx,y*2-300.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 bg[:,:,:3]=np.rint(bg[:,:,:3]*(1-shadow[:,:,None])+back*shadow[:,:,None])
 bg[:,:,3]=np.rint(bg[:,:,3]*gate*cover)
 rim=src.copy()
 rim[:,:,3]=np.rint(rim[:,:,3]*gate*sm(-.34,.52,x-separation)*sm(192,222,y))
 def plate(tile,thin):
  z=np.zeros_like(S.base);z[300:,1360:]=tile
  return extra(z,([.784,.804,1.015] if thin else [.546,.566,.49])[i],1021.25 if i==0 else 1023.1)
 def fan(F):
  # Tangent integration turns the entire line, from the temple down past the sleeve.
  path=[(167,845),(245,862),(366,901),(486,947),(620,1007),(751,1074)]
  if up:path=[(162,826),(258,844),(345,868),(435,894),(544,938),(659,993),(750,1041)]
  g=1.
  lift(F,path,[(('wind',-4),12.3 if i==0 else 10.8,1.13),('trail',6.2,2.73)],g)
  F.move(g*F.Y(222,615),('tip',-7.2,3.6),('late',5,-3.6))
 def border_act(F):
  fan(F)
  path=[(236,871),(308,897),(387,932),(473,984),(547,1042),(680,1163),(750,1232)]
  if up:path=[(242,854),(317,885),(395,929),(477,991),(546,1055),(719,1244)]
  lift(F,path,[(('wind',7),10.4,1.2),('late',-6.4,2.58)])
  # A slim lock detaches slightly earlier than the broader shadow section.
  F.move(F.Y(269,488),('bow',6,-5),('back',-4,1.75))
 S.rear.extend([('rim stream',plate(rim,True),border_act,(0,0,0,0)),('back cascade',plate(bg,False),fan,(0,0,0,0))])
