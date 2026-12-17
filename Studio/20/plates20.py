from native import *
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
 base=art.copy();y,x=Y,X
 # Recover the original jacket behind the lifted curl, including its painted bow.
 plate=layers['bodice'][:,:,:3].copy()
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
   k=j-(36-i)*.509
   if i<18 or 527<=j<=574:
    v=art[int(k):int(k)+2,36].astype('f4');v[:,:3]*=v[:,3:]/255.
    p=v[0]+(k-int(k))*(v[1]-v[0]);p[:3]*=255./max(p[3],.001)
    base[j,i]=np.clip(p.round(),0,255)
 # restore clean alpha along the crossing
 for j in range(526,574):
  for i in range(18):
   if j<570:fly[j,i,3]=int(255*np.clip(16.5+.0017*(j-545)**2-i,0,1))
 for j in range(513,528):
  fly[j,17:30,3]=np.minimum(fly[j,17:30,3],np.uint8(255*np.clip(17.2+.0017*(j-545)**2-np.arange(17,30),0,1)))
 return base,lock,fly

Y,X=np.mgrid[:640,:1024]
def sat(a):return np.clip(a,0,1)
def ramp(a,b,z):
 k=sat((z-a)/(b-a));return k*k*(3-2*k)
def mix(a,b,k):
 return np.rint(a+(b.astype(float)-a)*k[:,:,None]).clip(0,255).astype('uint8')
def interp(v,pts):
 return np.interp(v,*np.array(pts).T)
def left_tail(base):
 a=base.copy()
 l=interp(Y,[(478,388),(490,373),(500,365),(510,360),(520,357),(530,354),(540,351),(550,349),(560,348),(580,348),(600,349),(610,351),(620,353),(630,356),(640,360)])
 r=interp(Y,[(478,405),(490,383),(500,380),(510,377),(520,375),(535,374),(550,375),(560,376),(570,379),(580,381),(592,385),(600,381),(610,376),(620,371),(630,368),(640,366)])
 for y in range(488,640):
  i=int(l[y,0]);j=int(r[y,0])
  v=base[y,:,1].astype(float)
  l[y,:]=i-2+np.argmax(v[i-3:i+3]-v[i-2:i+4])-.5
  r[y,:]=j-3+np.argmin(v[j-3:j+4])+1
 for dat in (l,r):
  q=cv.medianBlur(dat[:,0:1].astype('f'),5)
  dat[:]=cv.GaussianBlur(q,(1,7),1.05)
 mask=sat((X-l+1.2)/1.8)*sat((r-X+1)/1.8)*ramp(489,503,Y)
 a[:,:,3]=np.rint(mask*255)
 # preserve the volume of the underlying cardigan where the band passes across it
 src=base.copy()
 # Extrapolate the pale and dark sides of the same fold in the direction
 # of the weave. The new donor has its ribbon permanently painted in.
 z=ramp(.03,.96,(X-l)/np.maximum(1,r-l))
 left=np.clip(np.rint(l-4).astype(int),0,1023)
 right=np.clip(np.rint(r+4).astype(int),0,1023)
 src[:]=mix(base[Y,left],base[Y,right],z)
 src[:,:,0:3]=cv.GaussianBlur(src[:,:,:3],(7,51),4,12)
 src[:,:,:3]=np.clip(src[:,:,:3].astype(float)-np.exp(-((z-.36)/.3)**2)[:,:,None]*[9,25,16],0,255)
 K=ramp(492,507,Y)*sat((X-l+3)/2)*sat((r-X+3)/2)
 base[:]=mix(base,src,K)
 return a
def right_tail(base):
 a=base.copy()
 u=interp(X,[(530,513),(540,526),(550,554),(560,565),(570,575),(580,581),(590,587),(600,593),(610,597),(620,601),(630,605),(640,611),(650,620),(660,634),(665,640),(680,670)])
 v=interp(X,[(530,539),(540,554),(550,570),(560,585),(570,598),(580,608),(590,616),(600,624),(610,631),(620,634),(630,638),(640,640),(650,650)])
 for x in range(550,666):
  g=base[:,x,1].astype(float)
  i=int(u[0,x]);j=int(v[0,x])
  if i<639:
   ii=np.arange(i-4,min(i+5,640))
   u[:,x]=ii[np.argmax(g[ii-1]-g[ii])]-.55
  if j<641:
   jj=np.arange(j-4,min(j+5,639))
   v[:,x]=jj[np.argmax(g[jj+1]-g[jj])]+.56
 for dat in (u,v):
  dat[:]=cv.GaussianBlur(cv.medianBlur(dat[:1].astype('f'),5),(5,1),.78)
 v[:,628:]=np.maximum(v[:,628:],636+(X[:,628:]-628)*.5)
 mask=sat((Y-u+.9)/1.8)*sat((v-Y+.95)/1.9)*ramp(541,554,X)
 a[:,:,3]=np.rint(255*mask)
 # roll the dyed edge inward to keep icy background pixels off the moving band
 edge=(X>607)&(mask>.01)&((a[:,:,1]>98)|(a[:,:,0]<145))
 iy=np.clip(np.maximum(u+3,np.minimum(v-3,Y)).astype(int),0,639)
 a[edge,:3]=base[iy[edge],X[edge],:3]
 # reconstruct back hair and jacket behind crossing tail
 body=layers['bodice'].copy()
 body[:,:,3]=np.rint(body[:,:,3]*ramp(620,583,X))
 # Continue the sleeve edge behind the ribbon.
 mm=(Y>u-3)&(Y<v+4)&(X>539)&(X<675)
 k=np.clip((Y-u)/np.maximum(1,v-u),0,1)
 upper=base[np.clip(np.int32(u-5),0,639),X]
 lower=base[np.clip(np.int32(v+4),0,639),X]
 under=mix(upper,lower,k)
 body[mm]=under[mm]
 plate=base.copy()
 xx=np.clip(674+(X-645)*.26+(Y-615)*.13,0,1023).astype(int)
 plate[:,:,:3]=over(art[Y,xx,:3],body)
 use=ramp(579,619,X)*ramp(-2,5,Y-u)
 plate[:,:,:3]=mix(plate[:,:,:3],art[Y,xx,:3],use)
 plate[:,:,3]=np.maximum(plate[:,:,3],np.rint(255*use))
 # Continue a short run of cloth to the small negative space between sleeve and hair.
 xx2=interp(Y,[(586,637),(595,631),(608,621),(621,617),(640,613)])
 use2=ramp(602,610,X)*ramp(654,644,X)*ramp(586,603,Y)*ramp(-4,0,Y-u)
 nc=np.minimum(ramp(-.8,1.1,X-xx2),ramp(-1.,1.2,644.+.14*(Y-600)-X))
 plate[:,:,3]=np.rint(plate[:,:,3]*(1.-use2*nc))
 # reduce the old highlight which had been painted directly beneath the silk
 fy=np.clip(np.rint(u-4).astype(int),0,639)
 blend=ramp(555,571,X)*ramp(629,601,X)*ramp(23,6,Y-u)
 plate[:,:,:3]=mix(plate[:,:,:3],base[fy,X,:3],blend)
 plate[:,:,:3]=mix(plate[:,:,:3],base[:,:,:3],ramp(3,0,Y-u)*ramp(615,630,X)*ramp(644,635,X))
 mask=sat((Y-u+3)/2)*sat((v-Y+3)/2)*ramp(543,557,X)
 base[:]=mix(base,plate,mask)
 return a
def separate_back(b):
 # Preserve the true alpha on the lace scallop. Continue only behind it.
 coat=layers['bodice']
 hair=layers['rear']
 fade=ramp(322,374,Y)*ramp(373,320,X)
 substrate=coat[:,:,3].astype('f4')/255
 t=ramp(.01,.80,cv.dilate(substrate,np.ones((7,7),'uint8')))
 rear=mix(b,hair,t)
 rear[:,:,3]=np.rint(rear[:,:,3]*ramp(313,349,Y)*ramp(355,314,X))
 show=fade*(1.-ramp(.88,1,substrate))
 mixer(b,coat,show)
 # Nothing on the trailing side of the lifted loop belongs on the large sweep.
 return rear
def crown(b):
 top=interp(Y,[(85,504),(95,496),(105,486),(125,465),(155,438),(195,398),(236,369),(269,341),(292,311),(298,300)])
 flag=(X<top)&(Y>85)&(Y<298)&(X>286)
 w=b.copy()
 w[:,:,3]=np.rint(w[:,:,3]*flag*ramp(86,101,Y))
 b[flag&(Y>=105),3]=0
 # Continue the very fine filament past the two pale bands. Restore each
 # crossing by sampling *along* the brushstroke behind the filament.
 center=interp(Y,[(296,294.6),(300,292.87),(305,291.1),(310,289.5),(315,287.9),(320,286.4),(325,284.95),(330,283.5),(335,282.5),(340,281.8),(345,281),(350,280.45),(355,279.82),(360,279.37),(365,279),(370,278.65),(375,278.5),(380,278.65),(385,279.33),(390,280.0),(395,281.02),(400,281.9),(405,283.16),(416,287)])
 dist=abs(X-center)
 zone=(Y>=298)&(Y<409)&(dist<3.1)
 A=sat(1.22-dist)*ramp(414,371,Y)*(.71+.25*ramp(380,298,Y))
 ink=np.stack([213-ramp(316,331,Y)*4,202-ramp(313,335,Y)*16,211-ramp(316,331,Y)*9],axis=-1)
 w[zone,:3]=ink[zone];w[zone,3]=np.rint(255*A[zone])
 slope=interp(Y,[(298,-.38),(327,-.35),(344,-.27),(357,-.5),(370,-.65),(380,-.7),(402,-.73)])
 col=[]
 for shift in (-6,6):
  dx=center+shift-X
  samp=cv.remap(b,(X+dx).astype('f4'),(Y+dx*slope).astype('f4'),cv.INTER_LINEAR)
  col.append(samp)
 b[zone]=mix(col[0],col[1],ramp(-5,5,X-center))[zone]
 return w
def support(b):
 # Preserve the painted scallop and bridge missing lengths of the silk under the curl
 low=interp(Y,[(455,512),(480,515),(508,521),(535,530),(554,541),(566,549)])
 high=interp(Y,[(455,522),(480,532),(508,538),(535,546),(554,552),(566,562)])
 z=(X-low)/(high-low)
 k=sat((X-low+1)/1.6)*sat((high-X+1)/1.6)*ramp(449,469,Y)*ramp(565,542,Y)
 lit=sat((.82-z)*1.75)
 col=np.array([179,98,118])+lit[:,:,None]*np.array([72,95,87])
 col-=np.exp(-(np.minimum(abs(z),abs(z-1))/.072)**2)[:,:,None]*[47,66,55]
 col-=(ramp(519,552,Y)[:,:,None])*[52,74,68]
 b[:,:,:3]=mix(b[:,:,:3],col,k)
 return b
def mend(b):
 # Fold hidden by the old hook. Continue both sloping edges through the covered interval.
 x=X[495:640,430:555].astype(float)
 y=Y[495:640,430:555].astype(float)
 v=b[495:640,430:555,:3]
 edge=498.-.164*(y-528)
 z=x-edge
 coat=np.array([178.,135.,119.])-(y[:,:,None]-560)*[.143,.174,.129]
 coat+=np.exp(-((z[:,:,None]+6+.11*(y[:,:,None]-524))/3.4)**2)*ramp(569,521,y)[:,:,None]*[79,125,136]
 coat-=np.exp(-((z[:,:,None]+2)/3.7)**2)*[23,30,21]
 silk=np.array([146.,69.,79.])+np.exp(-((z[:,:,None]-8)/13)**2)*[38,44,43]
 silk+=np.exp(-((z[:,:,None]-6-.019*(y[:,:,None]-565))/3.9)**2)*[60,113,109]
 silk-=np.exp(-((z[:,:,None]-26+.055*(y[:,:,None]-550))/5)**2)*[15,9,9]
 col=mix(coat,silk,ramp(-.6,1.7,z))
 col=col.astype(float)-np.exp(-((z[:,:,None]+.25)/.69)**2)*[36,41,31]
 alpha=ramp(519,545,y)*ramp(616,596,y)*ramp(-26,-12,z)*ramp(40,25,z)*ramp(13,3,x-520-.31*(y-499))
 v[:]=mix(v,col,alpha)
 # residue of the original flyaway below the curl
 m=shape((436,615),(455,634,495,628,507,597),(510,601),(492,633,454,636,434,617))
 b[:,:,:3]=cv.inpaint(b[:,:,:3],m,3,cv.INPAINT_NS)
 return b
def fine(f):
 # join the clipped flyaway to the top surface
 join=shape((110,346),(139,346,145,348,174,346),(166,349),(148,351,132,347,110,348))
 join=np.minimum(join,np.uint8(220))
 ink=np.dstack([np.full_like(join,u) for u in [185,151,161]])
 k=(1-f[:,:,3]/255.)*(join/255.)
 f[:,:,:3]=np.uint8(np.clip((f[:,:,:3]*(f[:,:,3:]/255.)+ink*k[:,:,None])/np.maximum(.0001,(f[:,:,3]/255.+k)[:,:,None]),0,255))
 f[:,:,3]=np.rint(f[:,:,3]+255*k)
 return f
def split(S):
 global art,layers
 art=S.base.copy()
 layers={'bodice':part(S,1),'rear':part(S,0)}
 w=crown(art)
 b,h,f=construct()
 red=left_tail(b);rose=right_tail(b)
 rear=separate_back(b)
 return [support(mend(b)),h,fine(f),red,rose,rear,w]
