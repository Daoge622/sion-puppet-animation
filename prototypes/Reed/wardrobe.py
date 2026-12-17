from rig import *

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
 src=layers['body_and_clothes']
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
 body=layers['body_and_clothes']
 plate=base.copy()
 xx=np.clip(674+(X-645)*.26+(Y-615)*.13,0,1023).astype(int)
 plate[:,:,:3]=over(art[Y,xx,:3],body)
 # reduce the old highlight which had been painted directly beneath the silk
 fy=np.clip(np.rint(u-4).astype(int),0,639)
 blend=ramp(555,571,X)*ramp(629,601,X)*ramp(23,6,Y-u)
 plate[:,:,:3]=mix(plate[:,:,:3],base[fy,X,:3],blend)
 plate[:,:,:3]=mix(plate[:,:,:3],base[:,:,:3],ramp(3,0,Y-u)*ramp(615,630,X)*ramp(644,635,X))
 mask=sat((Y-u+3)/2)*sat((v-Y+3)/2)*ramp(543,557,X)
 base[:]=mix(base,plate,mask)
 return a
def separate_back(b):
 edge=interp(Y,[(400,294),(418,297),(430,302),(440,306),(444,307),(450,301),(460,295),(470,287),(480,279),(490,270),(500,259),(510,247),(520,235),(530,216),(540,197),(550,181),(560,169),(570,156),(580,146),(585,140),(590,128),(606,123),(615,125),(640,84)])
 keep=sat((X-edge+1.25)/2.5)
 keep=np.where(Y>=584,sat((X-106)/17),keep)
 fade=ramp(354,388,Y)*ramp(357,306,X)
 rear=b.copy()
 donor=layers['hair_back_flow_L']
 region=sat((X-edge+3)/3)*ramp(430,458,Y)
 rear=mix(rear,donor,region)
 rear[:,:,3]=np.rint(rear[:,:,3]*ramp(320,355,Y)*ramp(369,335,X)*ramp(65,32,X-edge))
 # Continue the rear strand behind the frill along its tangent
 cut=(Y>=558)&(X>=104)&(X<214)
 yy=np.minimum(Y,558)
 xx=np.clip(np.rint(X+.86*(Y-yy)-.011*(Y-yy)**2).astype(int),0,1023)
 smooth=cv.remap(rear,(X+.86*(Y-yy)-.011*(Y-yy)**2).astype("f"),yy.astype("f"),cv.INTER_LINEAR)
 rear[cut]=smooth[cut]
 rear[(Y>=578)&(X>=99)&(X<=104),3]=0
 rear[(Y>625)&(X>87)&(X<100),3]=0
 keep=np.where((Y>=583)&(X>=104),1.,keep)
 keep=np.where((Y>=623)&(X>=86),1.,keep)
 rear[(Y>570)&(X>100)&(X<111),3]=0
 rear[(Y>610)&(X>=85)&(Y+.54*X>677),3]=0
 b[:,:,3]=np.rint(b[:,:,3]*(1.-fade*(1.-keep)))
 return rear
def crown(b):
 # The fine strand leaves the crown at x=490. Split in the clear gap.
 top=interp(Y,[(85,504),(95,496),(105,486),(125,465),(155,438),(195,398),(236,369),(269,341)])
 flag=(X<top)&(Y>85)&(Y<271)&(X>286)
 w=b.copy()
 w[:,:,3]=np.rint(w[:,:,3]*flag*ramp(86,101,Y))
 b[flag&(Y>=105),3]=0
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
def split():
 b,h,f=construct()
 red=left_tail(b);rose=right_tail(b)
 return [support(mend(b)),h,fine(f),red,rose,separate_back(b),crown(b)]
if __name__=='__main__':
 b,h,f,r,s,m,w=split()
 def card(a):return over(np.full_like(art[:,:,:3],[45,104,120]),a)[460:,310:690]
 c=np.vstack([card(b),over(card(r),s[460:,310:690]),over(over(card(b),r[460:,310:690]),s[460:,310:690])])
 cv.imwrite('tests/plate.png',cv.resize(c[:,:,::-1],(950,1350)))

