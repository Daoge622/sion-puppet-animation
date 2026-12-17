"""Analyze nonrigid wind travel relative to a quieter binding on the identical mesh."""
from check import *
from measure_support import scan
from pathlib import Path
def spread(A):
 # For each surface sample ink vertices, skipping transparent margins.
 idx=np.argwhere(A.visible);idx=idx[::max(1,len(idx)//3000)]
 xy=idx[:,0]*A.rest.shape[1]+idx[:,1]
 unit=1024/A.owner.w
 disp=(A.mat @ A.weights[:,(2*xy[:,None]+np.arange(2)).ravel()]).reshape(N,-1,2)
 if A.warp is not None:disp+=A.warp[1].reshape(N,-1,2)[:,xy]-A.rest.reshape(-1,2)[None,xy]
 d=np.linalg.norm(np.ptp(disp,axis=0),axis=1)*unit
 i=int(d.argmax())
 axis=disp[:,i,np.ptp(disp[:,i],axis=0).argmax()]
 return dict(range=float(np.round(d[i],2)),times=[int(axis.argmin()),int(axis.argmax())],coord=(A.rest.reshape(-1,2)[xy[i]]*unit).round(1).tolist(),typical=round(float(np.percentile(d,85)),2))
def evaluate(k,draw=True):
 old=Scene(k,{'accent':{},'split_rear':False,'edge_stream':False})
 refs={a.name:spread(a) for a in old.surfaces}
 old.release()
 s=Scene(k)
 g=geom(s)
 areas=[(m['area_ink'][0],m['area_ink'][1],m['part']) for m in g]
 r={a.name:spread(a) for a in s.surfaces}
 points=scan(s,json.loads(Path('anchors.json').read_text(encoding='utf8'))[k])
 support=max([a['max_length_change']*1024/a['width'] for a in points.values()])
 tag=s.settings.get('accent',{}).get('parts',{})
 assert not set(tag)-set(r),(k,set(tag)-set(r))
 ext={n:round(r[n]['range']/(refs[n]['range'] or 1),2) for n in r if n in refs}
 print(k,round(support,3),min(areas),round(max(p[1] for p in areas),2),[(n,int(refs.get(n,{'range':0})['range']),int(r[n]['range'])) for n in tag],flush=True)
 base=Path('../Review/Travel');base.mkdir(exist_ok=True,parents=True)
 (base/(k+'.json')).write_text(json.dumps(dict(quiet=refs,active=r,area=areas,arm=support),indent=1))
 if draw:
  art=json.loads((s.test/'art.json').read_text())
  longest=max(r,key=lambda n:r[n]['range'])
  ids=[0,*r[longest]['times'],52,127,460]
  pics=[]
  for t in ids:
   a=put(s.img(t,s.dims('watch')),(52,66,81))
   rect=art['crop']
   if k in ['03','06','11','15','25','26','28','31']:a=a.crop(tuple(int(q*z) for q,z in zip(rect,[a.width,a.height]*2)))
   a.thumbnail((360,252))
   pics.append(np.asarray(a))
  Image.fromarray(np.vstack([np.hstack(pics[:3]),np.hstack(pics[3:])])).save(base/(k+'.jpg'),quality=95)
 s.release()
if __name__=='__main__':
 initctx()
 for k in sys.argv[1:] or [r['key'] for r in json.loads(Path('scenes.json').read_text()) if 'accent' in json.loads(Path(r['key'],'controls.json').read_text())]:
  evaluate(k)
