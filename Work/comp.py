from PIL import Image, ImageOps,ImageDraw
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
mode=sys.argv[1] if len(sys.argv)>1 else 'pair'
start=int(sys.argv[2]) if len(sys.argv)>2 else 1
end=int(sys.argv[3]) if len(sys.argv)>3 else 32
def thumb(pic,w,h,c='#253242'):
 p=Image.new('RGB',(w,h),c)
 im=ImageOps.contain(pic,(w,h),method=Image.Resampling.LANCZOS)
 p.paste(im,((w-im.width)//2,(h-im.height)//2))
 return p
tiles=[]
for m in json.load(open(root/'Studio/scenes.json')):
 k=m['key']
 if not start<=int(k)<=end:continue
 dest=root/'Review'/(k+'_'+m['name'])
 if mode=='eyes':
  if not (dest/'eyes.png').exists():continue
  pic=thumb(Image.open(dest/'eyes.png'),318,344)
  cols=4
 elif mode=='pair':
  pic=Image.new('RGB',(776,248))
  for i,f in enumerate(('046','127')):
   p=Image.open(dest/(f+'.jpg'))
   pic.paste(thumb(p,386,244),(388*i,2))
  cols=2
 elif mode=='cuts':
  pic=thumb(Image.open(dest/'detail.png'),670,264)
  cols=2
 elif mode=='review':
  p=Image.open(dest/'4K_decoded.jpg')
  wide=m['canvas'][0]>=m['canvas'][1]
  a,b=p.width//(2 if wide else 4),p.height//(4 if wide else 2)
  pic=Image.new('RGB',(672,208),'#101e30')
  for i,n in enumerate([1,3,4] if wide else [0,1,3,4]):
   w=(224 if wide else 168)
   x=n*a%p.width;y=n*a//p.width*b
   pic.paste(thumb(p.crop((x,y,x+a,y+b)),w-2,206),(i*w,0))
  cols=2
 elif mode=='film':
  p=Image.open(dest/'4K_decoded.jpg')
  if m['canvas'][0]<m['canvas'][1]:
   pic=thumb(p,780,555)
  else:
   pic=thumb(p,640,810)
  cols=2
 elif mode=='alpha':
  pic=thumb(Image.open(dest/'leaks.png'),530,330)
  cols=2
 tiles.append((k,pic))
w=max(p.width for k,p in tiles)
h=max(p.height for k,p in tiles)
page=Image.new('RGB',(cols*w,((len(tiles)+cols-1)//cols)*h),'#1e2530')
d=ImageDraw.Draw(page)
for n,(k,pic) in enumerate(tiles):
 x,y=n%cols*w,n//cols*h
 page.paste(pic,(x,y))
 d.rectangle((x,y,x+24,y+15),fill='#071527')
 d.text((x+3,y+2),k,fill='#b6fce2')
page.save(root/'Work'/f'{mode}_{start}.jpg',quality=94)
