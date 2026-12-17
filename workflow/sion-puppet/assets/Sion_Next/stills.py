"""Build the transparent resting poses, motion-safe zoom rectangles and gallery thumbnails."""
from check import *
from PIL import ImageOps
def stills(s):
 ref=read(s.path/'original.png')
 neutral=s.img(-1)
 neutral.save(s.test/'neutral.png',compress_level=3)
 diff=cv.absdiff(pm(np.array(neutral)),pm(ref)).max(2)
 eligible=(ref[:,:,3]>32)|(np.array(neutral)[:,:,3]>32)
 if s.key=='31':
  eligible&=(read(s.path/'part_000.png')[:,:,3]==0)
 override=np.where(eligible,diff,0)
 visual=np.uint8(np.minimum(override.astype('i4')*6,255))
 masked=np.zeros_like(ref)
 masked[:,:,:3]=[238,92,63]
 masked[:,:,3]=visual
 Image.fromarray(masked).save(s.test/'neutral_delta.png')
 size=s.dims('sample')
 mask=np.zeros(size[::-1],'uint8')
 for f in range(0,N,12):
  a=s.img(f,size)
  mask=np.maximum(mask,np.asarray(a.getchannel('A')))
 x,y,w,h=cv.boundingRect(np.uint8(mask>16))
 pad=max(w,h)*.038
 crop=[max(0,(x-pad)/size[0]),max(0,(y-pad)/size[1]),min(1,(x+w+pad)/size[0]),min(1,(y+h+pad)/size[1])]
 cover=s.img(46,size).crop([round(v*k) for v,k in zip(crop,size*2)])
 cover.thumbnail((460,390),Image.Resampling.LANCZOS)
 cover.save(s.test/'cover.webp',quality=94,method=6)
 info=dict(crop=crop,atlas=dict(visible=int(eligible.sum()),delta_over_32=int((override>32).sum()),median=float(np.median(override[eligible])),mae=float(override[eligible].mean()),p95=float(np.percentile(override[eligible],95)),excludes_rock=(s.key=='31')),eye_animation=bool(s.eyes),draw_order=[s.surfaces[i].name for i in s.order])
 if s.eyes:
  b=int(np.argmax(s.sig['blink']))
  info['blink_frame']=b
  info['lids']=[list(map(int,a.box)) for a in s.eyes]
 (s.test/'art.json').write_text(json.dumps(info,indent=1))
 print(s.name, info['atlas'],flush=True)
if __name__=='__main__':
 initctx()
 for k in sys.argv[1:] or [m['key'] for m in json.load(open('scenes.json'))]:
  s=Scene(k)
  stills(s)
  s.release()
