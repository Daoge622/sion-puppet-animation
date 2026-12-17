"""Warm backlight. All paths use half-resolution artwork coordinates."""
from motion import sm,pulse
from ribbon import curve,filament,lift
import numpy as np,cv2 as cv
from puppet import read
edge=(0,83,85,144)
step=3
nod=pulse(1.95,1.78,.92,2.73)+.47*pulse(6.92,.87,.45,1.68)
def common(F):
 from support import torso
 O,X,Y=F.oval,F.X,F.Y
 torso(F,(555,416),304,458,2.29,1.14,1.12)
 F.turn(Y(448,298),(572,396),(nod,-1.13))
 F.move(Y(442,292),(nod,-2.62,3.55))
 # A large lock leans slowly to the left. Stay off the line of the upper arm.
 free=X(354,212)
 F.bend(free,(247,154),(253,635),('wind',12.4,1.16),('trail',6,2.6),rot=.33)
 F.move(X(336,202)*Y(229,611),('late',10,-2.8),('tip',-7,1.6))

def main(F):
 O,X,Y=F.oval,F.X,F.Y
 F.move(O(423,344,51,35,-33),('smile',-.07,-1.33))
 F.move(O(566,248,67,31,-17),('smile',.26,-1.43))
 F.move(O(376,204,91,157,-26),('tip',-5,1),('wind',2,2))
 F.move(O(509,129,74,145,-18),('back',-3.6,2))
 outer=Y(477,303)*X(729,906)+X(911,1026)*Y(370,511)
 if F.scene.settings.get('edge_stream'):outer*=.39
 F.bend(outer,(711,146),(997,518),('back',10,1.24),('tip',-5,2.32),rot=.52)
 F.move(O(837,411,156,122,33)*outer,('wind',7,-11),('late',-5,10))
 F.move(O(780,277,89,154,-25),('trail',5,-5))

def gold(S,src):
 # Preserve the original white line right through to the bottom crop.
 # The source's disconnected, translucent orange blotches are not tips.
 a=read(S.path/'part_016.png')
 y,x=(np.mgrid[:1280,:510].astype('f4')+.5)*.5
 border=np.interp(y,[228,247,260,272,303,422,500,560,640],[184,184,185,185,179,173,173,173,173])
 line=a[:,:510]
 m=sm(222,250,y)*sm(border+1,border-1,x)
 line[:,:,3]=np.rint(line[:,:,3]*m)
 a[:,510:]=0
 exact=(line[:,:,3]>1)&(src[:,:510,3]>210)
 line[exact,:3]=src[:,:510][exact,:3]
 # Antialiased warm rim from the centre of the existing strand.
 for row in range(450,1280):
  t=line[row,:,3]
  j=np.where(t>85)[0]
  if not len(j):continue
  q=(t>0)&(t<215)
  line[row,q,:3]=line[row,np.clip(np.arange(len(t))[q],j[0]+2,j[-1]-2),:3]
 bg=S.base[:,:510]
 bg[:,:,3]=np.rint(bg[:,:,3]*(1-sm(241,255,y)*sm(border+1,border-1,x)))
 # Follow the true inner silhouette where a dirty second lock touched it.
 lim=curve(y,[(259,185.2),(275,189.2),(310,194.7),(350,201.0),(383,206),(405,209),(438,211.9),(480,213.4),(520,211.4),(552,209.5),(584,202),(639,178)])
 gap=sm(270,289,y)*sm(516,491,y)*sm(lim+.35,lim-.55,x)
 bg[:,:,3]=np.rint(bg[:,:,3]*(1-gap))
 # Keep the shadow strokes behind the leading highlight. Both start under
 # opaque paint. Colour ramps follow the rose gold already in the drawing.
 A=[(256,194,.25,.05),(276,188,.63,.45),(303,172,1.32,.67),(330,155,3.01,.88),
    (364,137,3.84,.83),(401,114,3.4,.84),(434,87,2.9,.87),(470,55,2.41,.78),(502,25,2.0,.75),
    (522,13,1.63,.69),(536,12,1.27,.58),(554,15,.62,.4),(568,20,.03,0.)]
 B=[(384,241,.12,0),(403,223,8.7,.68),(420,195,6.8,.87),(440,164,1.22,.73),(462,139,.88,.8),
    (495,100,1.94,.78),(525,67,2.88,.74),(554,40,2.57,.66),(590,15,1.44,.58),(624,-2,.48,.26),(642,-7,.03,.02)]
 rim=filament(src,A,[252,203,151],[205,114,74],.9)
 shade=filament(src,B,[222,134,84],[187,91,51],.91)
 def upper(F):
  lift(F,A,[('back',-14.7,1.22),('late',-10.7,2.41)])
  F.move(F.Y(348,562),('tip',11,-21),('bow',-7,8))
 def lower(F):
  lift(F,B,[('wind',-16.2,1.08),('tip',-11.6,2.35)])
  F.move(F.Y(399,582),('bow',7,-8),('trail',-6,-14))
 def sun(F):
  lift(F,[(253,174),(343,161),(446,151),(531,150),(643,165)],[('back',10.1,1.23),('late',-15,2.68)])
  F.move(F.Y(263,534),('trail',-10,2.5),('tip',4,1))
 S.rear.extend([('rim wisp',rim,upper,(0,0,0,0)),('amber wisp',shade,lower,(0,0,0,82))])
 S.parts.append(('sunlit thread',a,sun,(0,0,0,118)))

def collar(S,src):
 under=read(S.path/'part_002.png')
 mat=read(S.path/'part_017.png')
 y,x=(np.mgrid[722:1280,1056:1380].astype('f4')+.5)*.5
 reg=np.s_[722:1280,1056:1380]
 base=S.base[reg];original=src[reg]
 donor=under[reg].copy()
 full=mat[reg].copy()
 # A sliver of transmitted light crosses both larger locks.
 wire=[(392,576.8,.18,.05),(412,580,.48,.77),(430,583,.51,.86),
       (449,586.9,.54,.87),(470,592.1,.49,.92),(490,598.22,.43,.89),
       (510,605.16,.51,.83),(530,612.45,.39,.83),(550,619.94,.43,.86),
       (569,627.7,.34,.72),(582,633.5,.03,.02)]
 cross=curve(y,wire)
 major=curve(y,[(361,602),(393,603.7),(429,604.4),(459,604.45),(482,603.5),(510,601.3),
                (535,598.45),(559,595),(579,592),(610,586.8),(639,580)])
 minor=curve(y,[(361,585),(393,578),(420,573),(458,568),(492,563.5),(519,560.5),(545,559.3),(565,559.7),(587,561.6),(610,566),(640,577)])
 am=full[:,:,3].astype('f4')/255
 # Use native ink at the two painted edges. Under the crossing the thin
 # highlight has to be reconstructed on its own plate.
 right=am*sm(major-1.55,major-.3,x)*sm(669,666,x)*sm(374,413,y)
 small=am*sm(minor+6.34,minor+5.44,x)*sm(minor-6.37,minor-5.45,x)*sm(408,432,y)
 orig=original[:,:,:3]
 def heal(im,mask,r=4):
  return cv.inpaint(im.copy(),np.uint8(mask)*255,r,cv.INPAINT_NS)
 track=(np.abs(x-cross)<1.68)&(y>403)&(y<586)
 ground=heal(orig,track,4)
 clean=ground.copy()
 # Sample along the boundaries of the painted highlights. A horizontal
 # blur here would break the bright line where the two hairs cross.
 leftline=[(451,604.5),(472,604.1),(488,603.14),(506,601.74),(522,600.07),(534,598.8),(560,594.92),(584,591.48)]
 litline=[(466,630.5),(490,623.45),(514,616.33),(538,609.51),(554,604.88),(578,597.96),(610,588.96)]
 edgeR=[(475,652.5),(506,643.5),(530,635.68),(550,628.37),(569,620.97),(588,613.84),(611,604.41)]
 rect=right.copy()
 for rows,u,v,delta in [(leftline,490,517,-19),(litline,517,547,19),(edgeR,547,580,17)]:
  xp=x+curve(y+delta,rows)-curve(y,rows)
  def sample(img):return cv.remap(img,np.float32(2*xp-1056.5),np.float32(2*(y+delta)-722.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  take=sm(u-2,u+2,y)*sm(v+2,v-2,y)*sm(5.0,2.4,abs(x-cross))
  clean[:]=np.rint(clean*(1-take[:,:,None])+sample(orig)*take[:,:,None])
  right=right*(1-take)+sample(rect)*take
 right*=sm(669,666,x)
 # The lit fibre and its matte fork just above the first intersection.
 right*=np.where((y>480)&(y<530),sm(curve(y,leftline)-.6,curve(y,leftline)+.18,x),1.)
 right*=np.where((y>535)&(y<586),sm(curve(y,edgeR)+.67,curve(y,edgeR)-.1,x),1.)
 # Recover neckline from the supplied backing. Leave the garment's painted
 # fold and bow intact. Remove the baked line caught in the backing.
 artefact=(abs(x-cross)<2.25)&((y>435)&(y<494)|(y>542)&(y<590))
 c=heal(donor[:,:,:3],artefact,3)
 # Two muted outlines are baked into the donor besides the hidden lock.
 # Interpolate along the contour of the collar, not across it.
 collar_y=[(548,509.2),(557,510.2),(565,511.1),(575,513.1),(582,516.2),(589,520.7),(596,526.65),(604,533.3),(610,536.8),(628,532.9)]
 def bridge(left,right,taper):
  seam=curve(x,collar_y)
  def at(z):
   delta=curve(z,collar_y)-seam
   return cv.remap(donor[:,:,:3],np.float32(z*2-1056.5+0*x),np.float32((y+taper*delta)*2-722.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  u=sm(left,right,x)[:,:,None]
  a=at(left)*(1-u)+at(right)*u
  gate=(sm(left,left+1.3,x)*sm(right,right-1.3,x)*sm(489,500,y)*sm(565,547,y))[:,:,None]
  c[:]=np.rint(c*(1-gate)+a*gate)
 bridge(553.,569.,sm(486,499,y)*sm(550,530,y))
 bridge(major-3.75,major+4.25,sm(496,518,y)*sm(552,541,y))
 # Fill the trailing needle-thin highlight below the centre of the neckline.
 trim=(y>553)&(y<582)&(abs(x-major)<2.3)
 fix=heal(c,trim,3)
 c[trim]=fix[trim]
 # Continue the two cast-shadow boundaries through the old wire.
 # Resample from the shadow, preserving the collar line above it.
 bound=curve(y,edgeR)
 def pick(arr,cx,cy):
  return cv.remap(arr,np.float32(cx*2-1056.5),np.float32(cy*2-722.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 w=sm(554,560,y)*sm(581,574,y)*sm(5,1,abs(x-cross))
 coord=curve(y-14,edgeR)+x-bound
 patch=pick(donor[:,:,:3],coord,y-14)
 patch2=pick(orig,coord,y-14)
 patch=np.where((x-bound>1.2)[:,:,None],patch2,patch)
 ground[:]=np.rint(ground*(1-w[:,:,None])+patch*w[:,:,None])
 c[:]=np.rint(c*(1-w[:,:,None])+patch*w[:,:,None])
 # The top of the lock remains attached to the closed cheek.
 cover=np.maximum(right,small)

 q=sm(413,442,y)*sm(.01,.81,cv.dilate(cover,np.ones((9,9),'uint8')))*sm(226,250,donor[:,:,3].astype('f4'))
 only=sm(406,424,y)*track
 base[:,:,:3]=np.rint((1-q[:,:,None])*(orig*(1-only[:,:,None])+ground*only[:,:,None])+c*q[:,:,None])
 # Retouch two hairline traces of the guide inside the revealed lace.
 scratch=(y>546)&(y<566)&(abs(x-minor)<1.6)
 base[:,:,:3]=heal(base[:,:,:3],scratch,3)
 def claim(mask,art):
  layer=np.zeros_like(src)
  tile=layer[reg]
  tile[:,:,:3]=art
  tile[:,:,3]=np.rint(mask*255)
  return layer
 # Transfer ink normal to the flow. Follow all five bands continuously.
 # Only the 10 px around the intersection use a neighbouring clean row.
 bands=[(480,603.83,604.9,608.94,626.6,636.82,651.3),
        (490,603.0,604.12,607.68,623.61,634.41,648.55),
        (500,602.2,603.25,606.35,620.67,631.64,645.67),
        (510,601.34,602.46,604.93,617.63,628.93,642.55),
        (520,600.25,601.32,603.36,614.77,625.97,639.14),
        (530,599.12,600.21,602.0,611.77,623.09,635.62),
        (540,597.81,598.92,600.37,608.93,620.13,632.14),
        (550,596.38,597.55,598.79,606.09,617.13,628.51),
        (560,594.99,596.13,597.11,603.22,613.96,624.86),
        (572,592.98,594.09,594.86,599.1,609.84,620)]
 offsets=[curve(y,bands,i) for i in range(1,7)]
 ix=x*0+603.55
 sx=[603.55,604.64,608.58,625.91,636.66,650.7]
 for l,r,a,b in zip(offsets,offsets[1:],sx,sx[1:]):
  ix+=np.clip((x-l)/(r-l),0,1)*(b-a)
 sample=pick(orig,ix,np.full_like(y,482.25)).astype('f4')
 sample+=np.clip((y-482)*.14,0,12)[:,:,None]*sm(210,99,sample[:,:,1])[:,:,None]*[1.,.89,.6]
 gate=sm(483,494,y)*sm(570,558,y)*sm(9,4.5,abs(x-cross))
 clean=np.clip(np.rint(clean*(1-gate[:,:,None])+sample*gate[:,:,None]),0,255)
 heavy=claim(right,clean)
 # Anti-aliased dark tip, subpixel at the end of the curl.
 end=curve(y,[(573,560.6),(593,562.8),(611,566.2),(626,570.74),(639,576.7)])
 wispy=sm(.98,.03,abs(x-end))*sm(641,610,y)
 tail=sm(601,610,y)
 thin_rgb=orig*(1-tail[:,:,None])+np.array([113,46,30])*tail[:,:,None]
 small=.33*small+.67*cv.GaussianBlur(small,(5,1),.85)
 fine=claim(small*(1-tail)+wispy*tail,thin_rgb)
 g=filament(src,wire,[255,247,222],[255,222,189],.95)
 def swing(F):
  lift(F,[(412,633),(470,626),(549,612),(640,586)],[('wind',31,1.1),('trail',14.4,2.56)])
  F.move(F.Y(407,623),('late',-12,1.2),('bow',-6,0))
 def follow(F):
  lift(F,[(422,573),(493,563),(546,559),(588,562),(640,576)],[(('wind',6),22,1.23),('late',12.2,2.65)])
  F.move(F.Y(430,617),('trail',-9,0),('tip',-5,0))
 def glint(F):
  lift(F,wire,[(('wind',8),24,1.25),('late',-9,2.48)])
  F.move(F.Y(421,582),('trail',-7.7,1.0))
 S.parts.extend([('fine cheek curl',fine,follow,(0,0,0,69)),('over the bow',heavy,swing,(0,0,0,100)),('thread of light',g,glint,(0,0,0,0))])
def prepare(S):
 S.lip=(542,359,9.2,-.6)
 src=S.base.copy()
 gold(S,src)
 collar(S,src)
 if S.settings.get('edge_stream'):
  from edgehair import sunset
  sunset(S)
