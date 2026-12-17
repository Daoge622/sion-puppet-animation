"""Decode the masters for two different inspections per shot.
The two regions are expressed as x, y, width, height on a normalized 100 unit canvas."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,subprocess,sys,os,hashlib,time
os.chdir(Path(__file__).resolve().parent)
# The top row follows the eye positions when visible.
points=[
(None,(42,46,42,48)),(None,(60,57,39,42)),(None,(25,69,54,25)),
((35,18,39,39),(28,58,48,40)),(None,(51,10,39,55)),(None,(30,21,24,29)),
(None,(51,57,45,42)),(None,(25,43,45,46)),(None,(0,46,33,44)),(None,(66,50,34,46)),
(None,(30,28,29,33)),(None,(19,7,40,48)),(None,(3,28,48,40)),(None,(0,51,36,49)),
(None,(31,66,46,22)),(None,(55,33,42,62)),(None,(37,50,38,45)),(None,(42,47,38,47)),
(None,(31,17,46,41)),(None,(29,45,40,55)),((27,22,41,45),(10,46,48,54)),
((22,8,51,21),(31,24,65,32)),((19,28,45,41),(41,29,48,50)),
((30,7,45,55),(4,35,44,59)),((41,0,35,47),(51,37,49,49)),((56,0,32,45),(61,31,39,45)),
((27,46,36,48),(0,36,42,63)),(None,(37,0,40,41)),(None,(15,34,72,39)),
((32,0,57,62),(19,37,49,51)),((33,14,34,45),(24,45,37,48)),
((35,32,36,41),(13,0,54,61))]
points.extend([
(None,(8,56,40,44)),((53,8,40,47),(63,52,37,48)),(None,(0,53,32,47)),(None,(69,44,31,56)),
(None,(35,51,23,49)),(None,(21,57,33,43)),(None,(54,42,40,56)),(None,(26,48,38,48)),
(None,(40,53,32,47)),(None,(47,65,29,35)),(None,(45,49,33,51)),(None,(58,22,42,74)),
((8,8,45,50),(5,48,56,52)),(None,(36,61,43,39)),((22,0,54,40),(37,34,55,60)),
(None,(66,36,34,62)),((19,22,43,51),(59,45,41,55)),((23,17,34,47),(47,47,53,53)),
(None,(14,49,78,47)),(None,(21,50,45,50))])
def rect(z,w,h):
 x,y,a,b=z
 return tuple(round(a) for a in (x*w*.01,y*h*.01,(x+a)*w*.01,(y+b)*h*.01))
def area(eyes,canvas):
 x=min(a for a,b,c,d in eyes)
 y=min(b for a,b,c,d in eyes)
 w=max(a+c for a,b,c,d in eyes)-x
 h=max(b+d for a,b,c,d in eyes)-y
 m=max(w*.16,h*.26)
 l=max(0,x-m);t=max(0,y-m*.68)
 return [l*100/canvas[0],t*100/canvas[1],(min(canvas[0],x+w+m)-l)*100/canvas[0],(min(canvas[1],y+h+m*.68)-t)*100/canvas[1]]
def get(path,n):
 # Seek to the nearest prior key frame, then decode through requested frame.
 cmd=['ffmpeg','-v','error','-threads','2','-ss','%.9f'%(n/60.),'-i',str(path),'-frames:v','1','-filter_threads','1','-f','rawvideo','-pix_fmt','rgba','-']
 return subprocess.check_output(cmd)
def run(d):
 k=d['key'];name=k+'_'+d['name']
 p=Path('../Review')/name
 path=Path('../Films',name,name+'_4K.mov')
 audit=json.loads((p/'audit.json').read_text())['4K']
 if path.stat().st_mtime_ns!=audit['mtime']:
  print(k,'pending master',flush=True);return
 info=json.loads((p/'art.json').read_text())
 if (p/'detail.json').exists() and (p/'detail.png').exists() and json.loads((p/'detail.json').read_text()).get('mtime')==audit['mtime'] and '--refresh' not in sys.argv:return
 a,b=points[int(k)-1]
 if a is None:a=area(info['lids'],d['canvas'])
 w,h=audit['width'],audit['height']
 first=info.get('blink_frame',120)
 other=218 if k=='20' else (326 if k=='15' else 240)
 samples=sorted([0,first,other,420])
 if k=='32':samples=[0,150,240,358]
 board=Image.new('RGB',(4*508,2*394),'#171f29')
 pen=ImageDraw.Draw(board)
 font=ImageFont.load_default(19)
 for i,f in enumerate(samples):
  raw=get(path,f)
  if f==0:assert hashlib.sha256(raw).hexdigest()==json.loads((p/'4K_digest.json').read_text())['0']
  pic=Image.frombytes('RGBA',(w,h),raw)
  for j,z in enumerate((a,b)):
   cut=pic.crop(rect(z,w,h))
   scale=min(504/cut.width,354/cut.height)
   cut=cut.resize((round(cut.width*scale),round(cut.height*scale)),Image.Resampling.LANCZOS)
   x=i*508;y=j*394
   backdrop=Image.new('RGB',(504,354),'#394254' if (i+j)%2==0 else '#eee7db')
   backdrop.paste(cut,((backdrop.width-cut.width)//2,(backdrop.height-cut.height)//2),cut)
   board.paste(backdrop,(x+2,y+2))
   pen.text((x+12,y+362),f'{k}     /     {"A" if j==0 else "B"}     /     F {f:03d}',fill='#dfd7cc',font=font)
 assert path.stat().st_mtime_ns==audit['mtime']
 board.save(p/'detail.png',compress_level=2)
 (p/'detail.json').write_text(json.dumps(dict(mtime=audit['mtime'],frames=samples,regions=[rect(z,w,h) for z in (a,b)]),indent=1))
 print(k,samples,flush=True)
if __name__=='__main__':
 keys=[a for a in sys.argv[1:] if a.isnumeric()]
 for d in json.load(open('scenes.json')):
  if not keys or d['key'] in keys:run(d)
