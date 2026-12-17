import portrait as p
edge=(0,101,0,166)
step=3
def common(F):p.parent(F,True)
def main(F):p.blouse(F,True)
def prepare(S):
 p.fans(S,True)
 # Tiny original mouth from ev153d01. Keep both the plate and the new
 # skin tone. Transfer the short painted line, excluding its surround.
 if S.settings.get("restore_mouth",True):
  import cv2 as cv,numpy as np
  from PIL import Image
  ref=np.asarray(Image.open(S.path/'ev153d01_lip.png')).astype('f4')
  skin=ref[[3,4,11,12]].mean(0)
  ink=np.clip(skin[None,:,:]-ref,0,255)
  ink[:5]=0;ink[10:]=0;ink[:,:5]=0;ink[:,15:]=0
  ink=np.maximum(0,ink-1.)
  ink=cv.resize(ink,(40,32),interpolation=cv.INTER_CUBIC)
  tile=S.base[502:534,1114:1154,:3]
  tile[:]=np.clip(np.rint(tile.astype('f4')-np.maximum(ink,0)*1.17),0,255)
 S.eye([(447,191),(468,175),(487,170),(513,171),(521,182),(525,218),(500,232),(481,234),(461,218)],
  [(450,195),(478,176),(516,178)],40,['dcb9a9','fff4e8'],'301e27',
  pupil=(489,201,26,24),hair=[18],rim=2.1,span=.83,offset=.075)
 S.eye([(577,164),(597,144),(633,136),(654,146),(647,192),(636,200),(594,200),(586,177)],
  [(579,168),(614,144),(650,150)],42,['ffeadd','fff6ef'],'2c1925',
  pupil=(618,170,26,25),hair=[18],rim=2.1,span=.8,outer=1,offset=.065)
