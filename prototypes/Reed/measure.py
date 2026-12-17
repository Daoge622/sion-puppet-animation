from render import *
src=Path('motion.vert').read_text().replace('out vec2 uv;','out vec2 uv; out vec2 displaced;').replace('gl_Position=','displaced=pos+d;gl_Position=')
pp=ctx.program(vertex_shader=src,varyings=['displaced'])
fb=ctx.simple_framebuffer((16,16));fb.use()
points=[(0,'cuff',[140,600]),(0,'sleeve',[626,518]),(3,'ribbon_left',[364,608]),(4,'ribbon_right',[608,612]),(2,'sweep',[40,432]),(1,'curl',restUV[187,8].tolist()),(1,'curl_mid',restUV[139,8].tolist()),(0,'brow',[572,170])]
traces={}
for i,name,xy in points:
 bend=ctx.buffer(reserve=8)
 vs=ctx.vertex_array(pp,[(ctx.buffer(np.array(xy,dtype='f4').tobytes()),'2f','pos'),(bend,'2f','bent')])
 buf=ctx.buffer(reserve=8)
 pp['part']=i
 def sample(f):
  for k,v in pose(f).items():
   if k in pp:pp[k]=v
  if i==1:bend.write(strip(keys[f],arc,settings['wind'])[187 if name=='curl' else 139,8].tobytes())
  vs.transform(buf,mode=gl.POINTS,vertices=1)
  return np.frombuffer(buf.read(),'f4')
 a=np.array([sample(f) for f in range(N)])
 traces[name]=dict(point=xy,span=np.ptp(a,axis=0).tolist(),peak_step=float(np.linalg.norm(np.roll(a,-1,0)-a,axis=1).max()),loop_step=float(np.linalg.norm(a[-1]-a[0])))
print(traces)
Path('tests/amplitude.json').write_text(json.dumps(traces,indent=2))
