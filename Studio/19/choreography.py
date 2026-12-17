# Crossing light. A broad sweep, a finer echo, and a hook over the blouse.
from motion import sm
import numpy as np,cv2 as cv
edge=(0,73,82,108)
step=3
def common(F):
 h=F.Y(286,177)
 # One very small arc around the lower sleeve, with no lengthwise stretch.
 trunk=F.X(749,555)
 F.turn(trunk,(488,625),('breath',-.39),('lean',.16))
 F.move(trunk,('breath',.41,0),('lean',.61,0))
 F.turn(h*F.X(727,464),(323,237),('turn',.76),('head',-.21))
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 left=X(277,184)
 F.bend(left,(191,209),(232,621),('wind',-16.7,1.18),('late',12,3.13),rot=.42)
 F.move(left*Y(377,613)*X(260,148),('tip',33,-7),('bow',19,4))
 F.move(X(328,232)*O(273,559,95,236,-26),('back',20,-6),('trail',15,-8))
 F.move(O(231,97,92,83,35),('tip',3,1))
 # The sleeve rests on the extended arm.
 # Hold the waist seam. Pick the upper ridge of the skirt up first.
 skirt=F.matte(3,21)
 F.bend(X(588,794)*Y(188,380),(583,413),(966,377),('dress',-13.4,1.08),('hem',-8.3,2.09),rot=.37)
 F.move(X(659,932)*Y(599,319)*skirt,('puff',5,-21),('trail',-6,-11))
 F.move(O(900,494,140,142),('silk',15,-14),('late',-6,-7))
 F.move(O(809,529,202,124,-17),('hem',-3,15))
def prepare(S):
 from puppet import read,poly

 # Retain the exact face/costume. Restore the rear fan behind the loose silk.
 back=read(S.path/'part_000.png')
 silk=read(S.path/'part_005.png')
 hook=read(S.path/'part_015.png')
 blouse=read(S.path/'part_002.png')
 original=S.base.copy()
 y,x=(np.mgrid[:1280,:2048].astype('f4')+.5)/2
 sky=poly(original,[(380,0),(953,0),(950,422),(610,404),(402,291),(359,191)])>0
 reach=sm(384,415,x)*sky
 # Match the original antialiased outer fan. Reserve the new plate only under the body or the ribbon.
 outside=(x>405)&(blouse[:,:,3]<10)&(silk[:,:,3]<8)&(y<365)
 clear=cv.erode(outside.astype('uint8'),np.ones((9,9),'uint8'))>0
 # The glint in the notch below the fingers belongs to the hand. Never
 # copy the free patch onto the fan. Feather the donor seam under the wisps.
 clear[(x>743)&(x<768)&(y>331)&(y<364)]=False
 q0=np.s_[500:738,1200:1750]
 patch=back[q0].copy()
 back[clear]=original[clear]
 origin=back[q0].astype('f4')
 edge_dist=cv.distanceTransform(clear.astype('uint8'),cv.DIST_L2,5)[q0]
 fade=sm(259,300,y[q0])*sm(601,641,x[q0])*sm(871,850,x[q0])*(1-sm(0,32,edge_dist))
 # Blend in premultiplied colour so dim thin tips retain their tint.
 weight=fade*patch[:,:,3]
 mix=weight+(1-fade)*origin[:,:,3]
 t=(weight/np.maximum(mix,.0001))[:,:,None]
 back[q0][:,:,:3]=np.rint(patch[:,:,:3]*t+origin[:,:,:3]*(1-t))
 back[q0][:,:,3]=np.rint(mix)
 # Remove the old 1px ribbon line from the separated donor underneath.
 line=cv.line(np.zeros(x.shape,'uint8'),(1128,632),(1195,614),255,6,cv.LINE_AA)
 rr=np.s_[595:660,1106:1213]
 patch=back[rr]
 mask=(line[rr]>0)&(patch[:,:,3]>235)
 restored=cv.inpaint(patch[:,:,:3],mask.astype('uint8'),4.,cv.INPAINT_NS)
 patch[mask,:3]=restored[mask]
 back[:,:,3]=np.rint(back[:,:,3]*reach)
 # Separate the scarf only forward of its center knot.
 silk[:,:,3]=np.rint(silk[:,:,3]*sm(390,415,x))
 hook[:,:,3]=np.rint(hook[:,:,3]*sm(365,396,x)*sm(217,246,y)*sm(468,449,y))
 # Front curl is in shade. Transfer only the visible paint, with the matte from the hair donor.
 hook[:,:,:3]=original[:,:,:3]
 # Remove the discontinuity in the donor lighting at the ribbon crossings.
 pick=((y<267)|(x<455)|(x>504))& (silk[:,:,3]>0)
 silk[pick,:3]=original[pick,:3]
 k=((y>273)&(x>444)&(x<514)&(silk[:,:,3]>0))
 # The part behind the lock is pink, in the shadow of the bow.
 mix=sm(456,506,x[k])
 lit=sm(311,288,y[k])
 warm=np.array([119,76,119])+mix[:,None]*[72,58,55]+lit[:,None]*mix[:,None]*[48,57,49]
 q=(sm(451,463,x[k])*sm(513,501,x[k]))[:,None]
 silk[k,:3]=np.clip(np.rint(silk[k,:3]*(1-q)+q*warm),0,255)
 # Remove the footprint of both moving parts on the garment.
 m=np.maximum(hook[:,:,3],silk[:,:,3])
 cover=cv.dilate(m,np.ones((6,6),'uint8'))>4
 # Under the back fan the edge is provided by the reconstructed bodice and skirt.

 # The surrounding unattached margin should be completely clear.
 matte=blouse[:,:,3].astype('f4')
 blend=sm(417,430,x)*sm(416,354,y)
 S.base[:,:,3]=np.rint(original[:,:,3]*(1-blend)+matte*blend)
 S.base[(x>860)&(y>247)&(y>.0+278-(x-888)*.38)]=original[(x>860)&(y>247)&(y>278-(x-888)*.38)]
 exposed=(blend>.0)&(blouse[:,:,3]>2)&(original[:,:,3]<248)
 S.base[exposed,:3]=blouse[exposed,:3]
 # Recover the hidden fold by propagating neighbouring dark values, reserving the repaired donor at silhouettes.
 strip=cover&(y>220)&(x>395)&(blouse[:,:,3]>0)
 col=cv.inpaint(original[:,:,:3],np.uint8(strip)*255,5,cv.INPAINT_NS)
 S.base[strip,:3]=col[strip]
 core=cover&(x>418)&((y<236)|(blouse[:,:,3]<248))
 S.base[core]=blouse[core]
 # Use the exact painted hand against open air.
 unmasked=(x>610)&(cv.dilate(back[:,:,3],np.ones((5,5),'uint8'))<2)
 S.base[unmasked]=original[unmasked]
 # Smooth join at the cheek, before the back motion starts
 # Blend the uniform under crossing hair and bow. Follow the diagonal of the seam.

 yy=slice(440,908);xx=slice(763,1242)
 area=S.base[yy,xx,:3]
 support=strip[yy,xx]&(blouse[yy,xx,3]>237)
 X=x[yy,xx];Y=y[yy,xx]
 # Thin inner filament and the turn of the curl were absent from the extracted matte.
 def ribbon_line(pts,width=.52):
  k=np.zeros(area.shape[:2],np.uint8)
  cv.polylines(k,[np.rint((np.array(pts)*2-[763.5,440.5])*64).astype('i4')],False,255,1,cv.LINE_AA,6)
  return k
 end=ribbon_line([(526,420),(531,418.4),(536,416.8),(541,415.1),(545.5,413.7),(549.5,413.1),(552,413.5),(555,414.9),(558,417.3),(560,420),(561.2,423),(561.3,426),(560.6,429),(558.9,432.3),(555.8,436.1)])
 inner=ribbon_line([(508.7,350),(507.1,357),(505.3,361),(501.7,368),(498.8,372),(496.3,376),(492.2,384)])
 more=np.maximum(end,inner)
 g=hook[yy,xx]
 mask=(more>0)&(g[:,:,3]<120)
 g[mask,3]=np.clip(np.rint(more[mask]*1.02),0,255)
 g[mask,:3]=[28,32,60]
 support|=cv.dilate(more,np.ones((9,9),'uint8'))>5
 # This strand bridges three independent surfaces. Lift it as a separate ink stroke.
 yy0=[272,274,278,282,284,288,292,294,296,298,300,302,304,309,314,319,324,329,334,339,344,349,354,359,364,369,374,379,384]
 xx0=[513.8,514.3,514.9,515.25,515.2,514.8,513.7,512.8,511.8,510,508.1,507.2,505.2,500.8,495.8,491.8,487.2,482.8,478.3,473.8,469.8,466.2,462.8,458.8,455.8,452.2,449.2,446.8,444.8]
 strand=X-np.interp(Y,yy0,xx0)
 taper=sm(272,276,Y)*sm(384,382,Y)
 shield=(np.abs(strand)<1.24)&(taper>.49)
 fly=np.zeros_like(original)
 alpha=.68*np.exp(-(strand/.56)**2)*taper
 fly[yy,xx,:3]=[29,28,60]
 fly[yy,xx,3]=np.rint(alpha*255)
 for plate in [silk,hook,S.base]:
  sl=plate[yy,xx,:3]
  clean=cv.inpaint(sl,np.uint8(shield)*255,3.4,cv.INPAINT_NS)
  sl[shield]=clean[shield]
 # Fill fine artifacts at the junction, then continue the original seam.
 support|=(X>483)&(X<507)&(Y>334)&(Y<386)
 seam=np.interp(Y,[320,340,352,368,388,404,416,428,440,447],[444,471.4,485.1,501.8,520.2,532.3,540.6,548.7,556.1,560])
 support|=(np.abs(seam-X)<3.5)&(((Y>348)&(Y<376))|((Y>405)&(Y<427)))
 # Diffuse boundary colors into only the missing area; recover the dark seam through it
 source=area.astype('f4')
 for sigma in [22,14,8,4,2,1]:
  for _ in range(3):
   blur=cv.GaussianBlur(source,(0,0),sigma)
   source[support]=blur[support]
 dist=X-seam
 source-=np.exp(-(dist/.65)**2)[:,:,None]*sm(320,327,Y)[:,:,None]*[73,77,84]
 area[support]=np.clip(source[support],0,255)
 # Preserve the same weave near the lifted crossing, away from the old filament.
 keep=(np.abs(dist)<3.5)&(Y>326)&(Y<449)&((Y<347)|(Y>377))&((Y<409)|(Y>422))&(abs(strand)>1.45)&(cv.dilate(g[:,:,3],np.ones((5,5),'uint8'))<5)&(more==0)
 area[keep]=original[yy,xx,:3][keep]
 # Remove any old top overlap in the transparent sky.
 S.base[(x>440)&(x<940)&(y<198)]=0
 def fan(F):
  X,Y,O=F.X,F.Y,F.oval
  # Physically connected bend, followed by tip rotation and varying curvature.
  g=X(432,532)
  F.bend(g,(420,172),(881,190),('wind',-20,1.20),('trail',-9,2.93),rot=.73)
  F.move(g*X(465,711),('bow',9,-37),('late',4,17))
  F.turn(X(632,809),(697,199),('tip',-13.5),('late',9.6))
  F.move(O(732,100,221,98),('tip',-4,-13),('bow',12,-3))
  F.move(O(807,356,169,173,-31),('late',20,19),('tip',-9,24))
  F.move(O(667,56,109,134,19),('trail',32,7))
 def streamer(F):
  X,Y=F.X,F.Y
  F.bend(X(408,467)*Y(304,196),(405,250),(563,120),('tip',-25,1.3),('late',21,2.7),rot=.75)
  F.bend(X(406,485)*Y(225,320),(417,271),(602,307),('silk',-31,1.23),('trail',10,3.2),rot=.68)
 def lock(F):
  X,Y=F.X,F.Y
  F.bend(X(403,465),(403,260),(499,339),('back',-23,1.09),('bow',-10,1.45),rot=.75)
  F.bend(Y(285,355),(489,304),(500,417),('trail',-35,1.08),('late',-11,2.5),rot=.86)
  F.turn(Y(362,432),(498,391),('tip',20),('late',-30))
 S.rear.append(('windward fan',back,fan,(0,192,0,0)))
 S.parts.append(('twin ribbons',silk,streamer,(0,0,0,0)))
 S.parts.append(('blue curl',hook,lock,(0,0,0,0)))
 def fine(F):
  F.move(F.Y(274,324)*F.Y(379,319),('tip',5,-4),('trail',-4,-3))
 S.parts.append(('crossing filament',fly,fine,(0,0,0,0)))
 S.eye([(205,185),(209,168),(237,145),(249,141),(259,149),(270,180),(245,206),(235,204)],
  [(205,184),(226,155),(255,145)],39,['796580','88778e'],'0d1224',
  pupil=(239,175,22,23),rim=1.4,span=.79,hair=[17])
 S.eye([(292,112),(306,96),(323,92),(328,98),(339,137),(314,149),(301,133)],
  [(293,116),(308,100),(325,95)],36,['978aa4','dcd1d7'],'111328',
  pupil=(318,121,15,21),rim=1.3,outer=1,span=.76,hair=[17])
 from eyelight import silk

 for a in S.eyes:
  silk(a,1.25,1.16,1.12)
  # Widen coverage by one ink pixel at the lower edge.
  k=sm(a.depth*.28,a.depth*.71,a.v)*sm(1.,.77,abs(a.u))
  hi=cv.dilate(a.mask,np.ones((5,5),'uint8'))
  a.mask=np.maximum(a.mask,hi*k)
