from sion_layers import *
from painted_lids import pair
def rear(S,hair,under,gate,start,full,act,name,margin=(0,0,120,156)):
 y,x=grid(S)
 # Use the supplied paint beneath the sleeve within a few pixels of the contact.
 a=part(S,hair);b=part(S,under)
 if S.key in ('36','37','39'):
  from forelock import sleeve_edge
  b=sleeve_edge(b)
 ref=S.base.copy()
 m=gate(x,y)
 body=b[:,:,3].astype('f4')/255
 clear=1-cv.dilate(body,np.ones((7,7),'uint8'))
 u=sm(.08,.96,cv.GaussianBlur(clear,(0,0),1.65))
 if S.key in ('36','37'):
  # Inner shadow is continuous under the sleeve, including the hidden part
  # uncovered on the outward swing. Only extrapolate in the occluded area.
  q=sm(649,800,x-.15*(y-456))
  col=np.array([62,43,54])+(np.array([93,70,70])-[62,43,54])*q[:,:,None]
  col*=1+(.085*np.cos((x-.15*y)/6)+.10*sm(522,333,y))[:,:,None]
  hidden=a.copy();hidden[:,:,:3]=np.rint(col);hidden[:,:,3]=255
  mixer(a,hidden,sm(264,351,y)*sm(824,763,x))
  u*=1-sm(285,375,y)*sm(798,747,x)
 if S.key=='39':
  # Extend brown-violet hair underneath the hand, fading to the silver rim.
  dark=sm(869,803,x-.23*(y-450))*sm(288,443,y)
  a[:,:,:3]=np.rint(a[:,:,:3]*(1.-.39*dark[:,:,None]))
  u*=1-sm(820,789,x-.11*(y-451))*sm(349,464,y)
 if S.key=='33':
  # The donor has a bright cut-in at the cloak. Continue the violet backlight here.
  m1=sm(246,306,x)*sm(415,488,y)
  c=np.array([79,67,81])+(np.array([44,37,53])-[79,67,81])*sm(266,382,x)[:,:,None]
  a[:,:,:3]=np.rint(a[:,:,:3]*(1-m1[:,:,None])+c*m1[:,:,None])
  u*=1-sm(247,318,x)*sm(399,475,y)
 mixer(a,ref,u)
 a[:,:,3]=np.rint(a[:,:,3]*sm(-80,-23,m)*sm(start-34,start+2,y))
 mix=sm(-.1,6,m)*sm(start,full,y)
 # The opaque body stays in the source with its own ink.
 mixer(S.base,b,mix*sm(.998,.71,body))
 S.rear.append((name,a,pixels(act),edge(*margin)))
def bank(side,root,end,gain=1.,cutoff=0):
 def act(F):
  x,y=root;u,v=end
  w=F.Y(y,y+.32*(v-y))
  # A broad primary bend and a delayed, narrower hook toward the free edge.
  F.bend(w,root,end,('wind' if side<0 else 'back',side*-16.6*gain,1.08),('trail' if side<0 else 'late',side*9.4*gain,2.57),rot=.81)
  w=F.Y(y+.17*(v-y),v)
  L=(v-y)*gain
  F.move(w,('tip',side*.039*L,-.017*L),('back' if side<0 else 'wind',side*.03*L,-.019*L))
  F.move(w*F.X(u-side*93,u+side*41),('bow',side*.036*L,-.023*L),('late' if side<0 else 'trail',side*.022*L,.018*L))
 return act
def guide(pts,right=True):
 def fx(x,y):return (x-np.interp(y,*zip(*pts)))*(1 if right else -1)
 return fx
def pink(S,h,b,slopes):
 pair(S,slopes)
 rear(S,h,b,guide([(210,717),(362,748),(408,730),(520,736),(582,693),(640,674)]),206,277,bank(1,(735,194),(916,641),.91 if S.key=='36' else .99),'long veil',(0,0,225,182))
 # Left temple hangs over a sleeve. Use the original edge where the hair is free.
 def lock(F):
  a=F.Y(266,545)
  F.bend(F.Y(265,341),(487,182),(447,606),('wind',12.5,1.17),('trail',-8.4,2.76),rot=.84)
  F.move(a*F.X(487,384),('tip',-18,-4),('bow',-6,-8))
 from joined_temple import arrange
 arrange(S,b,14 if S.key=='36' else 13,lock)
def parent(F,neck,breath=3.7):
 torso(F,neck,neck[1]-150,neck[1]+33,breath,2.33,1.39,1.51)
 x,y=neck
 F.move(F.oval(x-48,y-198,94,96,12),('wind',2.4,-1.2))
 F.move(F.oval(x+68,y-223,82,98,-20),('tip',1.8,.73))
