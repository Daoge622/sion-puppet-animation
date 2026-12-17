"""Reed V4 choreography on the new illustration and backing plates."""
from native import *
from motion import tracks,angles,arc,tau
from puppet import module
step=2
edge=edge(0,0,0,72)
def gauss(v):return np.exp(-v*v)
@pixels
def common(F):
 s=F.signals
 chest=F.Y(306,399)
 F.move(1-chest,('roll',1.15,0),('lift',0,6.3),('blink',0,.45))
 F.move(chest,('roll',.9,0),('lift',0,5.6))
 F.turn(1-chest,(579,308),('tilt20',1))
def fabric(F):
 x,y=F.x,F.y;Y,X=F.Y,F.X;s=F.signals
 # Only the outer cuff and the loose lower fold may catch wind.
 u,v,w,p,r=s['r_cloth'].T
 cuff=Y(436,587)*X(322,205)
 crease=gauss((x+.56*y-545.)/48.)*Y(441,577)
 F.move(cuff,(u-.235,-30,0),(v-.207,0,-26))
 F.move(crease*X(324,269),(v,-5,0),(u,0,-5))
@pixels
def main(F):
 x,y=F.x,F.y;X,Y=F.X,F.Y
 a,b,c,d,e,h=F.signals['r_wind'].T
 fabric(F)
 F.turn(X(666,778)*Y(286,494),(729,320),(d-.48,8.31))
 F.move(gauss((y-450)/102)*X(672,795),(b,19,0))
 F.move(X(742,893)*Y(473,615),(e-.23,-33,0),(h,0,34))
 F.move(gauss((x-614)/18)*gauss((y-210)/56),(c-.5,-2.2,0))
def sweep(F):
 x,y=F.x,F.y;X,Y=F.X,F.Y
 a,b,c,d,e,h=F.signals['r_wind'].T
 u=X(323,0)
 u=np.clip((323.-x)/323.,0,1);mid=sm(0,.42,u);end=Y(338,509);curl=Y(462,611)
 F.move(u*mid,(a-13/111,0,-111))
 F.move(np.sin(np.pi*u)*mid,(b-14/49,0,-49))
 F.move(end,(34*c-15*a,0,-1))
 F.move(curl,(e,0,-10))
 F.move(np.sin(np.pi*u),(a,-15,0))
 F.move(end,(c-a,15,0))
 F.move(curl,(20*e-9*c,1,0))
def rear(F):
 X,Y=F.X,F.Y
 a,b,c,d,e,h=F.signals['r_wind'].T
 k=X(294,118)*Y(365,463)
 F.turn(k,(285,393),(d-.28,13.18))
 F.move(k*Y(460,610),(e-.22,-16,0),(e-d,0,12))
def plume(F):
 a,b,c,d,e,h=F.signals['r_wind'].T
 F.turn(F.Y(109,176),(480,108),(b+.08,9.75))
 F.turn(F.Y(148,233),(384,165),(a-.28,8.82))
 F.turn(F.Y(238,375),(307,283),(e-.39,13.8),(h-.48,-10.1))
def red(F):
 fabric(F)
 e=F.signals['r_wind'][:,4];r=F.signals['r_cloth'][:,4]
 a=.30*(r-.25);m=.35*(r-.28)+.18*(e-.4)
 F.turn(F.Y(493,555),(367,500),(a,57.3))
 F.turn(F.Y(535,606),(362,565),(m-a,57.3))
def rose(F):
 fabric(F)
 e=F.signals['r_wind'][:,4];r=F.signals['r_cloth'][:,4]
 F.turn(F.X(544,613),(551,558),(e,17.76))
 F.turn(F.X(583,656),(600,609),(.19*r-.07*e,57.3))
def prepare(S):
 d=module(S.path/'plates20.py')
 curve=module(S.path/'arc20.py')
 p=S.settings
 # Multiply deviations about their measured neutral poses.
 c0=np.array([.235,.207,.25,.286,.25])
 w0=np.array([.26,.08,.36,.44,.28,.42])
 life=p['life'];wind=p['wind']
 sig=S.sig
 sig.update(roll=life*np.sin(tau),lift=(tracks[:,11]-.5)*life,
            tilt20=life*np.degrees(.009*(tracks[:,2]-.5)-.003*sig['blink']+.003*np.sin(tau)),
            r_cloth=(tracks[:,6:11]-c0)*p['cloth']+c0,
            r_wind=(tracks[:,:6]-w0)*wind+w0)
 base,curl,loop,crimson,rosebud,back,wisp=d.split(S)
 S.base=base
 S.rear.append(('long undersweep',back,pixels(rear),(84,0,0,89)))
 S.parts.append(('red ribbon',crimson,pixels(red),edge))
 S.parts.append(('rose streamer',rosebud,pixels(rose),(0,0,0,64)))
 rest=curve.strip(angles[0],arc,0)*.5
 poses=np.array([curve.strip(k,arc,wind) for k in angles])*.5
 # Contact shadow follows the curl on the tunic.
 shade=curl.copy();shade[:,:,:3]=[71,19,42]
 shade[:,:,3]=np.rint(curl[:,:,3]*.134*sm(404,515,d.Y))
 S.warps={'painted curl':(rest,poses),'curl shade':(rest,poses+sm(404,515,rest[:,:,1:]*2)*np.array([2.1,2.9],'f4'))}
 S.parts.append(('curl shade',shade,None,free))
 S.parts.append(('painted curl',curl,None,free))
 S.parts.append(('long sweep',loop,pixels(sweep),(27,0,0,0)))
 S.parts.append(('crown wisp',wisp,pixels(plume),free))
 lip(S,583,290,13,.55)
 eye(S,[(536,181),(542,166),(552,164),(582,178),(601,198),(595,219),(577,239),(558,232),(541,223),(537,211)],
 [(541,172),(571,176),(600,202)],55,['e7c9bb','fff6f1'],'351f28',width=1.13,pupil=(566,206,23,25),rim=3.,span=.82,hair=[14])
 eye(S,[(634,276),(636,247),(646,233),(657,232),(689,244),(710,262),(714,278),(696,291),(670,304),(653,296)],
 [(637,245),(674,239),(712,271)],47,['ffede3','b17870'],'321c28',width=1.15,outer=1,pupil=(668,271,24,23),rim=3.5,span=.86,hair=[14])
 # Restore the uninterrupted pigment of the fringe above both eyelids.
 # The source fringe contains the dark arch of the open eye.
 for i,lid in enumerate(S.eyes):
  offset=(lid.v-lid.top)*2
  height=sm(-3,9,offset)
  x,y,w,h=lid.box
  col=lid.hair
  u,v=np.mgrid[:h,:w].astype('f4')
  dy=np.maximum(0.,offset+9.)
  dX=v+dy*(.26 if i==0 else .46)
  dY=u-dy*.83
  color=cv.remap(S.base[:,:,:3],(dX+x).astype('f4'),(dY+y).astype('f4'),cv.INTER_LINEAR)
  cap=np.minimum(color.astype('f4'),[160,131,126])
  weight=sm(-6,3,offset)*sm(88,52,col.mean(2))*.88
  lid.hair=col*(1-weight[:,:,None])+cap*weight[:,:,None]
  lid.cover=cv.GaussianBlur(lid.cover,(0,0),.46)
 from eyelight import silk
 for lid in S.eyes:silk(lid,1.18,1.16,1.22)
