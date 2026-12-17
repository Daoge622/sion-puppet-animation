# Closed eyes, gentle breathing. The hand rests on the second head.
edge=(0,112,0,81)
def common(F):
 O=F.oval
 from support import torso
 torso(F,(521,335),278,399,2.65,1.3,.87)
 contact=O(489,579,231,151,7,core=.72)
 F.move(contact,('partner',.42,1.12))
 F.turn(contact,(438,568),('partner',.23))
def main(F):
 O,X,Y=F.oval,F.X,F.Y
 # Rear tips rise clear of the epaulette. Shoulder edge gets only the parent sway.
 u=F.zone([(674,-10),(706,115),(773,267),(847,340),(951,421),(1040,391),(1050,40)],64)
 u*=Y(408,303)
 F.bend(u,(722,75),(973,380),('wind',-12,1.18),('trail',-8.7,3.1),rot=.65)
 F.move(u*X(764,977),('bow',-10,23),('tip',-9,-23))
 F.move(X(399,353)*O(365,409,50,122,7),('back',-11,1),('trail',6,0))
 F.move(O(280,238,82,101,-11),('tip',-12,-5),('trail',7,2))
 F.move(O(486,120,154,117,-25),('bow',3,-2))
 # Tiny variation of the closed smile
 F.move(O(590,173,67,32,-21),('smile',0,-1.7))
 F.move(O(443,245,62,31,-28),('smile',1,-1.3))
def prepare(S):
 from plates import attach,sm
 S.lip=(555,291,22,-.43)
 def left(F):
  g=F.Y(366,434)
  F.bend(g,(299,342),(287,560),(('wind',4),24,1.18),('late',-17.2,3.1),rot=.64)
  F.move(F.Y(340,464)*F.X(288,121),('tip',-16,-61),('bow',-8,-22),('trail',-2,19))
  F.move(g*F.Y(418,578),('trail',-15,-9))
 def right(F):
  F.bend(F.Y(235,318),(680,231),(699,489),(('back',-3),17.5,1.15),('trail',-14,2.5),rot=.8)
  F.move(F.Y(300,475),('late',-9,2))
 attach(S,'left tassel',[4],[2,6],[(80,305),(370,305),(390,618),(80,618)],left,fade=lambda x,y:sm(342,369,y))
 attach(S,'collar lock',[4],[1,2,6,7],[(585,177),(785,177),(787,536),(586,536)],right,fade=lambda x,y:sm(214,250,y))

 # Keep original exterior antialiasing and the painted hand contour.
 from puppet import read
 import numpy as np
 orig=read(S.path/'original.png')
 y,x=np.ogrid[:1280,:2048]
 a=S.parts[0][1]
 free=(x<660)&(y>740)&(y<np.interp(x,[370,430,500,580,625,660],[1182,1160,1110,1044,988,975])-7)
 flat=read(S.path/'part_002.png')
 hold=(x<np.interp(y,[740,900,966,1015,1112,1214],[677,667,672,684,702,525]))&(y>746)&(y<1214)&(x+y<1807)
 hold=(x<np.interp(y,[735,900,966,1015,1112,1214],[667,674,681,697,720,720]))&(y>=737)&(y<1240)&(x+y<1805)
 w=sm(1238,1164,y)*sm(1809,1778,x+y)*hold
 S.base[:]=np.rint(S.base*(1-w[:,:,None])+flat*w[:,:,None])
 S.base[hold&(y<1030)]=flat[hold&(y<1030)]
 front=free&(x<565)&(flat[:,:,3]<5)&(y<np.interp(x,[200,400,456,565],[1150,1078,1085,989]))
 a[front]=orig[front]
 a[(y>718)&(y<796)&(x<605)]=orig[(y>718)&(y<796)&(x<605)]
 # Preserve the pointed lock running down to the elbow.
 a[(x<450)&(y>1040)]=read(S.path/'part_004.png')[(x<450)&(y>1040)]
 # Restore the foreground wrist exactly under the departing tip
 wrist=(x>560)&(x<753)&(y>1045)&(x+y>1810)
 S.base[wrist]=orig[wrist]
 # Flatten the two fine shadow remnants painted on the uniform beneath the lock.
 import cv2 as cv
 region=(x>1230)&(x<1545)&(y>550)&(y<1003)
 old=read(S.path/'part_004.png')[:,:,3]
 small=cv.morphologyEx(old,cv.MORPH_OPEN,np.ones((13,13),'uint8'))
 ghost=(cv.subtract(old,small)>15)&region
 mask=cv.dilate(ghost.astype('uint8')*255,np.ones((3,3),'uint8'))
 S.base[:,:,:3]=cv.inpaint(S.base[:,:,:3],mask,4,cv.INPAINT_NS)
