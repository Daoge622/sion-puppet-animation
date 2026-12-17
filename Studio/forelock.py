"""Screen-left temple over a supported sleeve. Alpha belongs to hair_side_R.
Never give the rear-hair filler authority over pixels of a sleeve."""
from sion_layers import *
def sleeve_edge(a):
 # The segmented sleeve has a green key spill even at full opacity.
 # Transfer adjacent ink into the first fraction of a pixel, then AA.
 if not a[-1,:,3].any():a[-1]=a[-2]
 c=a[:,:,:3].astype('f4')
 alpha=a[:,:,3];boundary=cv.erode(alpha,np.ones((5,5),'uint8'))<160
 spill=boundary&(c[:,:,1]-c[:,:,2]>7)&(c[:,:,0]-c[:,:,1]<29)
 d=sm(7,20,c[:,:,1]-c[:,:,2])*spill
 ink=np.stack([np.clip(c[:,:,0]+16,112,177),np.clip(c[:,:,1]*.77,63,117),np.clip(c[:,:,1]*.75+5,66,127)],axis=2)
 a[:,:,:3]=np.rint(c*(1-d[:,:,None])+ink*d[:,:,None])
 a[:,:,3]=cv.GaussianBlur(alpha,(0,0),.52)
 return a
def left_locks(S,b,idx,action,label):
 y,x=grid(S); src=S.base.copy()
 arm=sleeve_edge(part(S,b));hair=part(S,idx)
 raised=S.key=='39'
 # inner fence runs through the clear channel between the thick temple and
 # the two stationary filaments over the blouse. Keep the wrist out of this layer.
 def curve(ys,xs):return np.interp(y,ys,xs)
 if raised:
  fence=curve([250,335,374,393,420,435,463,490,515,535,555,575,595,610,640],
   [544,534,525,519,507,503,501,501,506,511,520,535,544,551,559])
  join=curve([300,379,435,475,509,538,560,574,595,620,639],
   [487,471,467,461,460,458,457,462,462,451,443])
 else:
  fence=curve([225,345,366,389,408,436,481,533,557,580,603,620,640],
   [517,501,492,487,486,486,486,487,491,501,511,516,525])
  join=curve([280,370,400,440,480,510,530,543,555,573,587,610,639],
   [472,470,462,449,444,452,460,464,462,466,465,462,456])
 m=hair[:,:,3].astype('f4')/255
 # Fine tips have a tail only a fraction of a pixel wide.
 if not raised:
  center=curve([548,571,590,610,625,640],[475,481,490,499,509,516])
  ink=sm(181,75,src[:,:,1].astype('f4'))
  m=np.maximum(m,sm(3.4,1.1,abs(x-center))*ink*sm(574,591,y))
 # Outside of the arm, keep the original continuous rear fan, including
 # the threads crossing in front of it. Inside, use the isolated distance matte.
 ext=sm(1.,-.2,x-join)
 gate=sm(1.,-1.,x-fence)
 # Preserve subpixel coverage at the tapered ink. At a cut on pale skin
 # use the strand color, not antialiased pink from the neighbouring sleeve.
 m=sm(.0,.98,m)*gate
 core=(m>.79)&(src[:,:,3]>170)
 nearest=cv.distanceTransformWithLabels(np.uint8(~core),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1]
 donor=src[core,:3][nearest-1]
 w=sm(222,301,y)
 if raised:
  # The white sliver at the elbow belongs to the underdrawing between
  # two locks. It terminates in the reveal and cannot move on its own.
  notch=sm(549,553,y)*sm(2,-1,x-curve([530,559,587,617,640],[450,455,461,459,450]))*sm(442,451,x)
  ext*=1-notch
 take=np.maximum(m,ext)
 band=sm(0,.8,1-ext)*sm(315,367,y)
 newm=cv.GaussianBlur(take,(0,0),.58)
 take=take*(1-band)+newm*band
 plate=src.copy()
 mixcol=band*sm(1,.1,take)*sm(.01,.21,take)
 plate[:,:,:3]=np.rint(src[:,:,:3]*(1-mixcol[:,:,None])+donor*mixcol[:,:,None])
 plate[:,:,3]=np.rint(src[:,:,3]*take*sm(0,.56,w))
 # Use the clean sleeve for newly visible pixels, retain original values away from the lock.
 near=cv.GaussianBlur(cv.dilate(m,np.ones((5,5),'uint8')),(0,0),1.45)
 fill=np.maximum(sm(4,-1,x-join),sm(.035,.73,near))*sm(.35,1,w)
 if raised:
  fill=np.maximum(fill,sm(519,548,y)*sm(507,485,x))
  # Remove only the hidden split beside the stationary upper arm.
  plate[545:640,442:474,3]=np.rint(plate[545:640,442:474,3]*sm(0,.65,m[545:640,442:474]+sm(553,548,y[545:640,442:474])))
 # Keep alpha from the arm itself and clean neighboring matte color.
 solid=arm[:,:,3]>242
 ids=cv.distanceTransformWithLabels(np.uint8(~solid),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1]
 rgb=arm[solid,:3][ids-1]
 rim=sm(255,130,arm[:,:,3].astype('f4'))[:,:,None]
 arm[:,:,:3]=np.rint(arm[:,:,:3]*(1-rim)+rgb*rim)
 mixer(S.base,arm,fill)
 S.parts.append((label,plate,pixels(action),edge(0,0,0,148)))
