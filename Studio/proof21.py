"""Decode extreme poses of the two repaired areas from the lossless master."""
from PIL import Image,ImageDraw
from pathlib import Path
import subprocess,json
s=next(p for p in json.load(open('scenes.json')) if p['key']=='21')
n='21_'+s['name'];source=Path('../Films',n,n+'_4K.mov')
dest=Path('../Review',n,'wind.png')
pts=[42,48,534,557]
proc=subprocess.Popen(['ffmpeg','-v','error','-i',str(source),'-vf','select='+ '+'.join('eq(n\\,%d)'%f for f in pts),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgba','-'],stdout=subprocess.PIPE)
sheet=Image.new('RGB',(1920,1540),'#191e29')
for j,k in enumerate(pts):
 im=Image.frombytes('RGBA',(3840,2400),proc.stdout.read(3840*2400*4))
 for i,box in enumerate([(0,202,285,640),(488,386,681,640)]):
  crop=im.crop([int(3.75*u) for u in box])
  crop.thumbnail((474,732),Image.Resampling.LANCZOS)
  x=j*480;y=i*770
  bg=Image.new('RGB',crop.size,['#192434','#ece6d9','#ece6d9','#192434'][j])
  bg.paste(crop,(0,0),crop);sheet.paste(bg,(x+(480-crop.width)//2,y+30))
  ImageDraw.Draw(sheet).text((x+15,y+2),'21   /   4K   /   F %03d' % k,fill='#f5d397',font_size=18)
assert proc.wait()==0
sheet.save(dest)
sheet.thumbnail((1090,900));sheet.save('../Work/Gust/ends.png')
