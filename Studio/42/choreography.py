from cup_pose import *
edge=(70,45,0,58)
step=2
def prepare(S):
 locks(S,True)
 if not S.settings.get("clear_flare",True):return
 # Same drawing, adjacent take. Use the no-cup take for hair color only.
 # Keep the matte, cup, wrist and every part of the face from this shot.
 from puppet import ROOT
 clean=read(ROOT/'43'/'original.png')
 guide=read(ROOT/'43'/'part_000.png')
 y,x=grid(S)
 zone=sm(417,496,y)*sm(208,172,x)
 # Extend boundary paint over the 1px difference in antialiasing.
 def spread(a):
  outside=np.uint8(a[:,:,3]<36)
  _,labels=cv.distanceTransformWithLabels(outside,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
  return a[outside==0,:3][labels-1]
 main=spread(clean);hidden=spread(guide)
 # Use continuous shoulder paint, without the green fringe in the cutout matte.
 orig=read(S.path/'original.png')
 strip=sm(366,435,y)*sm(280,230,x)
 basealpha=S.base[:,:,3]
 a=cv.GaussianBlur(np.roll(basealpha,-2,axis=1).astype('f4'),(0,0),.61)
 a[:,-3:]=0
 basealpha[:]=np.rint(basealpha*(1-strip)+a*strip)
 S.base[:,:,:3]=np.rint(S.base[:,:,:3]*(1-strip[:,:,None])+orig[:,:,:3]*strip[:,:,None])
 for p in (S.base,S.rear[0][1]):
  w=sm(179,199,x)[:,:,None]*sm(455,541,y)[:,:,None]
  col=main*(1-w)+hidden*w
  p[:,:,:3]=np.rint(p[:,:,:3]*(1-zone[:,:,None])+col*zone[:,:,None])
