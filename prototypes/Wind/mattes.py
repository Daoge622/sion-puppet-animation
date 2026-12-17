import numpy as np,cv2 as cv,subprocess
def grab(i):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(i/60),'-i','../Afterglow_RGBA.mov','-frames:v','1','-pix_fmt','bgra','-f','rawvideo','-']),np.uint8).reshape(1200,1920,4)
 return a
def comp(a,b):
 w=a[:,:,3:]/255.
 return (a[:,:,:3]*w+(1-w)*b).astype('uint8')
v=[]
for i,b in [(18,[245,245,245]),(56,[22,18,12]),(112,[109,118,72]),(375,[65,43,82])]:
 a=grab(i);v.append(cv.resize(comp(a,b),(704,440),interpolation=cv.INTER_AREA))
cv.imwrite('tests/mattes.png',np.vstack((np.hstack(v[:2]),np.hstack(v[2:]))))
cv.imwrite('tests/curls.png',np.hstack([grab(i)[800:1190,780:1050,:3] for i in [54,110,268,415]]))

