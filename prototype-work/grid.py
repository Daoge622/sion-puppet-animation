import cv2 as c,numpy as n
a=c.imread('Puppet_Animation_Project/original/original.png',-1)
a=(a[:,:,:3].astype(float)*(a[:,:,3:]/255)+n.array([125,105,80])*(1-a[:,:,3:]/255)).astype('uint8')
def grid(a,x,y,w,h,s,name):
 b=c.resize(a[y:y+h,x:x+w],None,fx=s,fy=s,interpolation=c.INTER_CUBIC)
 for i in range(0,w,10):
  for j in range(0,h,10):
   c.circle(b,(i*s,j*s),1,(20,150,10),-1)
   if i%50==0 and j%50==0:c.putText(b,str(x+i)+','+str(y+j),(i*s,j*s+11),0,.32,(180,85,23))
 c.imwrite(name+'.png',b)
grid(a,350,250,350,390,3,'chest')
grid(a,500,150,240,180,5,'eye')
grid(a,0,240,430,400,2,'left')
