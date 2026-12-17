"""Two bust views. Preserve the full width of the temple through its fork.
Reconstruct the short continuation of the lower curl under the sleeve only."""
from forelock import sleeve_edge
from native import *

def arrange(S,under,index,act):
 src=S.base.copy()
 bg=sleeve_edge(part(S,under))
 y,x=grid(S)
 def line(*p):
  a,b=zip(*p)
  return np.interp(y[:,:1],a,b).astype('f4')
 h=part(S,index)[:,:,3].astype('f4')/255
 # Handoff above the first moving vertex. Descend through negative space
 # BETWEEN the temple and the fixed hair behind the cheek, never inside a fork.
 split=line((240,517),(256,517),(302,512),(339,507),(362,506),(377,505),(387,506),(400,510),(416,521),(430,514),(470,510),(495,494),(548,497),(600,506),(640,523))
 outer=sm(1,-1,x-split)
 start=sm(247,257,y)
 # At the attachment a single copy of each edge pixel is retained.
 # Slope changes where the outside return emerges from behind the big lock.
 # Preserve all original pixels of the rear lock up to this shoulder.
 X,Y=x-.5,y-.5
 sy=np.interp(X[:1],[358,380,390,398,409,422,429,436,442,448,451,456,470,505],
               [689,633,604,592,578,563,555,546,540,533,529,523,505,475]).astype('f4')
 rear=src.copy()
 # Follow the painted highlight under the front strand, sampling parallel
 # to the flow at the last unobscured part of the curl.
 col=np.clip(X-448,0,80)
 row=Y+col*1.25
 tex=cv.remap(src,np.minimum(448.,X),np.minimum(639.,row),cv.INTER_LINEAR)
 extent=line((502,444),(531,449),(550,457),(567,461),(582,462),(613,459),(640,456))
 d=np.maximum(0.,X-extent)
 # Carry the three lower shadows into the reveal; retain the tangent of
 # the pale upper stripe. Keep the final taper of the underpaint in shade.
 # Carry the diagonal filament through the reveal, and the narrower
 # reflected line under it. Do not reflect either stroke back on itself.
 xr=np.minimum(456.,extent-.4)-.09*d
 yr=Y-.74*d
 sample=cv.remap(src,xr,yr,cv.INTER_LINEAR)[:,:,:3].astype('f4')
 warm=sm(580,622,Y)*sm(0,7,d)
 shade=sm(451,470,X+.12*(Y-624))
 base=np.array([163,137,150])+(np.array([110,83,97])-np.array([163,137,150]))*shade[:,:,None]
 base+=sm(627,572,Y)[:,:,None]*[11,14,12]
 fine=sm(2.6,.25,abs(Y-(567+.85*(X-457))))*sm(493,465,X)
 glow=sm(4,0,abs(X-(469-.14*(Y-565))))*sm(550,584,Y)*sm(661,609,Y)
 base=base-fine[:,:,None]*[39,37,34]+glow[:,:,None]*[14,12,12]
 t=sm(549,571,row)*sm(479,549,Y)
 u=np.maximum(warm,sm(2,13,d))
 lower=sample*(1-u[:,:,None])+base*u[:,:,None]
 blend=tex[:,:,:3]*(1-t[:,:,None])+lower*t[:,:,None]
 shade=sm(0,32,d)
 blend=blend*(1-.26*shade[:,:,None])+np.float32([69,45,62])*shade[:,:,None]*.26
 w=sm(447,452,X)*sm(588,537,Y)+sm(-2,2,X-extent)*sm(537,588,Y)
 rear[:,:,:3]=np.rint(src[:,:,:3]*(1-w[:,:,None])+blend*w[:,:,None])
 alpha=sm(-1.3,.15,Y-sy)
 alpha=np.maximum(alpha,sm(554,570,Y)*sm(449,441,X))
 alpha=np.maximum(alpha,sm(537,541,Y)*sm(446,436,X)*sm(427,417,X))
 rear[:,:,3]=np.rint((src[:,:,3]*(1-w)+255*w)*alpha*sm(514,502,x)*sm(350,369,x))
 # The outer edge of the returning plume is an occluded surface rather than
 # a free contour. Match its tangent to the existing sweep, under the sleeve.
 # Reuse the two visible sides of the highlight across the segment that
 # was occupied by the other curl, in coordinates along the stripe.
 ycrest=np.interp(X[:1],[405,420,428,433,441,448,451],[583,566,557,550,541,533,530]).astype('f4')
 v=Y-ycrest
 left=cv.remap(src,np.full_like(Y,421),v+565,cv.INTER_LINEAR)
 right=cv.remap(src,np.full_like(Y,448),v+533,cv.INTER_LINEAR)
 u=sm(424,446,X)
 patch=left*(1-u[:,:,None])+right*u[:,:,None]
 region=sm(426,431,X)*sm(449,444,X)*sm(36,21,v)
 # The near lock is in front of the stripe and ends with a fine taper.
 # Preserve its ink on the foreground only.
 cut=sm(-.7,1.1,v)
 rear[:,:,:3]=np.rint(rear[:,:,:3]*(1-region[:,:,None])+patch[:,:,:3]*region[:,:,None])
 rear[:,:,3]=np.rint(rear[:,:,3]*(1-region)+255*cut*region)
 # The diagonal stroke leaves the visible area behind the sleeve.
 # Shorten its buried end rather than keeping a crosscut in the highlight.
 sliver=sm(438,444,X)*sm(456,451,X)*sm(8,1,abs(Y-552-.94*(X-444)))
 ref=cv.remap(rear[:,:,:3],X,Y+6,cv.INTER_LINEAR)
 rear[:,:,:3]=np.rint(rear[:,:,:3]*(1-sliver[:,:,None])+ref*sliver[:,:,None])
 def curve(F):
  # Let the returning arc lag behind the front by a fraction of the beat.
  F.bend(1,(470,259),(402,638),('wind',9.6,1.14),('trail',-6.,2.41),rot=.91)
  F.move(F.Y(329,639)*F.X(509,390),('tip',-12,-4),('bow',-5,-6))
 S.rear.append(('return lock',rear,pixels(curve),edge(0,0,0,148)))
 # Restore the sleeve behind both fine tips. Taper with the actual dark ink
 # at the ends. Keep the exposed exterior line from the original image.
 first=line((382,492.5),(392,494),(406,494.5),(419,496),(430,497.9),(437,499.4),(445,501.2),(456,504),(464,506.5),(474,510.5))
 width=np.interp(y[:,:1],[382,394,413,425,436,447,461,475],[5.3,4.45,3.0,2.05,1.55,1.13,.88,.33])
 second=line((360,500),(374,501),(384,503),(391,505),(399,507.5),(406,510.4),(414,515),(420,520))
 w2=np.interp(y[:,:1],[380,390,400,410,419],[2.13,1.51,1.05,.8,.21])
 a=sm(width+.64,width-.66,abs(x-first))*sm(475,468,y)
 c=sm(w2+.58,w2-.54,abs(x-second))*sm(417,406,y)
 pre=sm(1,-1,x-((first-10).clip(485,490)))
 # Where the fork crosses a white fold, include only the outline, with
 # the sub-pixel coverage determined by the colour of the ink.
 k=sm(377,386,y)
 f=np.maximum(a,c)
 # While falling across the arm the wide lock and the two fine tips
 # share a single mesh. The hair cutout is a guide over opaque clothing.
 guard=line((318,486),(381,486),(403,486),(448,484),(510,486),(545,486),(568,488),(588,495),(615,505),(639,524))
 core=h*sm(0,-2,x-guard)
 q=line((556,478),(570,483),(581,487),(592,490),(600,494),(612,501),(626,510),(640,516))
 last=sm(2.4,.61,abs(x-q))*sm(563,584,y)*sm(641,626,y)
 core*=1-sm(534,542,y)*sm(566,556,y)*sm(0,2,x-line((539,435),(547,436),(562,437)))*sm(451,443,x)
 core=np.maximum(core,last*sm(175,73,src[:,:,1].astype('f4')))
 freeedge=line((372,486),(394,486),(414,481),(430,467),(454,448),(481,440),(510,448),(520,452),(544,460))
 exposed=sm(.32,-.5,x-freeedge)*sm(1,-1,Y-sy)*sm(530,519,y)
 lower=np.maximum(exposed,core)
 mat=f*(1-pre)+lower*pre
 mat=outer*(1-k)+mat*k
 mat=np.where(y>478,lower,mat)
 # Keep the tiny gap between the loose hair and the cheek unobstructed.
 plate=src.copy()
 # Fine line antialiasing on the pale blouse. In particular, never keep
 # flesh-colour pixels on either side of the silver strand.
 feather=sm(382,415,y)*sm(479,485,x)+sm(463,523,y)*sm(487,476,x)
 soft=cv.GaussianBlur(mat,(0,0),.54)
 mat=mat+(soft-mat)*np.clip(feather,0,1)
 plate[:,:,3]=np.rint(src[:,:,3]*np.clip(mat*start,0,1))
 alpha=plate[:,:,3]
 n,labels,stats,_=cv.connectedComponentsWithStats(np.uint8(alpha>2))
 alpha[labels!=1+np.argmax(stats[1:,4])]=0
 # Both tips have red or white pixels from the cut-out on their boundary.
 inside=(alpha>198)&(x>430)
 ids=cv.distanceTransformWithLabels(np.uint8(~inside),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1]
 ink=src[inside,:3][ids-1].astype('f4')
 guide=src[:,:,:3].astype('f4')
 soft=sm(245,12,alpha.astype('f4'))*sm(429,463,x)*sm(376,392,y)
 dark=sm(166,200,guide[:,:,1])
 tint=sm(24,60,guide[:,:,0]-guide[:,:,2])
 inner=np.where((np.abs(x-q)<5)[:,:,None]& (y>569)[:,:,None],np.array([101,70,85]),ink)
 c=np.maximum(np.maximum(dark,tint),.18)*soft
 plate[:,:,:3]=np.rint(guide+(inner-guide)*c[:,:,None])
 # The shoulder has to remain under both hair tips for any wind setting.
 mask=sm(0,-1,x-split)
 mask=np.maximum(mask,sm(540,532,x)*sm(387,408,y)*sm(493,474,y))
 mask=np.maximum(mask,sm(508,496,x)*sm(416,470,y)*sm(575,550,y))
 mask=np.maximum(mask,sm(0,-4,x-(q+7))*sm(542,563,y))
 solid=bg[:,:,3]>239
 labels=cv.distanceTransformWithLabels(np.uint8(~solid),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1]
 color=bg[solid,:3][labels-1]
 m=sm(252,128,bg[:,:,3].astype('f4'))[:,:,None]
 bg[:,:,:3]=np.rint(bg[:,:,:3]*(1-m)+color*m)
 mixer(S.base,bg,mask*sm(253,263,y))
 S.parts.append(('silvery lock',plate,pixels(act),edge(0,0,0,148)))
