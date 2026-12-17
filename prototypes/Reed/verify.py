from render import *
def check(p):
 web=p.suffix=='.webm'
 meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,pix_fmt,r_frame_rate,duration,nb_frames:stream_tags=alpha_mode','-of','json',str(p)]))['streams'][0]
 cmd=['ffmpeg','-loglevel','error','-xerror']+(['-c:v','libvpx-vp9'] if web else [])+['-i',str(p),'-vf','scale=512:320:flags=area','-pix_fmt','rgba','-f','rawvideo','-']
 proc=subprocess.Popen(cmd,stdout=subprocess.PIPE)
 frames=[]
 for f in range(606):
  rgba=np.frombuffer(proc.stdout.read(512*320*4),np.uint8).reshape(320,512,4)
  assert rgba[0,0,3]<=(1 if web else 0) and rgba[118,(155 if 'compare' in p.name else 311),3]>249
  if f in [0,1,50,119,165,445,604,605]:
   frames.append(rgba)
 assert not proc.stdout.read() and proc.wait()==0
 def dif(a,b):
  def pm(c):
   v=c.copy()
   v[:,:,:3]=np.rint(c[:,:,:3]*(c[:,:,3:]/255))
   return v
  return float(cv.absdiff(pm(frames[a]),pm(frames[b])).mean())
 meta.update(first_corner_alpha=int(frames[0][0,0,3]),frames_checked=606,step=[dif(-2,-1),dif(-1,0),dif(0,1)])
 cv.imwrite('tests/'+p.stem+'.png',cv.cvtColor(np.vstack([np.hstack(frames[0:2]),np.hstack(frames[2:4]),np.hstack(frames[4:6]),np.hstack(frames[6:])]),cv.COLOR_RGBA2BGRA))
 print(p,meta,flush=True)
 return meta
a=buffer((1024,640))
def get(f,**kw):
 puppet(f,a,override=kw)
 return readfb(a)
baseline=art.copy();baseline[:,:,:3]=np.rint(art[:,:,:3]*(art[:,:,3:]/255))
report=dict(rest_premul_mae=cv.absdiff(baseline,get(0,life=0,wind=0)).mean((0,1)).tolist(),loop_max=int(cv.absdiff(get(0),get(606)).max()))
for name in ['Reed_HD.mov','Reed_watch.webm','Reed_mesh.webm','Reed_4K.mov']:
 if name=='Reed_compare.webm' and not (Path('..')/name).exists():continue
 if name=='Reed_4K.mov':
  for attempt in range(120):
   if subprocess.run(['ffprobe','-v','quiet',str(Path('..')/name)]).returncode==0:break
   time.sleep(2)
 report[name]=check(Path('..')/name)
Path('tests/check.json').write_text(json.dumps(report,indent=2))


