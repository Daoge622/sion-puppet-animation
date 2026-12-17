from check import *
def sample(key):
 s=Scene(key);b=int(np.argmax(s.sig['blink']))
 if not b:return
 xs=[];ys=[]
 for e in s.eyes:
  x,y,w,h=e.box;xs.extend([x,x+w]);ys.extend([y,y+h])
 rect=(max(min(xs)-12,0),max(min(ys)-20,0),min(max(xs)+12,s.size[0]),min(max(ys)+12,s.size[1]))
 frames=[]
 for i in range(b-9,b+1):
  im=put(s.img(i).crop(rect))
  im.thumbnail((545,210))
  frames.append(np.asarray(im))
 out=Image.fromarray(np.vstack([np.hstack(frames[n:n+2]) for n in range(0,10,2)]))
 out.save(s.test/'blink.png')
 s.release()
if __name__=='__main__':
 initctx()
 for key in sys.argv[1:]:sample(key)
