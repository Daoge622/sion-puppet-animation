"""A quiet exchange. No environment pixels are drawn. The rock plate is
retained only as input. Shoulder contact is maintained as she leans closer."""
from native import *
step=2
edge=free
def common(F):
 pass
def girl(F):
 F.move(F.Y(524,406),('breath',.04,1.66),('lean',.6,.05),('listen',1.24,.87))
 F.turn(F.Y(500,409),(410,438),('listen',1.12))
 F.turn(F.Y(354,277),(416,328),('turn',.67),('listen',.8))
@pixels
def main(F):
 girl(F)
 O=F.oval
 # Contact comes from her lean. The shoulder follows with no extra lag.
 # The seated hem lifts at either side, with the centre bearing weight.
 F.turn(O(309,548,65,79,19,.38),(345,501),('dress',7.4),('cuff',3))
 F.move(O(289,540,45,53,-31),('puff',-7.2,-3.5),('silk',-1.4,-6.4))
 F.move(O(337,580,50,43,15),('hem',-8.3,-2.2),('late',-2,3))
 F.move(O(403,596,42,26),('silk',-4,.6),('cuff',-2.4,-2.5))
 F.move(O(479,566,42,53,-29),('hem',-7,-6.4),('silk',-2.6,3.7))
 F.move(O(363,518,60,32,26),('wind',-2.4,-1.4),('puff',-.7,2))

def boy(F):
 X,Y,O=F.X,F.Y,F.oval
 F.move(Y(504,365),('partner',2.9,5.4),('lean',.35,1.4))
 F.turn(Y(475,365),(593,362),('listen',-.81),('partner',-.75))
 F.turn(Y(231,156),(584,214),('answer',-2.8),('turn',1.12))
 F.move(Y(235,173),('answer',-1.47,2.46),('partner',-.4,1.06))
 F.move(O(557,145,26,56,-24),('wind',-4.2,-1.57),('tip',-1.5,-1.05))
 F.move(O(607,97,43,24,20),('back',-4.8,-2.3),('bow',1,1.4))
 F.move(O(623,169,24,33,38),('wind',-3.8,2.3),('late',-.8,-1.8))
 F.move(O(575,184,21,31,-22),('trail',-3.42,-1.2))

def soft(F):
 # Inner lock, with part of the arm and folded cuff visible underneath.
 girl(F)
 X,Y,O=F.X,F.Y,F.oval
 w=Y(264,344)
 F.bend(w,(411,282),(469,531),('back',16.8,1.31),('trail',12.4,2.09),rot=.59)
 F.turn(w,(410,279),('wind',4.55),('bow',-1.5))
 F.turn(Y(417,519),(467,442),('late',15),('tip',6.2))
 F.move(O(402,423,76,129,-27),('trail',-6.5,-6),('bow',3,1.4))
 F.move(O(355,378,23,96,-2),('tip',-5.23,-1.4),('late',-3,-2.1))
 F.move(O(478,499,63,81,8),('late',-5,-2),('back',6,-1.5))
 F.move(O(374,245,26,70,21),('wind',-4.12,-1.56))
def outer(F):
 girl(F)
 w=F.Y(253,335)
 F.turn(w,(366,294),('wind',11.6),('bow',-4))
 F.bend(w,(352,299),(236,413),('tip',21.5,1.22),('late',13,2.25),rot=.76)
 F.move(F.Y(373,439),('trail',-11,2.7),('late',1,-7))
def circlet(F):
 girl(F)
 w=F.Y(270,347)
 F.turn(w,(373,304),('back',9.82),('bow',-2.9))
 F.bend(w,(356,309),(312,441),('wind',16,1.41),('trail',11,2.44),rot=.61)
 F.move(F.Y(385,453),('trail',-6,-3.2),('late',2.1,-7.5))
def wire(F):
 soft(F)
 w=F.Y(385,481)
 F.turn(w,(489,406),('trail',8.68),('late',-9.6))
 F.move(w,('wind',9.1,-2),('bow',-5.8,1.3))

def prepare(S):
 y,x=grid(S)
 src=S.base.copy()
 S.sig.update(listen=S.settings['life']*pulse(.63,2.17,2.5,3.69),answer=S.settings['life']*pulse(2.12,2.01,2.08,2.63))
 rock,b,m,d,h,t=[part(S,i) for i in range(6)]
 # Restore the full original footprint above the seat. This keeps the
 # fine hand-painted white edge intact without the green matte in the split.
 hair=np.maximum(h[:,:,3],t[:,:,3]).astype('f4')/255
 rockfree=(rock[:,:,3]==0)
 boyEdge=np.interp(y,[76,192,205,215,225,229,239,248,262,281,307,333,352,372,390,405,421,449,468,485,508,518],
  [521,538,534,525,517,480,481,482,477,468,459,457,459,464,473,506,509,508,505,503,503,503])
 man=b.copy()
 clean=np.maximum(m[:,:,3],b[:,:,3])
 man[:,:,3]=clean
 man[m[:,:,3]>0,:3]=m[m[:,:,3]>0,:3]
 proper=(x>boyEdge+sm(390,295,y)*2)&(rockfree|((clean>253)&(y>516)))&(clean>5)
 man[proper,:3]=src[proper,:3]
 man[((x>520)&(y<516))|((x>495)&(y<320))]=src[((x>520)&(y<516))|((x>495)&(y<320))]
 # Fine strands extend over his back. Remove only those hairlines,
 # keeping the larger seam and fold shadows on his shirt.
 def draw(img,points,thickness):
  out=np.zeros_like(img[:,:,3])
  cv.polylines(out,[np.array(points,'i4')],False,255,thickness,cv.LINE_AA)
  return out>15
 across=draw(src,[(492,425),(501,435),(511,444),(524,453),(540,461)],2)
 across|=draw(src,[(496,456),(505,467),(514,473),(526,483),(532,496),(535,509),(533,526),(524,540)],2)
 across|=draw(src,[(497,448),(506,475),(510,490),(519,504),(531,513),(547,518)],2)
 line=(x>=503)&(x<545)&(y>405)&(y<541)&(man[:,:,3]>0)&across
 under=man.copy()
 under[(man[:,:,3]<152)&(x>480)&(x<532)&(y>422)&(y<540),:3]=[245,196,152]
 heal(under,line,3)
 man[line,:3]=under[line,:3]
 # Clean the few pixels of the shoulder that were supplied as green spill.
 # Pull edge colours into the covered arm; defringe before it is revealed.
 dark=(man[:,:,3]>0)&(x<492)&(y>242)&(y<410)&(cv.erode(man[:,:,3],np.ones((5,5),'uint8'))<251)
 interior=(cv.erode(man[:,:,3],np.ones((3,3),'uint8'))==255).astype('f4')
 pull=cv.GaussianBlur(man[:,:,:3].astype('f4')*interior[:,:,None],(0,0),1.94)/np.maximum(.0001,cv.GaussianBlur(interior,(0,0),1.94))[:,:,None]
 man[dark,:3]=np.clip(np.rint(pull[dark]),0,255)
 cap=(x<492)&(y>252)&(y<402)
 alpha=cv.GaussianBlur(man[:,:,3],(0,0),.675)
 man[cap,3]=alpha[cap]
 man[cap&(man[:,:,0]<45)&(alpha>0),:3]=np.clip(np.rint(pull[cap&(man[:,:,0]<45)&(alpha>0)]),0,255)
 def removegreen(a):
  rgb=a[:,:,:3].astype('f4')
  shell=(a[:,:,3]>0)&(cv.erode(a[:,:,3],np.ones((5,5),'uint8'))<212)
  inner=(a[:,:,3]>252).astype('f4')
  avg=cv.GaussianBlur(rgb*inner[:,:,None],(0,0),2)/np.maximum(.001,cv.GaussianBlur(inner,(0,0),2))[:,:,None]
  bad=shell&((rgb[:,:,1]>rgb[:,:,0]-8)&(rgb[:,:,1]>rgb[:,:,2]+15)|(rgb[:,:,1]>rgb[:,:,0]+3))
  a[bad,:3]=np.rint(avg[bad]).clip(0,255)
 removegreen(man)
 S.parts.append(('shoulder and nape',man,pixels(boy),free))
 # Use the supplied dress backing under the long hair, including the folds
 # revealed in a breeze. Remove the underdrawing's duplicate curl.
 strand=draw(d,[(411,535),(418,542),(428,548),(438,551),(447,551),(456,548),(463,544),(470,537),(479,520)],6)
 strand|=draw(d,[(431,576),(442,570),(456,561),(468,550),(479,536),(487,515)],6)
 strand|=draw(d,[(316,433),(332,445),(352,444),(360,440)],4)
 strand|=draw(d,[(320,351),(336,340),(357,314)],3)
 bright=d.copy()
 heal(bright,(d[:,:,3]<210)&(x>240)&(x<515)&(y>284)&(y<619)&(cv.dilate(d[:,:,3],np.ones((9,9),'uint8'))>245),3)
 heal(bright,strand&(d[:,:,3]>22),5)
 cloth=(d[:,:,3]>0)&rockfree&(hair<.03)&(y<516)&(src[:,:,3]>0)&(x<boyEdge-4)&~strand
 cloth&=((x<352)&(y>354)&(y<440))|((x<346)&(y>465))
 bright[cloth]=src[cloth]
 removegreen(bright)
 S.base=bright
 # Split the thin outer streamer and the loop behind it away from the sleeve.
 edge1=np.interp(y,[263,291,307,321,331,347,356,365,380,419,448],[370,360,355,345,334,312,296,284,269,271,277])
 left=(x<edge1)&(y>279)&(y<442)&(x>208)
 w=np.maximum(hair,((x<320)&(y>319)).astype('f4'))*left
 flying=src.copy()
 w[(x>351)&(x<365)&(y<296)]=0
 flying[:,:,3]=np.rint(src[:,:,3]*w)
 left2=(x<np.interp(y,[290,309,327,350,369,381,404,423,443,453,470],[368,365,358,342,318,311,312,321,351,368,367]))&(y>281)&(y<461)&(x>212)&(~left)
 ring=src.copy()
 weight=np.maximum(hair,((x<317)&(y<439)).astype('f4'))
 weight=np.maximum(weight,(x<333)&(y>=439))
 ring[:,:,3]=np.rint(ring[:,:,3]*weight*left2)
 # Backing on the loop's return over her illuminated sleeve.
 top=np.interp(x,[319,324,328,333,339,344,351,358,361],[442,444,446,447,447.7,447.6,446.2,443,441])
 bottom=np.interp(x,[319,324,328,333,339,344,351,358,361],[449,452,454,454,454.4,453.3,449.8,444.4,441])
 tail=(y>419)&(x>=325)
 hairalpha=sm(top-1.1,top+.55,y)*sm(bottom+1.04,bottom-.42,y)*sm(362,356,x)
 ring[tail,3]=np.rint(hairalpha[tail]*src[tail,3])
 # The last bit of the original arc was painted over her sleeve.
 ring[(x>348)&(x<356)&(y<306),3]=0
 ring[(y>361)&(x>318)&(y<=419)]=0
 # Inner mass follows the actual curved boundary of the hair. Do not carry
 # the generated fragments of the cuff or the lower frill in the motion.
 outline=[(379,167),(486,168),(490,236),(480,257),(470,279),(460,302),(457,330),(462,358),(471,391),(485,426),(495,447),(500,481),(499,515),(488,535),(467,560),(427,579),(418,535),(429,514),(397,499),(372,475),(359,448),(351,417),(352,382),(360,342),(357,315),(366,266)]
 air=(x>332)&(x<482)&(y<303)&(y>170)&(x<boyEdge+1)&(x>np.interp(y,[284,294,303],[343,352,358]))
 inside=poly(src,outline)>0
 # Follow the real curved hairline, which is finer than the auto mask.
 leftedge=np.interp(y,[269,301,324,344,377,398,420,438,449,458,472,489,503,515,519],[353,365,364,361,354,353,354,357,360,364,370,385,402,420,424])
 rightedge=np.interp(y,[218,248,265,285,310,332,352,380,398,425,445,463,483,499,519,539,554,565,577],
  [482,482,476,466,458,458,461,467,474,485,493,499,500,499,492,481,467,451,430])
 core=sm(leftedge-1.1,leftedge+.89,x)*sm(rightedge+1.1,rightedge-.7,x)
 core*=sm(519,514,y)
 # Make the centre partially transparent at the hem where the painting
 # shows the cloth through a shadow of fine hair. Keep both painted tips.
 a=np.interp(y,[440,464,490,510,522,538,547,553,568,576],[449,458,467,466,464,457,444,436,436,431])
 bnd=np.interp(y,[443,462,486,495,506,518,538,550,560,571],[492,496,497,495,492,486,474,466,457,441])
 tail=sm(a-1,a+.96,x)*sm(bnd+1,bnd-.82,x)*sm(432,479,y)*sm(575,561,y)
 rim=np.interp(x,[409,418,429,439,451,462,474,484],[531,542,548,550,548,541,526,506])
 low=np.interp(x,[410,418,427,439,451,462,476,486],[533,544,551,552,551,546,531,512])
 hook=sm(rim-1.1,rim+.6,y)*sm(low+1.,low-.7,y)*sm(405,418,x)*sm(495,474,x)
 cx=np.interp(y,[474,500,515,530,545,557,565,573,579],[496,492,487,480,470,460,450,435,426])
 width=np.interp(y,[470,510,538,551,564,576],[2,5,4,2.6,1.1,.1])
 returnlock=sm(width+1,width-.45,np.abs(x-cx))*sm(468,483,y)*sm(577,570,y)
 core*=1.-sm(437,504,y)*sm(362,402,x)*sm(472,451,x)*.74
 core=np.maximum.reduce([core,tail*sm(565,533,y),hook,returnlock])
 core=np.maximum(core,air)
 core*=~((left|left2)&(y>311)&(y<368))
 core*=~((x>471)&(y<245)&(x>482))
 core*=np.maximum(sm(484.2,481.,x),sm(261,310,y))
 cutline=np.interp(y,[194,244,251,267,280,293,310],[491,483,481.9,476,468,461,460])
 core*=np.maximum(sm(cutline+1.18,cutline-.75,x),sm(282,302,y))
 # Leave a soft underlap across the two shoulders.
 underlap=(y>251)&(y<304)&(x>456)&(x<485)
 extension=sm(251,267,y)*sm(302,290,y)*sm(cutline+3.6,cutline-.3,x)
 core[underlap]=np.maximum(core[underlap],extension[underlap])
 core=np.maximum(core,sm(360,365,x)*sm(400,387,x)*sm(276,306,y)*sm(352,320,y))
 core=np.maximum(core,sm(344,354,x)*sm(382,370,x)*sm(290,301,y)*sm(326,310,y))
 core=np.clip(core,0.,1.)
 core=np.clip(core,0,1)
 extra=(x>=475)&(x<546)&(y>362)&(y<526)&(rockfree)
 # Distinguish single backlit strands from the body of the hair.
 wv=extra*hair*(1.-core)
 # At the right margin the source alpha itself describes each fine thread.
 sky=extra&(x>=np.interp(y,[360,382,395,414,446,468,485,517],[492,490,489,480,492,498,500,500]))&(x<np.interp(y,[360,411,429,443,460,480,500,514],[508,516,514,511,507,504,503,502]))
 wv[sky]=1.-core[sky]
 wv[(y>453)&(x<500)]=0.
 wv[(y>466)&(x>=500)]=0.
 wv[(x>504)&(y>452)]=0.
 wv[(y>458)&(x>497)]=0.
 line=src.copy()
 line[:,:,3]=np.rint(src[:,:,3]*wv)
 # Smooth tangent into the outer wire, behind the male sleeve.
 x0=np.interp(y,[285,310,346,371,389,412,438,452,470],[449,461,479,487,490,494,496,494,491])
 w0=np.interp(y,[285,350,376,403,424,436,451,470],[1,1.4,1.56,2.18,4.03,3.21,1.67,.23])
 section=sm(w0+1,w0-.52,abs(x-x0))*sm(300,324,y)*sm(475,465,y)
 hit=(section>.01)&(y<394)
 line[hit,:3]=np.rint(np.array([209,119,62])+(y[hit,None]-361)*np.array([.38,.24,.15]))
 line[hit,3]=np.rint(section[hit]*252)
 wirefull=(x>482)&(x<504)&(y>=388)&(y<441)&(x>x0-5)
 line[wirefull,3]=np.rint(section[wirefull]*255)
 line[wirefull,:3]=np.array([214,118,64])
 mask=(x>488)&(x<508)&(y>438)&(y<483)
 line[mask,3]=np.rint(section[mask]*251)
 line[mask,:3]=np.rint(np.array([214,118,64])-sm(438,470,y[mask,None])*np.array([42,26,11]))
 tip=sm(547,507,x)*np.clip(np.abs(y-(434+.84*(x-500)-.006*(x-500)**2))*-1.+1.2,0,1)
 wiretip=(x>499)&(y>431)&(y<465)&(section<.22)
 line[wiretip,3]=np.rint(tip[wiretip]*230.)
 line[wiretip,:3]=[146,71,34]
 hairplate=src.copy()
 hairplate[:,:,3]=np.rint(src[:,:,3]*core)
 face=(x>cutline-1.1)&underlap&(core>.01)
 ink=cv.remap(src[:,:,:3],np.float32(cutline-2.2),y-.5,cv.INTER_LINEAR)
 hairplate[face,:3]=ink[face]
 # The hair and puff sleeve form a shared overlap below the shoulder.
 seam=sm(275,303,y)*sm(381,350,y)*sm(450,456,x)*sm(rightedge+8,rightedge-1,x)
 gap=(seam>.01)&(x>rightedge-2)
 hairplate[gap,3]=np.maximum(hairplate[gap,3],np.rint(seam[gap]*255))
 copyx=np.minimum(x-2,rightedge-5.1)
 # Sample tangentially to avoid stair steps in the receding shadow.
 picked=cv.remap(src[:,:,:3],np.float32(copyx-.5),np.float32(y-.5),cv.INTER_LINEAR)
 picked=cv.GaussianBlur(picked,(0,0),1.32)
 weight=(sm(rightedge-1.8,rightedge+.65,x)*sm(270,295,y)*sm(381,354,y))[gap,None]
 hairplate[gap,:3]=np.rint((1-weight)*hairplate[gap,:3]+weight*picked[gap])
 # Soften the broken pixels of the arc where it meets the hem.
 hairplate[(y>434)&(y<487)&(x>480)&(x<505)&(src[:,:,3]<5)]=0
 # Preserve hidden roots on both sides of the nape.
 S.parts.append(('temple loop',ring,pixels(circlet),free))
 S.parts.insert(0,('fine backlit strands',line,pixels(wire),free))
 S.parts.append(('arched back lock',hairplate,pixels(soft),free))
 S.parts.append(('silvery outer tip',flying,pixels(outer),free))
