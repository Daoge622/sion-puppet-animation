"""Isolated hair verification for both aligned bust shots.
Check one connected ink region across hand-picked rest landmarks at each pose.
The back curl and near lock are drawn individually, with no sleeve to bridge a gap."""
from puppet import *
from check import put
landmarks={
 'silvery lock':[(495,260),(486,313),(472,382),(459,458),(465,498),(473,540),(480,560),(489,586),(498,607),
                 (492,358),(493,382),(495,408),(499,438),(504,456),(501,376),(505,391),(509,405),
                 (447,264),(429,325),(412,391),(406,444),(412,479),(425,503),(433,541),(438,568)],
 'return lock':[(383,628),(402,593),(422,569),(441,551),(455,545),(461,572),(434,589),(418,628),(476,562)]}
def mapped(surface,f,points):
 grid=surface.pose(f)*2
 a=(np.float32(points)-surface.origin)/(surface.step*2)
 j,i=np.floor(a).astype(int).T
 fx,fy=(a-np.floor(a)).T
 return grid[i,j]*(1-fx-fy)[:,None]+grid[i+1,j]*fy[:,None]+grid[i,j+1]*fx[:,None]
def run(k,fs):
 s=Scene(k)
 out={};w,h=(1536,960)
 for j,o in enumerate(s.surfaces):
  if o.name not in landmarks:continue
  s.order=[j];pins=landmarks[o.name];bad={};lo=1.;size=0
  for f in fs:
   v=np.frombuffer(s.frame(f,(w,h)),np.uint8).reshape(h,w,4)[300:,420:840,3]
   n,c,area,_=cv.connectedComponentsWithStats(np.uint8(v>=18),8)
   main=int(np.argmax(area[1:,4]))+1
   size=max(size,int(np.max(np.delete(area[:,4],[0,main]),initial=0)))
   lo=min(lo,float(area[main,4]/area[1:,4].sum()))
   for p,(x,y) in zip(pins,np.int32(np.floor(mapped(o,f,pins)*1.5-[420,300]))):
    if not np.any(c[y-2:y+3,x-2:x+3]==main):bad.setdefault(str(p),[]).append(f)
  print(k,o.name,len(fs),len(pins),'lost',[(p,len(t),t[:3]) for p,t in bad.items()],'coverage',lo,'max other pixels',size,flush=True)
  out[o.name]=dict(frames=len(fs),landmarks=pins,missing=bad,smallest_component_fraction=lo,other_area_max=size,threshold=18,size=[w,h])
 if len(fs)==606:(s.test/'strand_test.json').write_text(json.dumps(out,indent=1))
 s.release()
 return all(not v['missing'] for v in out.values())
if __name__=='__main__':
 initctx()
 fs=[0,55,156,242,323,408,501,605] if '--fast' in sys.argv else range(606)
 assert all([run(k,fs) for k in ('36','37')])
