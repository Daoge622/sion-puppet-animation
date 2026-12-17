"""Decode alpha through libvpx and QuickTime Animation, test counts and wrap,
compare 5 decoded master frames with SHA256 of the exact encoder input."""
from pathlib import Path
import os,sys,json,subprocess,time,hashlib
import numpy as np, cv2 as cv
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
cv.setNumThreads(1)
N=606
def checkmetadata(file):
 args=['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,pix_fmt,r_frame_rate,duration,nb_frames:stream_tags=alpha_mode','-of','json',str(file)]
 info=json.loads(subprocess.check_output(args))['streams'][0]
 assert info['r_frame_rate']=='60/1'
 return info
def scan(folder,test,mode,data):
 web=mode in ('watch','mesh')
 file=folder/(folder.name+'_'+mode+('.webm' if web else '.mov'))
 report=checkmetadata(file)
 W,H=report['width'],report['height']
 report.update(bytes=file.stat().st_size,mtime=file.stat().st_mtime_ns)
 args=['ffmpeg','-loglevel','error','-xerror','-threads','3']+(['-c:v','libvpx-vp9'] if web else [])+['-i',str(file),'-filter_threads','2']
 large=512
 w,h=(large,round(large*H/W)) if W>=H else (round(large*W/H),large)
 # Reduce alpha and image area for every frame. Decode the full streams through the end.
 cmd=args+['-vf',f'scale={w}:{h}:flags=area','-fps_mode','passthrough','-pix_fmt','rgba','-f','rawvideo','-']
 with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
  steps=[];alphas=[];frames=[];gaps=[];positions=[]
  for n in range(N):
   a=np.frombuffer(p.stdout.read(w*h*4),'uint8').reshape(h,w,4)
   alpha=a[:,:,3]
   assert alpha.min()<=3 and alpha.max()>=251,(file,n,alpha.min(),alpha.max())
   alphas.append(float(alpha.mean()/255))
   A=np.uint8(alpha>80)
   count,labels,stats,centers=cv.connectedComponentsWithStats(1-A)
   sizes=stats[1:]
   holes=sizes[(sizes[:,0]>0)&(sizes[:,1]>0)&(sizes[:,0]+sizes[:,2]<w)&(sizes[:,1]+sizes[:,3]<h)]
   gaps.append(int(holes[:,4].sum()))
   positions.append(int((A>0).sum()))
   pm=a.copy()
   pm[:,:,:3]=np.rint(a[:,:,:3]*(a[:,:,3:].astype('f4')/255))
   if not n:first=pm
   else:steps.append(float(cv.absdiff(prev,pm).mean()))
   prev=pm
   if n in (0,46,86,127,200,310,473,605):
    bg=[238,231,218] if n in (0,127,310,605) else [40,49,68]
    comp=pm[:,:,:3]+np.array(bg)*(1-a[:,:,3:]/255)
    frames.append(np.uint8(np.clip(comp,0,255)))
  assert not p.stdout.read(1) and p.wait()==0
 steps.append(float(cv.absdiff(prev,first).mean()))
 report.update(frames_decoded=N,alpha_range=[min(alphas),max(alphas)],step_604_605_0_1=[steps[-2],steps[-1],steps[0]],max_delta=max(steps),peak_frame=int(np.argmax(steps)),enclosed_alpha_area=[min(gaps),max(gaps)],area_peak_change=int(np.abs(np.diff(positions)).max()),mean_delta=float(np.mean(steps)))
 if web:
  assert report.get('tags',{}).get('alpha_mode')=='1'
 else:
  assert report['pix_fmt']=='argb' and report['codec_name']=='qtrle'
  expected=json.loads((test/(mode+'_digest.json')).read_text())
  sel='+'.join('eq(n\\,'+k+')' for k in expected)
  with subprocess.Popen(args+['-vf','select='+sel,'-fps_mode','passthrough','-pix_fmt','rgba','-f','rawvideo','-'],stdout=subprocess.PIPE) as p:
   for n,v in expected.items():
    block=p.stdout.read(W*H*4)
    assert len(block)==W*H*4 and hashlib.sha256(block).hexdigest()==v,(file,n,'sha mismatch')
   assert not p.stdout.read(1) and p.wait()==0
  report['lossless_frames_matched']=[int(k) for k in expected]
 cols=2 if w>h else 4
 grid=np.vstack([np.hstack(frames[n:n+cols]) for n in range(0,len(frames),cols)])
 Image.fromarray(grid).save(test/(mode+'_decoded.jpg'),quality=94)
 return report
if __name__=='__main__':
 scenes=json.loads(Path('scenes.json').read_text())
 for d in scenes:
  if len(sys.argv)>1 and d['key'] not in sys.argv[1:]:continue
  name=d['key']+'_'+d['name']
  test=Path('../Review',name);folder=Path('../Films',name)
  out=test/'audit.json'
  row=json.loads(out.read_text()) if out.exists() else {}
  for mode in ['watch','mesh','HD','4K']:
   file=folder/(name+'_'+mode+('.webm' if mode in ['watch','mesh'] else '.mov'))
   if not file.exists():
    print(name,mode,'pending',flush=True)
    continue
   if row.get(mode,{}).get('mtime')==file.stat().st_mtime_ns:continue
   t=time.time()
   r=scan(folder,test,mode,d)
   print(name,mode,r['frames_decoded'],np.round(r['step_604_605_0_1'],4),r.get('lossless_frames_matched',''),round(time.time()-t,2),flush=True)
   row[mode]=r
   out.write_text(json.dumps(row,indent=1))

