"""Extract a travelling surface with the supplied foreground and underpainting.
All masks are in native-resolution pixels. The original's perimeter is authoritative.
"""
from native import *
def lift(S,name,donor,under,region,act,edge=None,detail=0,protect=0,extra=0):
 src=S.base
 a=donor[:,:,3].astype('f4')/255
 b=under[:,:,3].astype('f4')/255
 c=src[:,:,3].astype('f4')/255
 # A thin stroke missing from a binary mask can be recovered if it visibly
 # differs from the underlying reconstruction. Restrict that to a narrow band.
 r=np.maximum(a,extra)
 if detail:
  delta=cv.absdiff(src[:,:,:3],under[:,:,:3]).max(2).astype('f4')
  around=cv.dilate(r,np.ones((2*detail+1,)*2,'uint8'))
  r=np.maximum(r,around*sm(6,39,delta)*sm(.94,.997,b))
 # A portion spilling past the painted substrate carries its original opacity.
 safe=cv.dilate(b,np.ones((5,5),'uint8'))
 fill=np.maximum(r,sm(.98,.02,safe))*(1.-protect)
 fill=np.maximum(fill,sm(.96,.04,b)*cv.dilate(a,np.ones((7,7),'uint8'))*(1.-protect))
 fore=src.copy()
 
 # Hair pigment comes from the source on the visible side, the donor
 # on the edge where background has been baked into semitransparent hair.
 k=(1-r)*sm(.06,.95,r)*.92*sm(.8,1.,b)
 fore[:,:,:3]=np.rint(src[:,:,:3]*(1.-k[:,:,None])+donor[:,:,:3]*k[:,:,None])
 fore[:,:,3]=np.rint(255*c*region*fill)
 support=cv.dilate(np.maximum(fill,sm(.97,.01,b)),np.ones((5,5),'uint8'))
 trans=sm(.02,.99,support)*sm(.86,.998,region)*(1.-protect)
 mixer(src,under,trans)
 S.parts.append((name,fore,pixels(act),S.edge if edge is None else edge))
 return fore
def applique(S,name,mask,region,act,edge=None,rad=4):
 # For ribbon tails over the opaque skirt. Continue folds into the reveal.
 src=S.base
 m=mask.astype('f4')/255*region
 fg=src.copy()
 fg[:,:,3]=np.rint(src[:,:,3]*m)
 reveal=(cv.dilate(m,np.ones((5,5),'uint8'))>.06)&(region>.99)
 heal(src,reveal,rad)
 S.parts.append((name,fg,pixels(act),S.edge if edge is None else edge))
 return fg

