from rig import *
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
parts=list(map(premul,construct()))
guides=tex(np.stack([cv.GaussianBlur(layers[k][:,:,3],(0,0),14) for k in ['cloth_ribbon_R','cloth_ribbon_L','hair_back_flow_L','hair_front_bangs']],2))
P['guides']=1
def mesh(rect,step):
 x,y,w,h=rect
 a=np.mgrid[y:y+h+1:step,x:x+w+1:step][::-1].transpose(1,2,0).copy().astype('f4')
 n=a.shape[1]; ids=np.arange(a.size//2,dtype='i4').reshape(a.shape[:2])[:-1,:-1]
 faces=ids[:,:,None]+np.array([0,1,n,n,1,n+1],dtype='i4')
 return ctx.vertex_array(P,[(ctx.buffer(a.tobytes()),'2f','pos')],ctx.buffer(faces.tobytes()))
meshes=[mesh((0,0,1024,640),4),mesh((400,320,160,320),2),mesh((0,232,364,392),4)]
def smooth(x):
 x=min(1,max(x,0));return x*x*(3-2*x)
def pose(f):
 s=f%720/60;t=s*math.pi/6
 b=0
 for start,down,hold,up in settings['blinks']:
  b+=smooth((s-start)/down)-smooth((s-start-down-hold)/up)
 g=sum(v*(smooth((s-a)/.19)-smooth((s-bb)/.24)) for a,bb,v in settings['looks'])
 return dict(t=t,blink=b,gaze=g,smile=smooth((s-4.6)/1.7)-smooth((s-8.)/2.5),wind=settings['wind'],life=settings['life'])
def puppet(f,fb,debug=0,override={}):
 fb.use();fb.clear();ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
 guides.use(1)
 for k,v in (pose(f)|override|dict(debug=debug)).items():P[k]=v
 for i,m in enumerate(meshes):
  P['part']=i;parts[i].use(0);m.render()
 ctx.disable(gl.BLEND)
def readfb(fb):
 return np.frombuffer(fb.read(components=4),np.uint8).reshape(fb.height,fb.width,4)
def flat(a,bg=(75,100,124)):
 return np.clip(a[:,:,:3]+(1-a[:,:,3:]/255)*np.array(bg),0,255).astype(np.uint8)
def save(path,a):cv.imwrite(str(path),cv.cvtColor(a,cv.COLOR_RGB2BGR))
if __name__=='__main__' and sys.argv[1]=='test':
 fb=ctx.simple_framebuffer((2048,1280),components=4)
 arr=[]
 for b in [0,.38,.7,1]:
  puppet(0,fb,override=dict(blink=b,life=0,wind=0))
  arr.append(flat(readfb(fb)[290:650,1010:1460]))
 save('tests/eyes.png',np.vstack([np.hstack(arr[:2]),np.hstack(arr[2:])]))
 for f in [0,57,140,201,327,460,588,669]:
  puppet(f,fb)
  save('tests/t%d.png'%f,cv.resize(flat(readfb(fb)),(1024,640),interpolation=cv.INTER_AREA))
from garden import garden
Q=prog('stage.vert','stage.frag')
tri=ctx.vertex_array(Q,[])
Q['garden']=2;Q['dust']=3
def background():
 path=Path('garden.png')
 if not path.exists():save(path,garden())
 return tex(cv.cvtColor(cv.imread(str(path)),cv.COLOR_BGR2RGB))
def flecks():
 rng=np.random.default_rng(343);a=np.zeros((1280,2048,2),'uint8')
 for ch in [0,1]:
  b=np.zeros(a.shape[:2],'uint8')
  for i in range(37 if ch==0 else 8):
   cv.circle(b,(rng.integers(10,2034),rng.integers(10,1270)),rng.integers(1,5) if not ch else rng.integers(4,10),int(rng.integers(60,215)), -1)
  a[:,:,ch]=cv.GaussianBlur(b,(0,0),2 if not ch else 6)
 t=tex(a);t.repeat_x=t.repeat_y=True;return t
def stage(f,src,target,mode):
 target.use()
 src.color_attachments[0].use(0)
 if mode in (0,3):sky.use(2);dust.use(3)
 Q['mode']=mode;Q['t']=pose(f)['t'];tri.render(vertices=3)
def buffer(size):return ctx.framebuffer([ctx.texture(size,4)])
if __name__=='__main__' and sys.argv[1] in ['look','film','wide']:
 sky=background();dust=flecks()
 if sys.argv[1]=='look':
  a,b=buffer((2048,1280)),buffer((1536,960))
  puppet(303,a);stage(303,a,b,0);save('tests/scene.png',readfb(b)[:,:,:3])
def encoder(size,name,opts):
 return subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size','%dx%d'%size,'-framerate','60','-i','-']+opts.split()+[str(Path('..')/name)],stdin=subprocess.PIPE)
mp4='-vf scale=out_color_matrix=bt709 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -threads 6 -preset veryfast -crf 9 -x264-params aq-mode=3:deblock=-1,-1 -pix_fmt yuv420p -movflags +faststart'
def output(mode,n=720):
 size={'wide':(1920,1080),'film':(3840,2400),'alpha':(1920,1200),'inspect':(1920,1200)}[mode]
 a,b=buffer((1920,1200) if mode=="wide" else size),buffer(size)
 proc=encoder(size,{'wide':'Afterglow_FHD.mp4','film':'Afterglow_4K.mp4','alpha':'Afterglow_RGBA.mov','inspect':'Rig_check.mp4'}[mode],'-c:v qtrle -pix_fmt argb' if mode=='alpha' else mp4)
 start=time.time()
 for f in range(n):
  puppet(f,a)
  if mode=='inspect':
   # 4 panels, mesh, stage, eyelids and ribbon
   stage(f,a,b,2)
   frame=readfb(b)
   puppet(f,a,1);stage(f,a,b,2);grid=readfb(b)
   def scale(v):return cv.resize(v,(960,600),interpolation=cv.INTER_CUBIC)
   v=np.vstack((np.hstack((scale(frame),scale(grid))),np.hstack((scale(frame[164:764,690:1650]),scale(frame[600:,530:1490])))))
   for x,y,label in [(20,38,'01   MATTE    /    %03d'%f),(980,38,'02   DEFORMATION'),(20,638,'03   EYELIDS'),(980,638,'04   OVERLAP')]:
    cv.rectangle(v,(x-6,y-26),(x+239,y+10),(36,32,48,255),-1)
    cv.putText(v,label,(x,y),cv.FONT_HERSHEY_SIMPLEX,.64,(251,226,204,255),1,cv.LINE_AA)
   data=v.tobytes()
  else:
   stage(f,a,b,3 if mode=='wide' else int(mode=='alpha'));data=b.read(components=4)
  proc.stdin.write(data)
  if f%120==0:print(mode,f,time.time()-start,flush=True)
 proc.stdin.close()
 if proc.wait():raise RuntimeError('encoder')
if __name__=='__main__' and sys.argv[1] in ['film','wide','alpha','inspect']:output(sys.argv[1])

