from sidewind import *
step=2
edge=(0,0,0,61)
@pixels
def common(F):parent(F,(637,339),3.3)
@pixels
def main(F):
 F.move(F.oval(606,581,29,95),('silk',-3.3,.6))
 F.move(F.oval(672,581,23,93,1),('silk',-1.9,.23))
def prepare(S):
 pair(S,(-.1,-.17))
 rear(S,0,2,guide([(165,744),(329,776),(425,801),(538,801),(640,813)]),200,299,bank(1,(735,224),(1005,636),.86),'backlight',(0,0,208,184))
 def left(F):
  F.bend(F.Y(203,311),(508,202),(466,636),('wind',11.7,1.14),('trail',-6.9,2.63),rot=.8)
  F.move(F.X(517,388)*F.Y(242,593),('tip',-21,-6),('bow',-10,-5))
  F.move(F.oval(423,448,61,140,19),('back',-9,2))
 from forelock import left_locks
 left_locks(S,2,13,left,'temple')
 # The temple mask crosses the left lid tile. Make direct frame access
 # identical to a frame after reopening the eyes, including at the seam.
 for lid in S.eyes:
  x,y,w,h=lid.box
  S.base[y:y+h,x:x+w]=lid.orig
