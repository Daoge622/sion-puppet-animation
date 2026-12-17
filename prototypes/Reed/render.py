from wardrobe import *
from timing import bake,N
from lock import strip
track,keys,arc=bake()
import moderngl as gl,math,sys,time,subprocess
Path('tests').mkdir(exist_ok=True)
settings=json.load(open('controls.json'))
ctx=gl.create_standalone_context()
def prog(v,f):return ctx.program(vertex_shader=Path(v).read_text(),fragment_shader=Path(f).read_text())
P=prog('motion.vert','art.frag')
def tex(a):
 t=ctx.texture((a.shape[1],a.shape[0]),a.shape[2],a.tobytes())
 t.repeat_x=t.repeat_y=False
 return t
def premul(a):
 a=a.copy();a[:,:,:3]=(a[:,:,:3]* (a[:,:,3:]/255)).round();return tex(a)
parts=list(map(premul,split()))
def mesh(rect,step):
 x,y,w,h=rect
 a=np.mgrid[y:y+h+1:step,x:x+w+1:step][::-1].transpose(1,2,0).copy().astype('f4')
 n=a.shape[1]; ids=np.arange(a.size//2,dtype='i4').reshape(a.shape[:2])[:-1,:-1]
 faces=ids[:,:,None]+np.array([0,1,n,n,1,n+1],dtype='i4')
 return ctx.vertex_array(P,[(ctx.buffer(a.tobytes()),'2f','pos')],ctx.buffer(faces.tobytes()))
regions=[(0,0,1024,640,4),(400,320,160,320,2),(0,232,364,392,4),(310,480,110,160,2),(512,500,180,140,2),(0,304,380,336,4),(272,76,240,204,2)]
meshes=[mesh(row[:4],row[4]) for row in regions]
restUV=strip(keys[0],arc,0)
ribbon=ctx.buffer(reserve=restUV.nbytes,dynamic=True)
n=restUV.shape[1]
ids=np.arange(restUV.size//2,dtype='i4').reshape(restUV.shape[:2])[:-1,:-1]
idx=ids[:,:,None]+np.array([0,1,n,n,1,n+1],dtype='i4')
meshes[1]=ctx.vertex_array(P,[(ctx.buffer(restUV.tobytes()),'2f','pos'),(ribbon,'2f','bent')],ctx.buffer(idx.tobytes()))
def smooth(x):
 x=min(1,max(x,0));return x*x*(3-2*x)
def pose(f):
 s=f%N/60;t=s*math.pi*120/N
 b=0
 for start,down,hold,up in settings['blinks']:
  b+=smooth((s-start)/down)-smooth((s-start-down-hold)/up)
 g=sum(v*(smooth((s-a)/.19)-smooth((s-bb)/.24)) for a,bb,v in settings['looks'])
 u=track[int(f)%N].tolist()
 return dict(lift=u[:4],drag=u[4:8],trim=u[8:],cloth=settings.get('cloth',1.),t=t,blink=b,gaze=g,smile=smooth((s-4.6)/1.7)-smooth((s-7.5)/2.2),wind=settings['wind'],life=settings['life'])
def puppet(f,fb,debug=0,override={}):
 fb.use();fb.clear();ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA

 for k,v in (pose(f)|override|dict(debug=debug)).items():P[k]=v
 ribbon.write(strip(keys[int(f)%N],arc,override.get('wind',settings['wind'])).tobytes())
 for i in (5,0,3,4,1,2,6):
  m=meshes[i]
  P['part']=i;parts[i].use(0)
  if i==1:
   P['shade']=1;m.render();P['shade']=0
  m.render()
 ctx.disable(gl.BLEND)
def readfb(fb):
 return np.frombuffer(fb.read(components=4),np.uint8).reshape(fb.height,fb.width,4)
def flat(a,bg=(75,100,124)):
 return np.clip(a[:,:,:3]+(1-a[:,:,3:]/255)*np.array(bg),0,255).astype(np.uint8)
def save(path,a):cv.imwrite(str(path),cv.cvtColor(a,cv.COLOR_RGB2BGR))
Q=prog('stage.vert','stage.frag')
tri=ctx.vertex_array(Q,[])
def buffer(size):return ctx.framebuffer([ctx.texture(size,4)])
def stage(src,target):
 target.use();src.color_attachments[0].use(0);tri.render(vertices=3)
def sample():
 a=buffer((2048,1280));b=buffer(a.size)
 for f in [0,35,55,81,100,124,145,170]:
  puppet(f,a);stage(a,b)
  v=readfb(b)
  cv.imwrite('tests/p%d.png'%f,cv.cvtColor(cv.resize(v,(1024,640),interpolation=cv.INTER_AREA),cv.COLOR_RGBA2BGRA))
  cv.imwrite('tests/d%d.png'%f,cv.cvtColor(v[800:,120:1400],cv.COLOR_RGBA2BGRA))
if __name__=='__main__' and sys.argv[1]=='sample':sample()
def movie(kind):
 size={'4K':(3840,2400),'HD':(1920,1200),'mesh':(1280,800),'watch':(1280,800)}[kind]
 a,b=buffer(size),buffer(size)
 web=kind in ('mesh','watch')
 opts='-c:v libvpx-vp9 -row-mt 1 -threads 6 -deadline realtime -cpu-used 5 -crf 17 -b:v 0 -auto-alt-ref 0 -pix_fmt yuva420p' if web else '-c:v qtrle -pix_fmt argb'
 name='Reed_'+kind+('.webm' if web else '.mov')
 proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size','%dx%d'%size,'-framerate','60','-i','-']+opts.split()+[str(Path('..')/name)],stdin=subprocess.PIPE)
 start=time.time()
 for f in range(N):
  puppet(f,a,int(kind=='mesh'));stage(a,b)
  proc.stdin.write(b.read(components=4))
  if f%180==0:print(kind,f,time.time()-start,flush=True)
 proc.stdin.close()
 if proc.wait():raise RuntimeError(name)
if __name__=='__main__':
 for mode in sys.argv[1:]:
  if mode!='sample':movie(mode)
