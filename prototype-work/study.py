from refs import *
from PIL import Image
import io,concurrent.futures as ft
def show(i):
 try:
  p=page(i)
  stats=' '.join(p.select_one('.stats_table').stripped_strings)
  u=p.select_one('img[src*="steamusercontent.com/ugc/"]')['src'].split('?')[0]
  data=requests.get(u,timeout=15).content
  im=Image.open(io.BytesIO(data))
  print(i,ascii(p.title.string),stats,im.n_frames,im.size,flush=True)
  if im.n_frames>1:
   pic=Image.new('RGB',(4*310,180))
   for j in range(4):
    im.seek(j*im.n_frames//4)
    thumb=im.convert('RGB');thumb.thumbnail((310,180));pic.paste(thumb,(j*310,0))
   pic.save('study%d.jpg'%i,quality=93)
 except Exception as e:print(i,repr(e))
with ft.ThreadPoolExecutor(5) as ex:list(ex.map(show,[974416417,1289832516,2832796442,2838102718,1375031246,2863219026,950770218,940169635]))
