import cv2 as cv, numpy as np, json, os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
cv.setNumThreads(3)
def read(p):return cv.cvtColor(cv.imread(str(p),-1),cv.COLOR_BGRA2RGBA)
art=read('original/original.png')
layers={l['id']:read('layers/'+l['file']) for l in json.load(open('layers.json',encoding='utf8'))['layers']}
def shape(start,*curves):
 p=np.array(start); pts=[p]; t=np.linspace(0,1,101)[:,None]
 for c in curves:
  if len(c)==2:pts.append(c)
  else:
   a,b,d=np.array(c).reshape(3,2)
   pts.extend((1-t)**3*p+3*t*(1-t)**2*a+3*t*t*(1-t)*b+t**3*d)
  p=pts[-1]
 m=np.zeros((640*4,1024*4),np.uint8)
 cv.fillPoly(m,[np.int32(np.array(pts)*4+1.5)],255)
 return cv.resize(m,(1024,640),interpolation=cv.INTER_AREA)
# cubic mattes in original pixel space
curl=shape((423,275),(427,340,446,385,478,441),(492,466,519,502,519,530),(517,581,477,582,457,592),(437,600,430,616,434,625),(433,610,442,601,466,603),(505,606,530,596,537,544),(543,500,517,449,506,403),(503,390,501,379,499,360),(495,316,507,295,511,275))
# narrower boundary on the shadowed side
def over(a,b):
 f=b[:,:,3:]/255.;return (a*(1-f)+b[:,:,:3]*f).round().astype('uint8')
def construct():
 base=art.copy()
 # Exclude the disconnected yellow sliver in the transparent margin.
 # Keep both the painted silhouette and the separate flyaway intact.
 _,labels,stats,_=cv.connectedComponentsWithStats((base[:,:,3]>0).astype('uint8'))
 for i,rect in enumerate(stats):
  if tuple(rect[:4])==(809,605,27,23):base[labels==i]=0
 patch=np.zeros_like(art[:,:,3]);patch[556:571,765:775]=255
 patch[art[:,:,3]>254]=0
 base[:,:,:3]=cv.inpaint(base[:,:,:3],patch,3,cv.INPAINT_NS)
 base[patch>0,3]=255
 # support plate from clothing and ribbon stack
 plate=art[:,:,:3].copy()
 for k in ['body_and_clothes','cloth_ribbon_R','cloth_ribbon_L','cloth_ribbon_bow']:plate=over(plate,layers[k])
 y,x=np.mgrid[:640,:1024]
 m=cv.dilate(curl,np.ones((3,3),np.uint8))
 m[y<375]=0
 clean=cv.inpaint(art[:,:,:3],m,4,cv.INPAINT_NS)
 w=np.clip((cv.distanceTransform(m,cv.DIST_L2,5)-3)/7,0,1)[:,:,None]*np.clip((570-y)/25,0,1)[:,:,None]
 clean=clean*(1-w)+plate*w
 base[m>0,:3]=clean[m>0]
 lock=art.copy();lock[:,:,3]=curl
 lock[:350,:,3]=0
 fade=np.clip((y-378)/20,0,1)[:,:,None]

 base[:400,:,:3]=np.rint(art[:400,:,:3]*(1-fade[:400])+base[:400,:,:3]*fade[:400])
 lock[:,:,3]=np.rint(cv.GaussianBlur(curl,(3,3),.48)*np.clip((y-355)/20,0,1))
 # Sweeping foreground loop; extend the occluded diagonal lock via texture coordinates
 band=shape((0,290),(227,250),(346,247),(354,312),(218,380),(112,441),(46,502),(20,526),(15,533),(15,560,18,587,28,606),(24,608),(0,587))
 band[:274]=0;band[:525,0]=band[:525,1];fly=art.copy();fly[:,:,3]=np.rint(art[:,:,3]*(band/255.))
 base[(band>0)&(x<320)]=0
 base[(x>=320)&(x<345)&(y>262)&(y<311)]=art[(x>=320)&(x<345)&(y>262)&(y<311)]
 fly[:,:,3]=np.rint(fly[:,:,3]*np.clip((343-x)/16,0,1))
 for i in range(21):
  for j in range(510,583):
   if j<525 and i>17:continue
   k=int(round(j-(36-i)*.509))
   if i<18 or 527<=j<=574:base[j,i]=art[k,36]
 # restore clean alpha along the crossing
 for j in range(526,574):
  for i in range(18):
   if j<570:fly[j,i,3]=int(255*np.clip(16.5+.0017*(j-545)**2-i,0,1))
 for j in range(513,528):
  fly[j,17:30,3]=np.minimum(fly[j,17:30,3],np.uint8(255*np.clip(17.2+.0017*(j-545)**2-np.arange(17,30),0,1)))
 return base,lock,fly
if __name__=='__main__':
 for i,a in enumerate(construct()):
  v=over(np.full_like(art[:,:,:3],140),a)
  cv.imwrite('tests/l%d.png'%i,cv.resize(v[320:,400:570,::-1],(510,960)))


