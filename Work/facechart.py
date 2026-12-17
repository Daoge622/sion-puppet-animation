from PIL import Image,ImageDraw
from pathlib import Path
import sys
k=sys.argv[1]; x,y,w,h,step,z=map(int,sys.argv[2:8])
a=Image.open(k+'/original.png').crop((2*x,2*y,2*(x+w),2*(y+h))).resize((z*w,z*h))
d=ImageDraw.Draw(a,'RGBA')
for i in range(0,w,step):
 d.line((z*i,0,z*i,z*h),fill=(33,171,198,120))
 d.text((z*i,0),str(x+i),stroke_width=1,stroke_fill='#1E2530')
 d.text((z*i,z*h-15),str(x+i),stroke_width=1,stroke_fill='#1E2530')
for j in range(0,h,step):
 d.line((0,z*j,z*w,z*j),fill=(33,171,198,120))
 d.text((0,z*j),str(y+j),stroke_width=1,stroke_fill='#1E2530')
 d.text((z*w-19,z*j),str(y+j),stroke_width=1,stroke_fill='#1E2530')
a.save('../Work/grid.png')
