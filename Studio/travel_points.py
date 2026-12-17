"""Sample the same painted positions across two bindings, on the appropriate surface.
Coordinates in half source pixels. The ranges include parent movement."""
from puppet import *
def trace(scene,part,xy):
 a=next(p for p in scene.surfaces if p.name==part)
 idx=[np.argmin(np.sum((a.rest.reshape(-1,2)-q)**2,axis=1)) for q in xy]
 v=np.asarray([a.pose(f).reshape(-1,2)[idx] for f in range(N)])
 return v
def ranges(v):
 return np.round(np.linalg.norm(np.ptp(v,axis=0),axis=1),2).tolist()
if __name__=='__main__':
 initctx()
 profile=json.loads(Path('travel_points.json').read_text(encoding='utf-8-sig'))
 out=TEST/'Focus';out.mkdir(exist_ok=True,parents=True)
 for k,tracks_ in profile.items():
  old=Scene(k,{'split_rear':False,'edge_stream':False,'restore_mouth':False})
  now=Scene(k)
  rows=[]
  for prev,cur,pts in tracks_:
   u=trace(old,prev,pts);v=trace(now,cur,pts)
   t=v[:,-1,np.ptp(v[:,-1],axis=0).argmax()]
   row=dict(part=cur,points=pts,old=ranges(u),new=ranges(v),extremes=[int(t.argmin()),int(t.argmax())])
   print(k,cur,row['old'],row['new'],flush=True)
   rows.append(row)
  old.release();now.release()
  (out/(k+'_points.json')).write_text(json.dumps(rows,indent=1))
