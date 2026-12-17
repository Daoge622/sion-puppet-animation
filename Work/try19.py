from eyelight import silk
import cv2 as cv, numpy as np
from motion import sm
for a in S.eyes:
 silk(a,1.25,1.16,1.12)
 # Widen coverage by one ink pixel at the lower edge.
 k=sm(a.depth*.28,a.depth*.71,a.v)*sm(1.,.77,abs(a.u))
 hi=cv.dilate(a.mask,np.ones((5,5),'uint8'))
 a.mask=np.maximum(a.mask,hi*k)
