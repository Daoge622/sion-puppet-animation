"""python render.py 09 10 --modes watch mesh HD 4K"""
from check import *
import argparse,shutil,hashlib
def output(s,mode):
 return s.target/(s.name+'_'+mode+('.webm' if mode in ['mesh','watch'] else '.mov'))
def movie(s,mode,overwrite=False):
 target=output(s,mode)
 if target.exists() and not overwrite:
  print(target,'exists, use --replace to change it',flush=True)
  return
 target.parent.mkdir(exist_ok=True,parents=True)
 size=s.dims(mode)
 temp=target.with_suffix('.partial'+target.suffix)
 web=target.suffix=='.webm'
 if not web and shutil.disk_usage(target.parent).free<max(10e9,np.prod(size)*4*N*s.meta['alpha_area']*1.08+5e9):raise OSError('Free space')
 opts=['-c:v','libvpx-vp9','-pix_fmt','yuva420p','-row-mt','1','-auto-alt-ref','0','-threads','5','-deadline','realtime','-cpu-used','4','-crf','15','-b:v','0','-g','120'] if web else ['-c:v','qtrle','-pix_fmt','argb','-g','60']
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size','%dx%d'%size,'-framerate','60','-i','-','-an']+opts+[str(temp)]
 start=time.time()
 hashes={}
 print(s.name,mode,size,flush=True)
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
  for f in range(N):
   data=s.frame(f,size,mode=='mesh')
   if not web and f in (0,50,119,460,605):hashes[f]=hashlib.sha256(data).hexdigest()
   p.stdin.write(data)
   if f%200==199:print(s.key,mode,f+1,round(time.time()-start,1),flush=True)
  p.stdin.close()
  if p.wait():raise RuntimeError(temp)
 if hashes:(s.test/(mode+'_digest.json')).write_text(json.dumps(hashes,indent=1))
 temp.replace(target)
 print(target.name,round(target.stat().st_size/1e6,2),'MB',round(time.time()-start,1),'s',flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('keys',nargs='+',help='two digit shot numbers or all')
 ap.add_argument('--modes',nargs='+',choices=['check','watch','mesh','HD','4K'],default=['check','watch','mesh','HD','4K'])
 ap.add_argument('--replace',action='store_true',help='replace exports in the selected modes')
 ap.add_argument('--take',type=Path,help='trial JSON saved by editor.py, output beside the trial')
 opt=ap.parse_args()
 if opt.take is not None:
  trial=json.loads(opt.take.read_text(encoding='utf-8-sig'))
  assert opt.keys==[trial['key']], 'the trial belongs to another shot'
 initctx()
 for k in ([r['key'] for r in json.load(open('scenes.json'))] if opt.keys==['all'] else opt.keys):
  s=Scene(k,trial['controls'],opt.take.resolve().parent) if opt.take else Scene(k)
  for m in opt.modes:
   if m=='check':
    check(s)
    j=json.loads((s.test/'geometry.json').read_text())
    assert j['max_loop_error']==0 and min(r['area_ink'][0] for r in j['meshes'])>0,'please inspect geometry'
   else:movie(s,m,opt.replace)
  s.release()

