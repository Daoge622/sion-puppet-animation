"""Non-uniform gain on free ends, after parent motion.
Plain JSON profile. No drift between the last frame and the next gust."""
import numpy as np
from motion import N
WIND=('wind','tip','bow','trail','back','late')
HEM=('dress','hem','puff','cuff','silk')
def base(sig,settings):
 p=settings.get('accent',{})
 if not p:return sig
 for key in ('head','turn','lean','breath'):
  if key in p:sig[key]=sig[key]*float(p[key])
 return sig
def surface(sig,name,settings):
 p=settings.get('accent',{})
 opt=p.get('parts',{}).get(name)
 if opt is None:return sig
 wind,cloth,lag=opt
 # Increase the attack and let the trailing tips settle a few frames later.
 # The spatial weights and root pins still come from each cut's binding.
 out=sig.copy()
 for group,factor in [(WIND,wind),(HEM,cloth)]:
  if factor==1 and lag==0:continue
  for k in group:
   r=sig[k]
   if lag and k in ('tip','late','trail','hem','silk'):
    r=np.roll(r,int(lag))
   out[k]=r*factor
 return out
