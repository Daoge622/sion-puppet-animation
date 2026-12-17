from puppet import *
def put(pic,col=(60,71,88)):
 bg=Image.new('RGB',pic.size,col);bg.paste(pic,(0,0),pic);return bg
def geom(s):
 report=[]
 for item in s.surfaces:
  lo=1.;hi=1.;low=1.;high=1.;maxstep=0;seam=0
  last=item.pose(605)
  for f in range(N):
   a=item.pose(f)
   dx=a[:,1:]-a[:,:-1];dy=a[1:]-a[:-1]
   for u,v,ref in ((dx[:-1],dy[:,:-1],item.area),(dx[1:],dy[:,1:],item.area2)):
    ar=(u[:,:,0]*v[:,:,1]-u[:,:,1]*v[:,:,0])/ref
    lo=min(lo,ar.min());hi=max(hi,ar.max())
    ar=ar[item.visible]
    low=min(low,ar.min());high=max(high,ar.max())
   peak=float(np.sqrt(((a-last)**2).sum(axis=2)[:-1,:-1][item.visible].max()))
   if f==0:seam=peak
   maxstep=max(maxstep,peak);last=a
  r=dict(part=item.name,area_all=[round(float(lo),4),round(float(hi),4)],area_ink=[round(float(low),4),round(float(high),4)],peak_step=round(maxstep,3),seam=round(seam,3))
  report.append(r)
 return report
def check(s,full=True):
 ref=read(s.path/'original.png')
 im=np.asarray(s.img(-1))
 base=np.abs(pm(ref).astype('f4')-pm(im))
 report={'neutral_mae':base.mean((0,1)).tolist(),'changed_pixels':int((base.max(2)>32).sum())}
 if full:
  report['meshes']=geom(s)
  print('mesh',s.key,report['meshes'],flush=True)
  report['max_loop_error']=int(np.abs(np.asarray(s.img(606)).astype('f4')-np.asarray(s.img(0))).max())
  (s.test/'geometry.json').write_text(json.dumps(report,indent=2))
 print(s.key,report['neutral_mae'],report['changed_pixels'],flush=True)
 if s.eyes:
  b=int(np.argmax(s.sig['blink']))
  # Show half closure and actual hold, cropped at full source resolution
  ys=[];xs=[]
  for eye in s.eyes:
   x,y,w,h=eye.box
   ys.extend([y,y+h]);xs.extend([x,x+w])
  rect=(max(0,min(xs)-35),max(0,min(ys)-35),min(s.size[0],max(xs)+35),min(s.size[1],max(ys)+35))
  parts=[]
  for f in [-1,int(np.argmin(abs(s.sig['blink'][:b]-.51))),b]:
   parts.append(np.asarray(put(s.img(f).crop(rect))))
  sheet=Image.fromarray(np.vstack(parts))
  sheet.thumbnail((1100,1050))
  sheet.save(s.test/'eyes.png')
  print('eyes',b,flush=True)
 size=tuple(np.round(s.size/2).astype(int))
 for f in ([0,46,127,174,294,460,605] if full else [46,127]):
  pic=s.img(f,size)
  put(pic).save(s.test/('%03d.jpg'%f),quality=96)
 if full:
  put(s.img(61,size,True)).save(s.test/'mesh.jpg',quality=92)
if __name__=='__main__':
 initctx()
 for key in sys.argv[1:]:
  if key=='fast':continue
  scene=Scene(key)
  check(scene,'fast' not in sys.argv)
  scene.release()

