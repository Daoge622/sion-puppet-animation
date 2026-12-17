from check import *
def sheet(s,rect,fs,suffix='',scale=1,bg=(51,70,89),w=1590):
 out=[]
 for f in fs:
  img=s.img(f,tuple((s.size*scale).astype(int)))
  out.append(np.array(put(img.crop(tuple(int(x*scale) for x in rect)),bg)))
 pic=Image.fromarray(np.hstack(out))
 pic.thumbnail((w,1200))
 pic.save(s.test/('detail'+suffix+'.png'))
if __name__=='__main__':
 initctx()
 key=sys.argv[1]
 s=Scene(key)
 sheet(s,list(map(float,sys.argv[2:6])),list(map(int,sys.argv[6:])) or [-1,46,127,174],scale=2 if s.size[0]<=1200 else 1)
 s.release()
