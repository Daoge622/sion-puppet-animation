"""Full figure. Use native drawing coordinates. The back tresses move in
opposing arcs, with a secondary return through the hook. The skirt rides
over a fixed leg plate. The crossing locks clear the hand."""
from native import *
step=2
edge=free
nod=pulse(1.32,1.2,1.58,2.06)+pulse(6.86,1.1,.48,1.47)*.56
@pixels
def common(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(Y(742,545),('breath',.47,3.02),('lean',1.42,.18))
 F.turn(Y(926,556),(460,847),('lean',.63))
 head=Y(402,306)
 F.turn(head,(461,345),(nod,1.18),('head',1.29),('turn',.81))
 F.move(head,(nod,-1.98,2.97),('blink',0,.62))
@pixels
def main(F):
 X,Y,O=F.X,F.Y,F.oval
 # Crown, expression and the breathing shoulder
 F.move(O(397,253,55,59,-17)*Y(289,265),('wind',-2.45,1.36),('tip',-.7,.9))
 F.move(O(523,255,28,108,-7),('back',3,-1.6),('trail',1.7,-.6))
 F.move(O(396,275,22,11,17),('blink',.5,1.33),(nod,0,-1.3))
 F.move(O(459,227,43,14,-26),('blink',.6,1.25),(nod,0,-1.6))
 F.move(O(450,331,22,16,-18),('smile',1.3,-.7))
 # The hand and folded arm rest against the ribcage.
 # Red collar, two lengths of cloth trailing behind the shoulder.
 F.bend(X(514,569)*Y(556,477),(505,400),(599,507),('cuff',-14,1.2),('trail',-7,2.2),rot=.63)
 F.move(X(523,568)*O(562,501,47,36,30),('silk',5.1,-4.4))
 # Fall of the skirt. The diagonal set of the train leads the heavy pleats.
 w=Y(580,1043)
 F.turn(w,(461,690),('dress',-4.65),('cuff',-1.5))
 F.turn(X(446,819)*Y(575,743)*Y(1308,983),(526,684),('puff',-10.2),(('hem',6),-3.8))
 F.move(O(772,924,187,372,32),('dress',18,6),('silk',-9,6))
 F.move(O(898,804,120,193,15),('silk',9,-18),('cuff',4,-11))
 F.move(O(778,1027,102,148,37),('hem',3,-12),('silk',-6,-7))
 F.turn(X(426,107)*Y(651,914)*Y(1295,1021),(344,735),('dress',7.6),(('hem',9),4.1))
 F.move(O(113,1015,98,167,-22),('silk',-7,-16),(('puff',-4),5,-5))
 F.move(O(270,1102,88,135,12),('cuff',-5,15),('hem',-4,-5))
 F.move(O(362,975,60,258,-8),('puff',6,-2),('silk',3,-4))
 F.move(Y(1065,1243)*X(763,511),('hem',14,-9),('silk',7,7))
 F.move(O(430,1227,92,79),('cuff',3,-9),('silk',-3,5))

def shoes(S,src,x,y):
 # Match the scalloped hem; only extend non-visible sock pixels up inside the cloth.
 cx=[299,462,465,469,470,470.4,473,483,487,492,498,500,503,506,508,523,527,533,537,544,551,557,564,572,578,583,587,591,597,604,609,718]
 cy=[1258,1252,1250,1248,1246,1239,1235,1235,1241,1244,1244,1241,1241,1247,1250,1255,1252,1248,1237,1237,1237,1233,1226,1226,1214,1216,1223,1227,1228,1227,1228,1236]
 h=np.interp(x,cx,cy)
 mask=(y>h)&((x>461)&(x<607)|(y>1257))
 foot=src.copy()
 foot[~mask]=0
 S.base[mask]=0
 # Overlap by one pixel in the contact shadow. Rebuild under the skirt
 # with colour samples from the leg and shoe at their original scale.
 for start,end,band,row,lean in [(463,506,1255,1258,-.018),(526,605,1257,1256,-.017)]:
  u=x-(y-band)*lean
  inside=(y>1100)&(y<band)&(y<=h+.01)&(u>=start)&(u<end)
  sample=np.clip(u[inside].astype('i4'),start+1,end-5)
  foot[inside]=src[row,sample]
  foot[inside,:3]=np.rint(foot[inside,:3]*.967)
  foot[inside,3]=255
  # Clean one-pixel scallop shadows that belong to the frill.
  patch=(x>=start)&(x<end)&(y>h-1)&(y<h+6)&(y<band)
  p=src[row,np.clip(x[patch].astype('i4'),start+2,end-6),:3].astype('f4')
  amt=sm(h[patch]+6,h[patch]+2,y[patch])[:,None]
  foot[patch,:3]=np.rint(foot[patch,:3]*(1-amt)+p*amt)
  foot[patch,3]=255
 def leg(F):
  w=F.X(509,553)*F.Y(1140,1230)
  F.turn(w,(562,1194),('lean',2.7),('partner',1.43))
  F.move(w,('head',2.5,-1.5))
 S.rear.append(('tucked shoe and supporting foot',foot,pixels(leg),free))

def back(S,src,x,y):
 # Bow and hair overlap around the right knot. The supplied hair backing
 # preserves the highlight under the lifted silk.
 m=part(S,4);a=m[:,:,3].astype('f4')/255
 wing=(y<np.interp(x,[461,507,522,542,557,579,600,610,619,631,644,649,664,681],[119,131,144,186,214,230,274,271,252,255,245,230,236,202]))&(x>464)&(x<681)
 scarf=src.copy()
 scarf[:,:,3]=np.rint(src[:,:,3]*np.maximum(a,wing.astype('f4'))*sm(488,532,x))
 plate=part(S,1)
 mask=(np.maximum(a,wing.astype('f4'))>0)&(x>521)
 cover=sm(521,549,x)
 # Trim the hidden extra shine above the knot.
 donor=plate.copy()
 donor[:,:,3]=np.rint(donor[:,:,3]*sm(201,213,y-.34*(x-551)))
 mixer(S.base,donor,mask*cover)
 def bow(F):
  X,Y=F.X,F.Y
  F.turn(X(521,594),(546,168),('wind',-7.2),('silk',-5.6))
  F.bend(X(552,616),(571,183),(662,211),('tip',-11,1.3),('bow',9,2.3))
  F.move(F.oval(604,254,47,54,-25),('trail',8,1.3),('puff',2,-4))
  F.move(X(531,579)*Y(179,126),('wind',4,-7),('late',-2.4,-3))
 S.parts.append(('taffeta bow',scarf,pixels(bow),free))
 # Free the single fine stroke stretching behind the cape.
 ar=np.interp(x,[519,526,533,541,550,560,571,581,598,616,629,639],[550,540,534,528,522,517,512,508,503,499,495,493])
 delta=np.abs(y-ar)
 stroke=(x>=538)&(x<625)&(delta<2.6)&((x<562)|((x>573.5)&(x<604))|(x>610.75))
 S.base[stroke]=0
 S.base[(delta<2.85)&(x>554)&(x<614)&(part(S,3)[:,:,3]<5)]=0
 heal(S.base,(x>518)&(x<540)&(delta<2.15),2)
 # Rest of the lock lies wholly behind the head and shoulders.
 inner=np.interp(y,[157,203,225,254,267,294,338,375,408,472,500,510,522,542,578,608,629,648,654],
    [560,555,550,556,560,561,563,573,591,611,622,619,600,577,561,561,566,573,590])
 group=(x>inner)&(y>=149)&(y<660)
 lock=S.base.copy();lock[~group]=0
 S.base[group&(x>inner+sm(285,224,y)*4)]=0
 # Bridge the buried wire along the original subpixel tangent.
 r=(x>533)&(x<626)&(delta<2.66)
 lock[r]=src[r]
 segment=r&((x<=541)|((x>=562)&(x<574))|((x>=604)&(x<611)))
 lock[segment,:3]=np.array([141,102,84])
 lock[segment,3]=np.rint(215*sm(1.19,.21,delta[segment])*sm(533,558,x[segment]))
 def toss(F):
  X,Y,O=F.X,F.Y,F.oval
  k=sm(659,841,F.x+.4*F.y)*np.maximum(X(550,578),Y(275,425))
  F.turn(k,(567,241),('back',-14.35),('bow',-2.2))
  F.turn(Y(333,494)*X(1079,834),(838,397),('tip',12.6),('trail',4.8),('late',-7.6))
  F.turn(Y(418,582)*X(816,669),(711,512),('trail',-14.3),('late',9))
  F.move(Y(458,631)*X(829,683),('wind',28,6),('late',-7,-7))
  F.move(O(593,625,80,66,-17),('late',10,-14),('trail',1.2,3))
  F.move(X(804,994)*Y(298,479),('late',-9,-11),('back',-57,15))
  F.move(X(876,951)*Y(481,616),('tip',-26,5),('late',-21,-12))
  F.move(O(709,362,128,64,16),('wind',6,-11),('trail',1,8))
 S.rear.append(('long return and flyaways',lock,pixels(toss),free))

def front(S,src,x,y):
 # Separate the two ribbons of hair passing over the lifted hand.
 # Use the supplied body underdrawing to restore the opening at the wrist.
 t=part(S,1)
 body=part(S,3)
 boundary=np.interp(y,[356,400,428,446,459,464,468,501,539],[376,353,298,284,278,280,291,300,311])
 reach=(x>=boundary)&(x<478)&(y>388)&(y<540)
 raw=(t[:,:,3].astype('f4')/255)
 sleeve=(x>345)&(y>402)&(y<477)&(x<452)
 top=np.interp(x,[346,352,368,396,411,426,438,447],[416,415,412,411,409,405,401,397])
 bot=np.interp(x,[346,361,382,394,408,425,434,446],[461,458,455,454,451,445,437,429])
 bands=sm(top-1,top+1.4,y)*sm(bot+1,bot-1,y)
 filled=(sleeve&reach&(x<429))&(((y<431)&(y>top-1))|((y>np.interp(x,[345,375,410,427],[449,441,433,426]))&(y<bot+1)))
 raw=np.maximum(raw,bands*filled*sm(431,408,x))
 air=reach&(((x<349)&(y<499))|((y>=499)&(x<350)))
 # Distinguish the isolated hanging thread between shoulder and tresses.
 air=air&((y>=418)|(x<np.interp(y,[394,407,415,418],[317,329,340,345])))
 w=sm(478,419,x)*sm(390,417,y)*reach
 m=raw*w
 m[air]=1.
 m[(y<408)&(x<368)]=0
 freezone=(x<350)&(x>310)&(y>=411)&(y<418)
 m[freezone]=1.
 air|=freezone
 # Keep the wrist opening empty even when a lock uncovers it.
 fore=(x>=349)&(x<=419)&(y>=415)&(y<=459)
 gap=fore&(body[:,:,3]<8)
 m[gap]=1.
 m[fore&(x<=355)&(y>431)&(y<449)]=0.
 m[fore&(x<=358)&(y>458)]=0.
 m[gap&(y>=431)&(y<435)]=0.
 m[(y<416.75)&(x>337)&(x<=351.5)]=0.
 lip=np.interp(x,[338,344,349,353,362,376,395],[462,460,458.8,457.45,455.9,454.8,453])
 trim=(x>343)&(x<389)&(y>450)&(y<467)
 m[trim]=sm(lip[trim]+.92,lip[trim]-.8,y[trim])
 m[(x>388)&(x<392)&(y>435)&(y<439)]=0.
 air[(y<418)&(x>338)&(x<348)]=False
 strand=src.copy()
 strand[:,:,3]=np.rint(strand[:,:,3]*m)
 repair=body.copy()
 patch=(m>.06)&(x>346)&(y>406)&(y<475)
 repair[(repair[:,:,3]<120)&(x<402)&(y>390),:3]=[186,138,114]
 repair[(repair[:,:,3]<120)&(x>=402)&(y>390),:3]=[118,60,49]
 heal(repair,cv.dilate(patch.astype('uint8'),np.ones((5,5),'uint8'))>0,5)
 repair[fore&(y<438)&(x<398),:3]=np.clip(168.+(x[fore&(y<438)&(x<398)]-363)[:,None]*.28+np.array([15,-29,-52]),0,255)
 repair[(x>=406)&(x<419)&(y>416)&(y<433),:3]=[100,53,39]
 mixer(S.base,repair,(m>0)*sm(458,425,x)*sm(392,416,y))
 S.base[air]=0
 S.base[gap]=0
 # Hidden edge of the arm and one surviving fine wisp. 
 rim=(x>347)&(x<366)&(y>415)&(y<467)
 S.base[rim,3]=body[rim,3]
 S.base[(x<351)&(x>347)&(y>411)&(y<415)]=0
 # A cut crosses the top strand in the source. Rejoin its hairline.
 fine=(y>412)&(y<429)&(abs(x-(344+.475*(y-412)))<1.8)
 heal(strand,fine&(y>416)&(strand[:,:,3]>243),3)
 S.base[(x>329)&(x<347)&(y>=410)&(y<416)&(x>343+(y-412)*.56+1)]=0
 # The two flyaways were baked into each other. Retain the strand over
 # the wrist and bridge its interrupted crossing with a tapered line.
 zone=(x>=319)&(x<355)&(y>409)&(y<419)
 S.base[zone&(x<352)]=0
 S.base[(x>348)&(x<353)&(y>=453)&(y<=466)]=repair[(x>348)&(x<353)&(y>=453)&(y<=466)]
 strand[(x>336)&(x<=352)&(y<417)]=0
 top_line=(x>=335)&(x<=354)&(y<418)&(y>409)
 d=np.abs(y-(411.7+.0115*np.square(x-352)))
 new_a=sm(1.07,.16,d)*sm(335,338,x)*sm(355,352,x)
 hit=top_line&(new_a>.04)
 strand[hit,:3]=[130,79,49]
 strand[hit,3]=np.maximum(strand[hit,3],np.rint(new_a[hit]*208))
 bridge=(x>332)&(x<352)&(y>408)&(y<423)
 d=np.abs(x-(343+.42*(y-409)+.008*(y-409)**2))
 tip=sm(1.08,.12,d)*sm(423,414,y)
 hit=bridge&(tip>.008)
 S.base[hit,:3]=[137,83,59]
 S.base[hit,3]=np.rint(tip[hit]*212)
 side=(x>=346)&(x<355)&(y>445)&(y<466)
 u=np.interp(y[side],[445,451,457,464],[352.3,351.7,350.,350.])
 S.base[side,3]=np.rint(sm(u-.7,u+.8,x[side])*255.)
 shadow=side&(x>=349)&(x<354)&(y>=445)&(y<=464)
 S.base[shadow,:3]=np.array([188,138,112])
 heal(S.base,(x>353)&(x<408)&(y>455)&(y<463)&(y>lip+.3),3)
 # Hide the one-pixel remnant from the crossing at the left end.
 # The isolated fine strand is thicker than one pixel at the crossing.
 target=S.base[455:468,273:281].copy()
 for yy in range(457,467):
  f=(yy-456.)/11
  S.base[yy,273:281]=np.rint((1-f)*target[1]+f*target[-1])
 # Restore untouched free tip pixels rather than resampling the split edges.
 def veil(F):
  X,Y,O=F.X,F.Y,F.oval
  k=X(455,349)*Y(399,445)
  F.turn(k,(420,424),('wind',9.5),('bow',-3.8))
  F.turn(Y(437,483)*X(409,361),(377,448),('tip',13.2),('late',8.2))
  F.move(k,('trail',-4,-2),('late',1,-3))
  F.move(O(317,496,31,58,-5),('bow',-5,3),('wind',-.7,-6))
 S.parts.append(('temple lock across wrist',strand,pixels(veil),free))
 # Left mass, inner hanging lock and free standing wisp have different travel.
 def stream(F):
  X,Y,O=F.X,F.Y,F.oval
  k=sm(16,-122,F.x-.44*F.y-213)
  k*=np.maximum(Y(332,403),X(320,254))
  F.turn(k,(335,263),('wind',11.4),('bow',-2.25))
  F.bend(k,(313,279),(94,536),('tip',14.2,1.44),('late',10,2.21),rot=.68)
  F.move(O(92,540,116,135,-10),('tip',9,-11),('bow',2,-6))
  F.move(X(263,46)*Y(288,504),('wind',44,-9),('late',-5,10))
  F.move(O(181,443,70,121),('late',-7,5),('tip',1,5))
  F.move(O(218,366,132,57,-40),('back',-13,-5))
 def thread(F):
  F.bend(F.Y(324,369),(326,300),(281,503),('back',15,1.26),('trail',12.7,2.54))
  F.move(F.Y(388,499),('bow',-9,-7),('tip',-6,-4))
 # Clear air through the inner fork
 cut(S,'slender parallel lock',[(314,302),(326,303),(326,316),(324,347),(309,407),(295,440),(292,485),(300,548),(258,553),(253,395),(283,362),(299,332),(307,320)],thread,pad=0)
 # Overlap only the common undeformed root in the fork (never the gap).
 overlap=(x>301)&(x<327)&(y>300)&(y<320)
 S.base[overlap]=src[overlap]
 cut(S,'left sweep',[(0,110),(348,116),(362,207),(343,264),(338,284),(338,306),(326,312),(321,347),(319,376),(309,397),(254,438),(252,492),(254,625),(0,625)],stream,pad=1,edge=(50,0,0,0))
def prepare(S):
 src=S.base.copy();y,x=grid(S)
 shoes(S,src,x,y)
 back(S,src,x,y)
 front(S,src,x,y)
 lip(S,444,332,6,-.18)
 eye(S,[(380,295),(383,288),(394,286),(406,290),(414,299),(419,312),(411,325),(403,324),(391,314)],
  [(383,294),(400,289),(418,311)],19.5,['c58c70','fff0dd'],'61311f',outer=-1,pupil=(405,306,10,13),width=1.,rim=2,span=.82,
  fringe=[([(378,281),(382,280),(387,290),(395,307)],'714431a67450'), ([(389,282),(395,281),(419,303),(403,294)],'89583db07859')])
 eye(S,[(436,289),(436,270),(441,261),(448,256),(467,248),(481,246),(491,247),(499,254),(495,268),(496,282),(489,289),(463,299),(455,299),(446,287)],
  [(438,278),(461,253),(497,253)],33,['ffeeda','dcaf91'],'68341c',outer=1,rim=2.45,span=.9,pupil=(472,275,20,19),width=1.03,
  fringe=[([(468,240),(470,239),(478,269),(475,262)],'9f6948b88056'), ([(474,237),(478,235),(479,298),(477,307)],'945b3b9f7155'), ([(489,240),(494,239),(496,299),(492,304)],'af7a5ace9a7a')])
 for lid in S.eyes:
  lid.cover=cv.GaussianBlur(lid.cover,(0,0),.52)
  lid.hair=cv.GaussianBlur(lid.hair,(0,0),.42)
