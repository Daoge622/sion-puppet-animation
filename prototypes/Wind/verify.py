from render import *
import render
def validate():
 result={}
 a=buffer((1024,640));b=buffer(a.size)
 puppet(0,a,override=dict(life=0,wind=0))
 ref=art.copy();ref[:,:,:3]=np.rint(art[:,:,:3]*(art[:,:,3:]/255))
 result['rest_premul_rgba_mae']=cv.absdiff(readfb(a),ref).mean((0,1)).tolist()
 render.sky=background();render.dust=flecks()
 def frame(f):
  puppet(f,a);stage(f,a,b,0)
  return readfb(b)
 result['loop_0_720_max']=int(cv.absdiff(frame(0),frame(720)).max())
 for path in sorted(list(Path('..').glob('Afterglow*'))+[Path('../Rig_check.mp4')]):
  meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,pix_fmt,r_frame_rate,duration,nb_frames','-of','json',str(path)]))['streams'][0]
  alpha=path.suffix=='.mov'
  vf='scale=512:320:flags=area'
  if alpha:vf='format=rgba,premultiply=inplace=1,format=rgba,'+vf
  process=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(path),'-vf',vf,'-pix_fmt','rgba','-f','rawvideo','-'],stdout=subprocess.PIPE)
  dif=[];frames=[];alphas=[]
  for i in range(720):
   im=np.frombuffer(process.stdout.read(512*320*4),np.uint8).reshape(320,512,4)
   if i==0:first=im
   else:dif.append(cv.absdiff(im,last).mean())
   if alpha:alphas.append((im[:,:,3]==0).mean())
   if i in [719,0,1,108,112,118,232,311,488]:frames.append(im[:,:,:3])
   last=im
  assert not process.stdout.read() and process.wait()==0
  if alpha:meta['transparent_fraction_range']=[min(alphas),max(alphas)]
  meta['step_mean_718_719_0_1']=[float(dif[-1]),float(cv.absdiff(last,first).mean()),float(dif[0])]
  meta['median_step']=float(np.median(dif))
  result[path.name]=meta
  print(path,meta,flush=True)
  frames=[frames[-1]]+frames[:-1]
  save('tests/'+path.stem+'.png',np.vstack([np.hstack(frames[j:j+3]) for j in range(0,9,3)]))
 Path('tests/report.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':validate()
