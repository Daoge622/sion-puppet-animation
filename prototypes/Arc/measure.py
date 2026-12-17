import sys,os
from pathlib import Path
folder=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
sys.path.insert(0,str(folder))
from render import *
src=Path('motion.vert').read_text().replace('out vec2 uv;','out vec2 uv; out vec2 displaced;').replace('gl_Position=','displaced=d;gl_Position=')
pp=ctx.program(vertex_shader=src,varyings=['displaced'])
old='guides' in pp
if old:pp['guides']=1;guides.use(1)
fb=ctx.simple_framebuffer((16,16));fb.use()
def probe(i,xy):
 vs=ctx.vertex_array(pp,[(ctx.buffer(np.array(xy,dtype='f4').tobytes()),'2f','pos')])
 buf=ctx.buffer(reserve=8)
 pp['part']=i
 def sample(f,w):
  for k,v in (pose(f)|dict(wind=w)).items():
   if k in pp:pp[k]=v
  vs.transform(buf,mode=gl.POINTS,vertices=1)
  return np.frombuffer(buf.read(),'f4')
 a=np.array([sample(f,1.)-sample(f,0.) for f in range(720)])
 return dict(max_wind_offset_px=float(np.linalg.norm(a,axis=1).max()),x_range=float(np.ptp(a[:,0])),y_range=float(np.ptp(a[:,1])),at_2s=a[120].tolist())
report={}
for i,name,xy in [(0,'cuff',[140,600]),(3,'ribbon_left',[364,608]),(4,'ribbon_right',[608,612]),(2,'sweep',[40,432]),(1,'curl',[476,598])]:
 report[name]=probe(0 if old and i>=3 else i,xy)
print(json.dumps(report))
Path(__file__).resolve().parent.joinpath('tests',folder.name+'.json').write_text(json.dumps(report,indent=2))