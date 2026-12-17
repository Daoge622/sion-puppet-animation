"""Source-space occlusion diagnostics. Red marks small separate components.
Yellow marks narrow depressions of opacity, cyan marks small enclosed gaps.
These include intentional outline, lace, hair and negative space. Look at
the annotated poses rather than treating the counts as binary errors."""
from check import *
from PIL import ImageDraw,ImageFont
FRAMES=[-1,0,16,32,46,60,78,96,127,149,174,193,215,239,268,294,326,356,379,405,434,460,482,501,525,552,582,605]
def features(A,rest_area):
 h,w=A.shape
 # Measure empty components inside a closed silhouette.
 n,lab,stats,_=cv.connectedComponentsWithStats(np.uint8(A<48))
 holes=stats[1:]
 holes=holes[(holes[:,0]>0)&(holes[:,1]>0)&(holes[:,0]+holes[:,2]<w)&(holes[:,1]+holes[:,3]<h)&(holes[:,4]>=3)&(holes[:,4]<900)]
 n,lab,stats,_=cv.connectedComponentsWithStats(np.uint8(A>28))
 allstats=stats[1:]
 small=allstats[(allstats[:,4]>=4)&(allstats[:,4]<max(w,h)*2.4)]
 small=small[small[:,4].argsort()[::-1]]
 k=cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5))
 dest=cv.morphologyEx(A,cv.MORPH_CLOSE,k)
 # Mark narrow incisions in a nearly opaque interior separately
 # from strays caused by a cut through a formerly connected strand.
 lines=(A>64)&(A<243)&(dest>250)&(cv.erode(A,k)>56)
 n,lab,stats,_=cv.connectedComponentsWithStats(np.uint8(lines))
 cracks=stats[1:][stats[1:,4]>=7]
 cracks=cracks[cracks[:,4].argsort()[::-1]]
 return dict(area=round(float(A.mean()/255),6),islands=small[:12].tolist(),thin=cracks[:12].tolist(),gaps=holes[holes[:,4].argsort()[::-1]][:15].tolist(),large=int((allstats[:,4]>=max(w,h)*2.4).sum()))
def annotate(pic,data,f):
 p=put(pic,(42,54,75))
 d=ImageDraw.Draw(p)
 for field,col in [('gaps','#7ec6e8'),('thin','#ffcc33'),('islands','#eb3856')]:
  for x,y,w,h,count in data[field]:
   d.rectangle((x-6,y-6,x+w+6,y+h+6),outline=col,width=3)
 d.rectangle((0,0,96,33),fill='#1b2331')
 d.text((6,6),'REST' if f<0 else 'F%03d'%f,font=ImageFont.load_default(20))
 return p
def examine(s):
 out={}
 size=tuple(np.rint(s.size*min(1.25,1728/max(s.size))).astype(int))
 for f in FRAMES:
  pic=s.img(f,size)
  out[f]=features(np.array(pic.getchannel('A')),None)
 strength=lambda q:sum(x[-1] for x in q)
 def get(k,f):return strength(out[f][k])
 choices=[-1]
 for k in ['islands','thin','gaps']:
  choices.append(max((f for f in FRAMES if f not in choices),key=lambda f:get(k,f)))
 images=[annotate(s.img(f,size),out[f],f) for f in choices]
 page=Image.new('RGB',(2*size[0],2*size[1]))
 for i,p in enumerate(images):page.paste(p,(i%2*size[0],i//2*size[1]))
 page.thumbnail((2200,2200))
 page.save(s.test/'leaks.png',compress_level=1)
 info=dict(size=[int(v) for v in size],marked_frames=choices,samples=out)
 (s.test/'coverage.json').write_text(json.dumps(info))
 print(s.key,' '.join('%s=%d/%d@%d'%(k,get(k,-1),get(k,f),f) for k,f in zip(['islands','thin','gaps'],choices[1:])),min(t['large'] for t in out.values()),max(t['large'] for t in out.values()),flush=True)
if __name__=='__main__':
 initctx()
 for k in sys.argv[1:] or [m['key'] for m in json.load(open('scenes.json'))]:
  s=Scene(k)
  examine(s)
  s.release()

