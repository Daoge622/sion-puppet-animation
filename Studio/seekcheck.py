"""Nonlinear editing test. Open-eye texture must not depend on playback history.
Also report fixed body landmarks under wind and cloth only, in source pixels.
Run: python seekcheck.py 36 37 39 42 49 51 52
"""
from puppet import *
from hashlib import sha256
def check(k):
 s=Scene(k)
 size=s.dims('HD')
 def digest(f):
  return sha256(s.frame(int(f),size)).digest()
 points=[0,50,119,460,605]
 start=[digest(i) for i in points]
 for channel in ['blink','blink2']:
  if s.sig[channel].max()>0:digest(s.sig[channel].argmax())
 assert digest(606)==start[0],(k,'reopening differs from initialization')
 for i,d in reversed(list(zip(points,start))):
  assert digest(i)==d,(k,i,'depends on playback order')
 s.release()
 print(k,'seek OK',flush=True)
 pts={'51':[(178,2280),(740,2360),(1441,2255),(589,3068)],
      '52':[(390,1090),(568,1134),(1124,1105),(1288,1180),(876,755)]}.get(k,[])
 if not pts:return
 s=Scene(k,{'life':0,'looks':[],'blinks':[],'partner':[]})
 m=s.surfaces[0]
 for x,y in pts:
  j,i=np.unravel_index(np.sum((m.rest*2-[x,y])**2,-1).argmin(),m.rest.shape[:2])
  idx=(m.rest.shape[1]*j+i)*2
  v=(m.mat@m.weights[:,idx:idx+2])*2.
  print('body', (x,y), round(float(np.linalg.norm(np.ptp(v,axis=0))),2),'px',flush=True)
 s.release()
if __name__=='__main__':
 initctx()
 for k in sys.argv[1:] or '36 37 39 42 49 51 52'.split():check(k)
