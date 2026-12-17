from eyelight import silk
for a in S.eyes:silk(a,1.35,1.03,1.38)
a=S.eyes[1]
l,t,w,h=a.box
yy,xx=(np.mgrid[t:t+h,l:l+w]+.5)*.5
x0=np.interp(yy,[110,124,135,149,164,180,200],[199,214,227,243,258,273,291])
x1=np.interp(yy,[110,124,135,149,164,180,200],[224,237,247,259,273,286,303])
x2=np.interp(yy,[110,124,135,149,164,180,200],[238,249,259,271,283,296,311])
edge0=sm(-.38,.42,xx-x0)
edge1=sm(-.62,.56,xx-x1)
edge2=sm(-.64,.57,xx-x2)
rose=sm(133,179,yy)
p=np.array([231,194,166])+(np.array([253,238,221])-np.array([231,194,166]))*rose[:,:,None]
p=p*(1-edge1[:,:,None])+edge1[:,:,None]*np.array([151,91,60])
p=p*(1-edge2[:,:,None])+edge2[:,:,None]*np.array([250,239,215])
p-=np.exp(-((xx-x0)/.84)**2)[:,:,None]*[39,36,29]
p-=np.exp(-((xx-x2)/.82)**2)[:,:,None]*[33,35,28]
# Match the hair highlight across the open eye to the original at both ends.
u=sm(119,136,yy)*sm(183,164,yy)
fade=sm(12,4,xx-x2)*u
p=a.orig[:,:,:3]*(1-fade[:,:,None])+p*fade[:,:,None]
m=sm(-3,0,xx-x0)
a.hair=a.hair*(1-m[:,:,None])+p*m[:,:,None]
a.cover=a.cover*(1-m)+edge0*m
