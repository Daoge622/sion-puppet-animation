"""Reduce the baked lens reflections on the underside of the trailing lock.
Keep the painted glint, line contrast and original alpha."""
import cv2 as cv,numpy as np
from motion import sm
def grade(im):
 tile=im[420:,710:]
 y,x=np.mgrid[420:640,710:1024].astype('f4')+.5
 c=tile[:,:,:3].astype('f4')
 # Estimate the shading field under the coloured lens ghost. The two
 # dark lines and the thin reflected strand crossing it are high frequency.
 a=tile[:,:,3]/255.
 luma=c@np.float32([.32,.52,.16])
 def blur(f,r):return cv.GaussianBlur(f,(0,0),r)
 def hp(f,r):return f-blur(a*f,r)/np.maximum(.001,blur(a,r))
 base=np.interp(x,[750,797,844,890,935,981,1024],[465,482,498,519,541,567,593])
 zone=sm(-.7,6,y-base)*sm(804,823,x)
 # Suppress isolated polygon edges while keeping the crossing ink.
 ghost=np.zeros_like(x)
 for u,v,r in [(827,526,6),(839,534,12),(864,551,10),(969,623,16)]:
  ghost=np.maximum(ghost,sm(r+3,r,np.hypot(x-u,y-v)))
 dt=hp(luma,1.27)*.76+hp(luma,4)*.42
 dt*=1-.84*ghost
 # Sample the broad turn of the strand from dark to reflected light
 # separately from the long white band overhead.
 s=sm(858,1012,x)
 shade=sm(0,41,y-base)*sm(75,37,y-base)
 hi=sm(876,969,x)*sm(549,631,y)
 silk=sm(561,584,y)*sm(891,854,x)
 restore=np.array([113.,78.,80.])+(s[:,:,None]*[18,13,28])+hi[:,:,None]*[9,8,8]-shade[:,:,None]*[9,8,8]+silk[:,:,None]*[10,1,1]
 # Follow the returning hair edge without dimming its white reflection.
 mid=np.interp(x,[809,830,850,875,900,925,950,975,1000,1024],[553,564,573,583,590,598,604,608,611,612])
 w=np.interp(x,[810,875,915,970,1024],[12,9,7,5.6,1])
 stripe=sm(w+.5,w-1.5,abs(y-mid))*sm(871,980,x)
 restore+=stripe[:,:,None]*[45,51,47]
 restore+=dt[:,:,None]
 tile[:,:,:3]=np.rint(c+(np.clip(restore,0,255)-c)*zone[:,:,None])
