from render import *
v=Path('motion.vert').read_text().replace('out vec2 uv;','out vec2 uv; out vec2 displaced;').replace('gl_Position=','displaced=pos+d;gl_Position=')
p=ctx.program(vertex_shader=v,varyings=['displaced'])
p['guides']=1;guides.use(1)
fb=buffer((16,16));fb.use()
records=[]
for i,(x,y,w,h,s) in enumerate([(0,0,1024,640,4),(400,320,160,320,2),(0,232,364,392,4)]):
 a=np.mgrid[y:y+h+1:s,x:x+w+1:s][::-1].transpose(1,2,0).copy().astype('f4')
 vao=ctx.vertex_array(p,[(ctx.buffer(a.tobytes()),'2f','pos')])
 out=ctx.buffer(reserve=a.nbytes)
 p['part']=i
 lo=1.;hi=1.
 for f in range(720):
  for k,t in pose(f).items():
   if k in p:p[k]=t
  vao.transform(out,mode=gl.POINTS,vertices=a.size//2)
  q=np.frombuffer(out.read(),'f').reshape(a.shape)
  dx=q[:,1:]-q[:,:-1];dy=q[1:]-q[:-1]
  for l,r in [(dx[:-1],dy[:,:-1]),(dx[1:],dy[:,1:])]:
   jac=(l[:,:,0]*r[:,:,1]-l[:,:,1]*r[:,:,0])/(s*s)
   lo=min(float(jac.min()),lo);hi=max(float(jac.max()),hi)
 records.append(dict(part=i,minimum=lo,maximum=hi))
print(records)
Path('tests/area.json').write_text(json.dumps(records,indent=2))
