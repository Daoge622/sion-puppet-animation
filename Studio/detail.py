from check import *
def detail(key,rect,frames=(-1,46,127,174),name='',wide=1500):
 s=Scene(key)
 arr=[]
 for f in frames:
  a=s.img(f).crop(tuple(round(2*x) for x in rect))
  p=put(a,(60,84,103));arr.append(np.asarray(p))
 pp=Image.fromarray(np.hstack(arr))
 pp.thumbnail((wide,1000))
 pp.save(s.test/('detail'+name+'.png'))
 s.release()
if __name__=='__main__':
 initctx()
 detail(sys.argv[1],list(map(float,sys.argv[2:6])),list(map(int,sys.argv[6:])) or [-1,46,127,174])
