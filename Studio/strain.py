from check import *
def test(s):
 for item in s.surfaces:
  def mm(f):
   a=item.pose(f)
   dx=a[:,1:]-a[:,:-1];dy=a[1:]-a[:-1]
   u,v=dx[:-1],dy[:,:-1]
   return (u[:,:,0]*v[:,:,1]-u[:,:,1]*v[:,:,0])/item.area
  mn=mm(-1);mx=mn.copy()
  for f in range(0,606,2):
   area=mm(f)
   mn=np.minimum(mn,area);mx=np.maximum(mx,area)
  print(item.name)
  for a in [mn,mx]:
   v=a if a is mn else -a
   for k in range(3):
    w=np.where(item.visible,v,55)
    y,x=np.unravel_index(w.argmin(),w.shape)
    print(round(float(w[y,x]),2),item.rest[y,x].astype(int),end=' ')
    v=v.copy();v[max(0,y-13):y+14,max(0,x-13):x+14]=55
   print()
if __name__=='__main__':
 initctx()
 for k in sys.argv[1:]:
  s=Scene(k);test(s);s.release()
