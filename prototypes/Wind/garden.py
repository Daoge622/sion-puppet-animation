import numpy as np,cv2 as cv
def garden():
 rng=np.random.default_rng(917)
 U=rng.uniform
 H,W=1280,2048
 Y,X=np.mgrid[:H,:W].astype('f')/2
 def noise(w,h):
  return cv.resize(rng.normal(size=(h,w)).astype('f'),(W,H),interpolation=cv.INTER_CUBIC)
 def blend(a,b,w):
  return a+(np.float32(b)-a)*np.clip(w,0,1)[:,:,None]
 col=blend(np.float32([68,96,145]),[210,173,191],Y/350)
 col=blend(col,[255,210,173],(Y-237)/166)
 haze=noise(7,12)+.59*noise(14,24)+.32*noise(28,48)+.15*noise(56,96)+.08*noise(112,192)
 col=blend(col,[255,216,202],.31*np.clip(haze+.3,0,1))
 col=blend(col,[255,245,209],.96*np.exp(-((X-287)/197)**2-((Y-297)/160)**2))
 for i in range(3):
  y0=385+45*i+33*noise(7,1)+9*noise(23,1)+4*noise(110,1)
  col=blend(col,[[172,143,173],[121,108,151],[64,74,117]][i],(Y-y0)/15)
 # horizon lights
 for i in range(220):
  x=U(0,W);y=U(890,H)
  r=int(U(3,15))
  cv.circle(col,(int(x),int(y)),r,(255,224,178) if U()<.68 else (179,218,251),-1)
 col=cv.GaussianBlur(col,(0,0),9)
 # clusters of unfocused foliage
 for i in range(2):
  branch=np.zeros((H,W,4),'f')
  def grow(x,y,angle,length,n):
   ax=x+length*np.cos(angle);ay=y+length*np.sin(angle)
   cv.line(branch,(int(x),int(y)),(int(ax),int(ay)),(53,52,83,1),int(1+length*.066))
   if n:
    for d in [-.47,.02,.56]:grow(ax,ay,angle+d+U(-.25,.25),length*U(.55,.8),n-1)
   else:
    for j in range(16):
     cx=ax+rng.normal()*52;cy=ay+rng.normal()*46
     k=U()
     cv.ellipse(branch,(int(cx),int(cy)),(int(U(11,42)),int(U(6,21))),U(0,180),0,360,(50+62*k,53+45*k,89+40*k,1),-1)
  if i==0:
   grow(-70,95,-.23,275,3);grow(2050,530,-2.27,210,3)
  else:
   grow(-140,600,-1.,254,3);grow(2200,840,-1.94,278,3)
  branch=cv.GaussianBlur(branch,(0,0),13+i*8)
  opacity=.74+.14*i
  col=col*(1-branch[:,:,3:]*opacity)+branch[:,:,:3]*opacity
 # bloom and scattered circles of confusion
 col+=np.exp(-((X-252)/185)**2-((Y-266)/138)**2)[:,:,None]*np.array([63,42,16])
 b=np.zeros_like(col)
 for i in range(135):
  x=U(-10,1024); y=U(0,640)
  if 170<x<918 and y<446:continue
  r=int(U(5,37));power=U(10,52)
  cv.circle(b,(int(x*2),int(y*2)),r,(power,.94*power,.82*power),-1)
 col+=cv.GaussianBlur(b,(0,0),4)
 return np.uint8(np.clip(col,0,255))

