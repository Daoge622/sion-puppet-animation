import json,subprocess,sys
from pathlib import Path
from PIL import Image
root=Path.cwd()
a=root/'work/sion_fixture'
(a/'layers').mkdir(parents=True)
im=Image.open('outputs/Reed/layers/hair/hair_back_top_wisp.png')
l,t,r,b=im.getbbox()
part=im.crop((l,t,r,b))
part.save(a/'layers/细发.png')
ref=Image.new('RGBA',(555,333))
ref.alpha_composite(part,(60,28))
ref.save(a/'original.png')
wd=root/'work/sion_check2'
subprocess.run([sys.executable,'outputs/sion-puppet/scripts/new_project.py',a,wd],check=True)
cfg=wd/'binding.json'
data=json.loads(cfg.read_text())
row=data['layers'][0]
assert row['offset']==None
row.update(offset=[60,28],bends=[dict(root=[60+r-l,28],tip=[60,28+b-t],keys=[[0,20,0,.5,1],[1,-12,7,0,2]])])
data['order_confirmed']=True
cfg.write_text(json.dumps(data))
for mode in ['sample','movie']:
 subprocess.run([sys.executable,'fit.py',mode],cwd=wd,check=True)
assert (wd/'pose_000.png').read_bytes()==(wd/'pose_606.png').read_bytes()!=(wd/'pose_055.png').read_bytes()
