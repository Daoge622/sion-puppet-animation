"""Use exposed paint where possible. Fences, spine coordinates, pivot and support in source pixels."""
from native import *
from support import torso
def front(S,head,under,start,full,act,margin,label='over shoulder',restrict=None):
 y,x=grid(S);src=S.base.copy();bg=part(S,under)
 h=part(S,head);sel=sm(start,full,y)
 if restrict is not None:sel*=restrict(x,y)
 # Where the silhouette is already transparent, recover the fine line from the source alone.
 clear=cv.dilate(bg[:,:,3],np.ones((9,9),'uint8'))<3
 m=h[:,:,3].astype('f4')/255
 inside=(src[:,:,3]>0)&(bg[:,:,3]>85)
 fall=cv.GaussianBlur(m,(0,0),.7)
 cut=np.where(clear,1,sm(.06,.91,fall))
 patch=src.copy()
 patch[:,:,3]=np.rint(src[:,:,3]*cut*sm(.0,.42,sel))
 # fill only the pixels hidden by moving hair
 rad=17 if S.key=='45' else 7
 surround=cv.GaussianBlur(cv.dilate(m,np.ones((rad,rad),'uint8')),(0,0),2.)
 mix=sm(.35,1.,sel)*np.where(clear,1,sm(.02,.85,surround))
 if S.key=='45':
  # Shade underneath the sweep. Keep the collar behind the bow.
  shade=sm(40,156,x)*sm(370,483,y)
  bg[:,:,:3]=np.rint(bg[:,:,:3]*(1-.32*shade[:,:,None]))
  mix=np.where(clear,sel,sm(382,421,y)*sm(53,110,x)*sm(.03,.98,surround))
  mix=np.maximum(mix,sm(417,475,y)*sm(417,474,x)*sm(.03,.92,surround))
  # Cool occlusion shadow only beneath the trailing strands
  bg[:,:,:3]=np.rint(bg[:,:,:3]*(1.-.32*(sm(322,419,x)*sm(378,435,y))[:,:,None]))
  mix=np.maximum(mix,sm(105,156,x)*sm(331,386,y)*sm(305,266,x)*sm(.05,.85,surround))
 if S.key=='34':
  # Maintain the fine curved strand in the red reflected light.
  glow=sm(397,537,y)*sm(755,808,x)*sm(971,920,x)
  mix=np.maximum(mix,.38*glow)
  bg[:,:,:3]=np.rint(bg[:,:,:3]*(1-.11*glow[:,:,None]))
 mixer(S.base,bg,mix)
 S.parts.append((label,patch,pixels(act),edge(*margin)))
