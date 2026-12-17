"""Local landmark checks. A rigid translation or rotation contributes zero to residual.
Units: width=1024, except shot 15 which uses half pixels. Mesh vertices, not video flow."""
from pathlib import Path
from puppet import *
def scan(s,labels):
 regions={}
 unit=.5 if s.key=='15' else 1024/(s.w*2)
 for label,targets in labels.items():
  title,_,layer=label.partition('@')
  part=next(x for x in s.surfaces if x.name==(layer or 'body'))
  assert part.warp is None
  xy=part.rest.reshape(-1,2)*unit*2
  idx=[int(np.argmin(np.sum((xy-q)**2,axis=1))) for q in targets]
  base=xy[idx].astype(float)
  err=np.max(np.linalg.norm(base-np.array(targets),axis=-1))
  if err>8:print(s.key,title,layer,'distance to grid',err,base,flush=True)
  vec=(part.mat@part.weights[:,np.array([i*2+d for i in idx for d in (0,1)])]).reshape(N,-1,2)*unit*2
  motion=base+vec
  center=motion.mean(axis=1,keepdims=True)
  a=base-base.mean(axis=0);b=motion-center
  u,_,v=np.linalg.svd(np.swapaxes(b,1,2)@a)
  restored=b@(u@v)
  dev=np.linalg.norm(restored-a,axis=-1)
  j,i=np.triu_indices(len(idx),1)
  length=np.linalg.norm(base[j]-base[i],axis=-1)
  dist=np.linalg.norm(motion[:,j]-motion[:,i],axis=-1)
  gap=np.abs(dist-length)
  travel=np.linalg.norm(np.ptp(motion,axis=0),axis=-1)
  regions[title]=dict(peak=int(gap.max(axis=1).argmax()),width=float(s.w*unit*2),points=np.round(base,3).tolist(),max_offset=round(float(dev.max()),3),max_length_change=round(float(gap.max()),3),frame=int(np.argmax(dev.max(axis=1))),travel=round(float(travel.max()),3),surface=part.name)
 return regions
def run(source,destination,keys):
 labels=json.loads(Path(source).read_text(encoding='utf8'))
 initctx()
 p=Path(destination);p.mkdir(parents=True,exist_ok=True)
 for k in keys or sorted(labels):
  s=Scene(k)
  row=scan(s,labels[k])
  (p/(k+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=1),encoding='utf8')
  print(k,[(name,x['max_offset'],x['max_length_change'],x['travel']) for name,x in row.items()],flush=True)
  s.release()
if __name__=='__main__':run('anchors.json','../Review/measurements',sys.argv[1:])
