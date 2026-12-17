# Blue linen. Hair ties cross near (152,282); keep the stem fixed, diverge below it.
from motion import pulse
edge=(0,55,65,131)
step=3
def common(F):
 F.move(F.X(691,500)*F.Y(490,358),('breath',.23,2.09),('lean',.97,-.18))
 F.turn(F.X(453,341)*F.Y(263,170),(350,234),('turn',.82),('head',-.24))
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 rear=F.zone([(155,116),(216,151),(242,198),(287,255),(232,315),(129,311)],32)
 F.bend(rear,(206,146),(209,298),('back',15,1.17),('tip',9,2.8),rot=.62)
 F.move(O(281,226,68,46,35),('tip',-6,7),('late',5,2))
 F.move(O(386,163,51,79,-28),('trail',6,-10),('back',-4,6))
 F.move(O(283,90,94,63,37),('wind',2,-3))
 F.move(O(404,130,37,32,24),('wind',1,-7),('bow',6,1))
 # The raised wrist is supported by the other arm.
 F.move(O(482,452,40,61),('silk',-5,4))
 cloth=F.matte(3,31)
 F.move(Y(402,616)*X(557,413)*cloth,('hem',-44,-11),('dress',-25,1))
 F.move(Y(361,464)*O(591,530,119,267,-12),('late',-11,3),('puff',-7,-5))
 F.bend(X(586,784)*Y(305,421),(544,353),(1020,513),('dress',-14,1.04),('hem',-9,2.4),rot=.37)
 F.move(O(798,477,179,237,124),('silk',21,-14),('trail',-9,5))
 F.move(Y(327,526)*X(639,907)*cloth,('bow',9,21))
def prepare(S):
 from puppet import read,poly
 import cv2 as cv,numpy as np
 from motion import sm
 # Slide the necktie over a clean plate so that the blouse stays put.
 a=read(S.path/'part_005.png')
 y,x=(np.mgrid[:1280,:2048].astype('f4')+.5)/2
 def tails(F):
  F.bend(F.Y(182,245),(171,169),(157,364),('wind',29,1.19),('late',12,2.4),rot=.56)
  F.turn(F.Y(282,341)*F.X(140,189),(151,281),('tip',-19),('bow',12))
  F.move(F.Y(294,373)*F.X(166,136),('trail',17,-5),('bow',-8,8))
 def silk(F):
  F.bend(F.X(369,414),(362,230),(474,298),('silk',-13,1.1),('hem',-9,2.6),rot=.56)
  F.move(F.X(369,447)*F.Y(259,228),('puff',-2,15),('tip',0,-6))
 loose=a.copy()
 loose[:,:,3]=np.rint(loose[:,:,3]*sm(152,176,y)*sm(258,242,x))
 # The ribbon lies in the clear below the outer cut and crosses a small patch of hair above.
 mask=poly(a,[(54,175),(177,175),(184,228),(179,245),(172,250),(169,282),(202,315),(256,341),(252,405),(63,408)])
 free=(mask>0)
 loose[free]=S.base[free]
 S.base[free]=0
 cross=(a[:,:,3]>32)&(y>177)&(x<221)&(y<267)&~free
 fill=cv.dilate(np.uint8(cross)*255,np.ones((4,4),'uint8'))
 S.base[:,:,:3]=cv.inpaint(S.base[:,:,:3],fill,4,cv.INPAINT_NS)
 S.base[(fill>0)&(x<192)&(x+y>416),3]=0
 clean=read(S.path/'part_000.png')
 halo=(x>179)&(x<216)&(y>195)&(y<266)
 patch=cv.dilate(np.uint8((a[:,:,3]>1)&halo),np.ones((9,9),'uint8'))>0
 patch &= (x>176)&(y>196)
 S.base[patch]=clean[patch]
 loose[halo]=a[halo]
 S.parts.append(('headdress tails',loose,tails,S.edge))
 neck=a.copy()
 neck[:,:,3]=np.rint(a[:,:,3]*sm(365,380,x)*sm(319,312,y)*sm(204,225,y))
 fill=cv.dilate(np.uint8(neck[:,:,3]>28)*255,np.ones((4,4),'uint8'))
 k=sm(378,399,x)*sm(209,226,y)
 patch=cv.inpaint(S.base[:,:,:3],fill,7,cv.INPAINT_NS)
 S.base[:,:,:3]=np.rint(S.base[:,:,:3]*(1-k[:,:,None])+patch*k[:,:,None])
 S.parts.append(('neck silk',neck,silk,S.edge))
 S.eye([(249,171),(263,151),(282,140),(289,150),(295,165),(270,185),(254,179)],[(250,171),(267,153),(288,145)],22,
  ['514775','c3b6cd'],'19173a',rim=1,pupil=(270,163,15,13),span=.76,fringe=[
   ([(244,135),(248,143),(254,166),(260,178),(252,167)],'3d63b4133591'),
   ([(251,130),(263,124),(271,152),(276,168),(271,165),(265,157),(259,153)],'84baf13e67b3'),
   ([(269,125),(274,131),(279,149),(286,158),(280,153)],'598dd9447fc6'),
   ([(274,128),(282,136),(297,161),(288,153)],'26478c516499')])
 S.eye([(315,123),(333,109),(346,113),(346,141),(327,145),(319,136)],[(318,126),(332,116),(344,116)],21,
  ['eee3e1','f7e8e7'],'171b43',outer=1,rim=1.4,pupil=(333,130,10,11),span=.78,fringe=[
   ([(313,101),(320,105),(326,118),(331,130),(319,117)],'4062b67a83b6'),
   ([(328,102),(332,105),(337,123)],'2e48a747629d'),
   ([(332,103),(346,108),(345,128),(340,117)],'244fb7446ab0')])
 from eyelight import silk
 for lid in S.eyes:silk(lid,1.34,1.13,1.23)
 import numpy as np, cv2 as cv
 for j,a in enumerate(S.eyes):
  x,y,w,h=a.box
  yy,xx=(np.mgrid[y:y+h,x:x+w]+.5)*.5
  if j==0:
   strand=np.interp(yy,[134,141,149,157,165],[259,262,265,269,274])
   light=np.exp(-np.square((xx-strand)/1.52))*np.clip((164-yy)/13,0,1)
   a.hair+=light[:,:,None]*[40,48,41]
  a.cover=cv.GaussianBlur(a.cover,(0,0),.59)
  a.hair=cv.GaussianBlur(a.hair,(0,0),.48)
