from render import *
v=Path('motion.vert').read_text().replace('out vec2 uv;','out vec2 uv; out vec2 displaced;').replace('gl_Position=','displaced=pos+d;gl_Position=')
p=ctx.program(vertex_shader=v,varyings=['displaced'])

fb=buffer((16,16));fb.use()
records=[]
for i,(x,y,w,h,s) in enumerate(regions):
 a=np.mgrid[y:y+h+1:s,x:x+w+1:s][::-1].transpose(1,2,0).copy().astype('f4')
 if i==1:a=restUV
 vao=ctx.vertex_array(p,[(ctx.buffer(a.tobytes()),'2f','pos'),(ribbon,'2f','bent')] if i==1 else [(ctx.buffer(a.tobytes()),'2f','pos')])
 out=ctx.buffer(reserve=a.nbytes)
 p['part']=i
 lo=1.;hi=1.
 for f in range(N):
  for k,t in pose(f).items():
   if k in p:p[k]=t
  if i==1:ribbon.write(strip(keys[f],arc,settings['wind']).tobytes())
  vao.transform(out,mode=gl.POINTS,vertices=a.size//2)
  q=np.frombuffer(out.read(),'f').reshape(a.shape)
  if i==1:q=q.reshape(restUV.shape)
  dx=q[:,1:]-q[:,:-1];dy=q[1:]-q[:-1]
  for l,r in [(dx[:-1],dy[:,:-1]),(dx[1:],dy[:,1:])]:
   jac=(l[:,:,0]*r[:,:,1]-l[:,:,1]*r[:,:,0])/(s*s)
   if i==1:
    ddx=a[:,1:]-a[:,:-1];ddy=a[1:]-a[:-1]
    b1,b2=(ddx[:-1],ddy[:,:-1]) if l.ctypes.data==dx.ctypes.data else (ddx[1:],ddy[:,1:])
    jac/=((b1[:,:,0]*b2[:,:,1]-b1[:,:,1]*b2[:,:,0])/(s*s))
   lo=min(float(jac.min()),lo);hi=max(float(jac.max()),hi)
 records.append(dict(part=i,minimum=lo,maximum=hi))
print(records)
Path('tests/area.json').write_text(json.dumps(records,indent=2))
