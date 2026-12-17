"""First-pass rig for new art. Run from the new project directory."""
import json,sys,subprocess,math
from pathlib import Path
import numpy as np, moderngl as gl
from PIL import Image, ImageDraw
from timing import bake,N
cfg=json.loads(Path('binding.json').read_text(encoding='utf-8-sig'))
W,H=cfg['canvas']
layers=sorted([r for r in cfg['layers'] if r['enabled']],key=lambda r:r['z'])
sheet=Image.new('RGB',(800,160*((len(layers)+3)//4)),(59,60,73))
draw=ImageDraw.Draw(sheet)
flat=Image.new('RGBA',(W,H))
for i,r in enumerate(layers):
 im=Image.open(r['file']).convert('RGBA')
 if r['offset'] is not None:flat.alpha_composite(im,tuple(r['offset']))
 im=im.crop(im.getbbox());im.thumbnail((190,133))
 x,y=i%4*200,i//4*160
 sheet.paste(im,(x,y),im);draw.text((x,y+135),r['file']+'  z='+str(r['z']))
sheet.save('parts.png')
if any(r['offset'] is None for r in layers):sys.exit('Fill missing offsets first. See parts.png')
flat.save('rest.png')
def pm(im):
 a=np.asarray(im).astype('f4')/255
 a[:,:,:3]*=a[:,:,3:]
 return a
ref=pm(Image.open('original.png').convert('RGBA'))
err=np.abs(pm(flat)-ref)*255
Image.fromarray(np.clip(err.max(2)*4,0,255).astype('uint8')).save('error_x4.png')
print('Premultiplied RGBA mean absolute errors:',err.mean((0,1)))
if len(sys.argv)==1:sys.exit()
if not cfg['order_confirmed']:sys.exit('Review rest.png and error_x4.png before confirming order.')
track,_,_=bake()
ctx=gl.create_standalone_context()
prog=ctx.program(vertex_shader="""#version 330
in vec2 xy,uv;out vec2 st;
void main(){gl_Position=vec4(xy*2.-1.,0.,1.);st=uv;}
""",fragment_shader="""#version 330
uniform sampler2D img;in vec2 st;out vec4 col;
void main(){col=texture(img,st);}
""")
ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
rig=[]
for r in layers:
 im=Image.open(r['file']).convert('RGBA')
 box=im.getbbox()
 if box is None:continue
 l,t,b,d=box
 im=im.crop((l-2,t-2,b+2,d+2))
 tex=ctx.texture(im.size,4,np.rint(pm(im)*255).astype('u1').tobytes())
 tex.repeat_x=tex.repeat_y=False
 w,h=im.size
 step=max(2,max(W,H)//240)
 nx,ny=[max(2,math.ceil(k/step)+1) for k in (w,h)]
 uv=np.stack(np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny)),2).reshape(-1,2)
 xy=uv*[w,h]+r['offset']+np.array([l-2,t-2])
 ids=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1,None]+[0,1,nx,nx,1,nx+1]
 buf=ctx.buffer(reserve=uv.size*4,dynamic=True)
 vao=ctx.vertex_array(prog,[(buf,'2f','xy'),(ctx.buffer(uv.astype('f4').tobytes()),'2f','uv')],ctx.buffer(ids.astype('i4').tobytes()))
 rig.append((r,xy,tex,vao,buf))
def drawpose(f,fb):
 fb.use();fb.clear()
 for r,xy,tex,vao,buf in rig:
  pos=xy.copy()
  for bend in r['bends']:
   root=np.array(bend['root'])
   axis=np.array(bend['tip'])-root
   length=np.linalg.norm(axis)
   if length<1:raise ValueError(r['id'])
   axis=axis/length
   side=np.array([-axis[1],axis[0]])
   u=(xy-root)@axis
   v=(xy-root)@side
   n=160
   s=np.linspace(0,1,n+1)
   angle=np.zeros_like(s)
   for channel,deg,delay,center,power in bend['keys']:
    angle+=np.radians(deg)*(track[(f-delay)%N,channel]-center)*s**power
   mid=(angle[1:]+angle[:-1])*.5
   def extent(fn):
    return np.interp(u,s*length,np.r_[0,np.cumsum(fn(mid))*length/n])+np.maximum(u-length,0)*fn(angle[-1])
   a=np.interp(u,s*length,angle)
   du=extent(np.cos)-np.maximum(u,0)-v*np.sin(a)
   dv=extent(np.sin)+v*(np.cos(a)-1)
   pos+=du[:,None]*axis+dv[:,None]*side
  buf.write((pos/[W,H]).astype('f4').tobytes())
  tex.use(0);vao.render()
 arr=np.frombuffer(fb.read(components=4),'u1').reshape(fb.height,fb.width,4).copy()
 arr[:,:,:3]=np.minimum(255,np.rint(arr[:,:,:3].astype('f4')*255/np.maximum(arr[:,:,3:],1)))
 return arr
width=int(sys.argv[2]) if len(sys.argv)>2 else W
height=round(width*H/W)
fb=ctx.framebuffer([ctx.texture((width,height),4)])
if sys.argv[1]=='sample':
 for f in [0,35,55,100,124,170,330,500,605,606]:
  Image.fromarray(drawpose(f,fb)).save('pose_%03d.png'%f)
elif sys.argv[1]=='movie':
 cmd=['ffmpeg','-v','error','-n','-f','rawvideo','-pixel_format','rgba','-video_size',f'{width}x{height}','-framerate','60','-i','-','-c:v','qtrle','-pix_fmt','argb',f'pass_{width}.mov']
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
  for f in range(N):proc.stdin.write(drawpose(f,fb).tobytes())
  proc.stdin.close()
  if proc.wait():raise RuntimeError('encode failed')
else:sys.exit('Use sample or movie')
