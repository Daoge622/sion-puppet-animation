import json,numpy as np
# Integrate at 240 Hz. Each driven joint feels pressure, elastic torque,
# viscous drag and a fraction of its parent's angular displacement.
def bake():
 rate=240; n=12*rate
 keys=np.array(json.load(open('gusts.json')))
 s=np.arange(n)/rate
 i=np.searchsorted(keys[:,0],s,side='right')-1
 t=(s-keys[i,0])/(keys[i+1,0]-keys[i,0])
 force=keys[i,1]+(keys[i+1,1]-keys[i,1])*t*t*(3-2*t)
 def joint(load,hz,zeta,delay):
  w=2*np.pi*hz;dt=1/rate
  q=v=0.;a=np.empty(n)
  for j,p in enumerate(np.tile(np.roll(load,round(delay*rate)),4)):
   v+=dt*(w*w*(p-q)-2*zeta*w*v)
   q+=dt*v
   a[j%n]=q
  return a
 # Deterministic broad and fine disturbances, strongest while wind is sustained
 rng=np.random.default_rng(117)
 def eddies(count):
  knots=rng.normal(0,1,count)
  return np.interp(s,np.linspace(0,12,count+1),np.r_[knots,knots[0]])
 small=force*(.12*eddies(42)+.06*eddies(81))
 root=joint(force+.22*small,1.8,.85,.035)
 mid=joint(.54*root+.46*force,1.19,.65,.065)
 tip=joint(.53*mid+.47*force,.94,.51,.12)
 back=joint(.6*root+.4*force,.82,.78,.095)
 front=joint(force+small*.55,1.19,.56,.025)
 hook=joint(.68*front+.32*force,1.02,.54,.06)
 sleeve=joint(force+.4*small,1.28,.83,.08)
 cuff=joint(.36*sleeve+.64*force+small,1.72,.53,.13)
 loose=joint(force+1.3*small,2.05,.49,.045)
 far=joint(.3*front+.7*force-.8*small,1.46,.51,.115)
 fine=joint(force+.83*small,2.5,.58,.022)
 return np.stack([root,mid,tip,back,front,hook,sleeve,cuff,loose,far,fine,force],1)[::4].astype('f')
if __name__=='__main__':
 a=bake()
 for i in range(0,720,30):print(i,a[i].round(2))
