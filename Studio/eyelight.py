"""Carry the original pen shading through the boundary of a blink."""
import numpy as np,cv2 as cv
from motion import sm
from eyes import blend
def silk(e,soft=1.,shade=1.,width=1.2):
 # Retain detail across the outside of each restored strand.
 orig=e.orig[:,:,:3].astype('f4')
 radius=max(e.L*.106, .88)
 depth=cv.distanceTransform((e.mask>.25).astype('uint8'),cv.DIST_L2,5)
 above=e.v-e.top
 within=sm(-.2*e.L,.24*e.L,above)
 edge=sm(radius*2.5*soft,0.,depth)*(1-within*.89)
 
 same=sm(140.,43.,np.max(abs(e.skin-orig),axis=2))
 e.skin=blend(e.skin,orig,edge*same*.81)
 # Lift tips in the same warm light as the forehead.
 brightness=orig.mean(2)
 closer=sm(110.,22.,abs(brightness-e.hair.mean(2)))
 e.hair=blend(e.hair,orig,edge*(.6+.4*closer)*shade*.68)
 # Follow light and dark at the root of each point. Soften only across the seam.
 morph=sm(0,max(.45,1.3*soft),depth)
 softness=sm(.18*e.L,-.04*e.L,above)
 tone=sm(62,18,np.max(np.abs(orig-e.hair),axis=2))
 e.hair=blend(e.hair,orig,softness*(1-morph)*(.38+.61*tone))
 e.skin=blend(e.skin,orig,same*softness*(1-morph)*.78)
 # A reflected line inside the lash, aligned to the existing tapered edge.
 radius=max(.55,e.L*.031)
 inner=cv.GaussianBlur(e.cover,(0,0),radius)
 tint=(e.cover-inner)*e.cover
 e.hair=np.clip(e.hair-tint[:,:,None]*[24,23,23],0,255)
 e.cover=cv.GaussianBlur(e.cover,(0,0),min(1.05,max(.41,e.L*.016)))
 e.hair=cv.GaussianBlur(e.hair,(0,0),min(.76,max(.38,e.L*.011)))
 e.stroke*=width

