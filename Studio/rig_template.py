"""Copied into each new cut as choreography.py. All coordinates in fit.json are half of input pixels."""
import numpy as np,json,cv2 as cv
from pathlib import Path
from motion import sm
from support import torso
from ribbon import lift
from puppet import read,poly
cfg=json.loads(Path(__file__).with_name("fit.json").read_text(encoding='utf-8-sig'))
edge=cfg.get("edge",[0]*4)
step=cfg.get("step",3)
def common(F):
 # A zero channel remains valid when inspecting an entirely unbound still.
 F.move(1,('breath',0,0))
 if cfg.get('torso'):torso(F,**cfg['torso'])
def swing(F,r,w=1):
 cloth=r.get('material')=='cloth'
 a,b=r.get('degrees',[9,4] if cloth else [17,7])
 ch=r.get('tracks',['dress','hem'] if cloth else ['wind','trail'])
 lag=r.get('delay',0)
 keys=[((ch[0],lag),a,1.2),((ch[1],lag+3),b,2.65)]
 if r.get('path'):
  lift(F,r['path'],keys,w)
 else:
  F.bend(w,r['root'],r['tip'],*keys,rot=r.get('rot',.68))
def main(F):
 permit=1.
 for pin in cfg.get('pins',[]):
  permit=permit*(1-F.zone(pin['polygon'],pin.get('fade',18)))
 for r in cfg.get('zones',[]):
  field=permit*F.zone(r['polygon'],r.get('fade',32))
  if r.get('layers'):field=field*F.matte(r['layers'],r.get('softness',32))
  swing(F,r,field)
def prepare(S):
 # Carve only the opted-in section. Put the supplied underpainting behind it.
 for r in cfg.get('separate',[]):
  fg=read(S.path/('part_%03d.png'%r['layer']))
  mask=poly(fg,r['polygon'])
  fg[:,:,3]=np.minimum(mask,fg[:,:,3])
  if not fg[:,:,3].any():raise ValueError('No visible ink: '+r['name'])
  if r.get('exact',True):
   valid=(fg[:,:,3]>0)&(S.base[:,:,3]>200)
   fg[valid,:3]=S.base[valid,:3]
  m=cv.dilate(fg[:,:,3],np.ones((3,3),'uint8'))
  if 'backing' not in r:raise ValueError("Supply one or more underpainting layers, or [] only for silhouette against transparency")
  bg=Image.new('RGBA',tuple(S.size))
  for i in r['backing']:bg.alpha_composite(Image.open(S.path/('part_%03d.png'%i)).convert('RGBA'))
  reveal=(m>4)&(mask>0)
  if 'reveal' in r:reveal&=poly(fg,r['reveal'])>0
  S.base[reveal]=np.asarray(bg)[reveal]
  S.parts.append((r['name'],fg,lambda F,c=r:swing(F,c),r.get('edge',edge)))
 for eye in cfg.get('eyes',[]):S.eye(*eye['args'],**eye.get('kwargs',{}))
from PIL import Image
