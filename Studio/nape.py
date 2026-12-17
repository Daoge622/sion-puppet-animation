"""Two rear views. Positions are measured separately in the two paintings."""
from native import *
def short_hair(S,warm):
 y,x=grid(S)
 art=S.base.copy()
 hair=part(S,1 if warm else 0)
 temple=634 if warm else 819
 level=70 if warm else 82
 # Free space between cheek and temple. Leave the upper edge shared.
 reach=204 if warm else 165
 fore=art.copy()
 m=(x<temple)&(y<reach)
 m&=(x<temple-69)|(y>level-16)
 fore[~m]=0
 fore[:,:,3]=np.rint(fore[:,:,3]*np.maximum(sm(level-14,level-6,y),sm(temple-68,temple-73,x)))
 S.base[m&((x<temple-69)|(y>level-4))]=0
 def foretip(F):
  X,Y,O=F.X,F.Y,F.oval
  p=temple;lift=Y(level,level+35)
  F.bend(lift,(p-20,level),(p-8,reach),('back',17 if warm else 19,1.18),('tip',13.1,2.66),rot=.81)
  F.move(Y(level,reach),('bow',-11,2.6),('trail',-6,1))
  F.turn(X(p-51,p-98)*Y(127,79),(p-71,0),('wind',13.5),('tip',6.4))
  F.move(X(p-72,p-116)*Y(2,52)*Y(139,63),('late',-5,2))
 S.parts.append(('loose fringe',fore,pixels(foretip),S.edge))
 # The printed jaw also carries baked-in hair. For the short section passing
 # over skin use its matte plus a narrow band of dark ink, with a clean reveal.
 tip,top=(719,106) if warm else (881,82)
 end=236 if warm else 195
 zone=sm(top,top+32,y)*sm(end+10,end,y)*sm(tip-54,tip-38,x)*sm(tip+11,tip+6,x)
 a=hair[:,:,3].astype('f4')/255
 tone=art[:,:,1].astype('f4')
 extra=cv.dilate(a,np.ones((7,7),'uint8'))*sm(235,160 if warm else 110,tone)
 alpha=np.maximum(a,extra)
 side=art.copy()
 side[:,:,3]=np.rint(art[:,:,3]*alpha*zone)
 # The real cheek is nearly white behind the dangling fork. Remove dark
 # traces baked into its donor right out to the painted hair shadow.
 w=sm(tip-53,tip-42,x)*sm(tip+10,tip+3,x)*sm(top+22,top+43,y)*sm(end+6,end-3,y)
 jaw=np.interp(y,[105,120,140,165,187,210,232],[658,662,669,676,682,697,710]) if warm else np.interp(y,[90,120,146,164,180,196],[832,837,843,852,862,874])
 w*=sm(jaw-7,jaw-1,x)
 w*=np.maximum(sm(123,147,y) if warm else sm(107,129,y),sm(tip-11,tip-22,x))
 k=S.base.copy()
 shade=sm(tip-31,tip+8,x)
 shade*=sm(end+11,end-43,y)*.55+.45
 k[:,:,:3]=np.rint(np.array([255,255,255] if warm else [255,246,240])-shade[:,:,None]*([0,9,17] if warm else [0,8,11]))
 mixer(S.base,k,w)
 extra=sm(249 if warm else 233,178 if warm else 90,tone)*w*sm(3,6,cv.distanceTransform(np.uint8(art[:,:,3]>239),cv.DIST_L2,5))
 fg=np.maximum(alpha*zone,extra)
 side[:,:,3]=np.rint(art[:,:,3]*fg)
 def sideburn(F):
  X,Y,O=F.X,F.Y,F.oval
  F.bend(Y(top+34,top+68),(tip-22,top+30),(tip-3,end),('wind',13.2,1.1),('late',-7.4,2.63))
  F.move(Y(top+49,end),('bow',-6.8,1),('tip',-6.7,1))
 S.parts.append(('temple on cheek',side,pixels(sideburn),free))
 if warm:
  # Taper the points that pass over the collar at the back of the neck.
  plate=part(S,3)
  mask=sm(260,291,y)*sm(944,960,x)
  ext=cv.dilate(a,np.ones((5,5),'uint8'))*sm(74,38,tone)
  a=np.maximum(a,ext*sm(329,320,y))
  lock=art.copy()
  lock[:,:,3]=np.rint(a*mask*255)
  use=(cv.dilate(a,np.ones((5,5),'uint8'))>.03)
  plate[:,:,:3]=np.minimum(255,np.rint(plate[:,:,:3]*[1.14,1.06,1.05]))
  mixer(S.base,plate,sm(303,328,y)*sm(948,972,x)*cv.GaussianBlur(use.astype('f4'),(0,0),4.1)*sm(175,245,plate[:,:,3].astype('f4')))
  def ends(F):
   X,Y,O=F.X,F.Y,F.oval
   F.bend(Y(303,331),(964,278),(997,356),('back',11,1.19),('tip',7,2.81))
   F.move(Y(298,356),('trail',-5,-1.5))
  S.parts.append(('on the collar',lock,pixels(ends),edge(0,0,45,0)))

