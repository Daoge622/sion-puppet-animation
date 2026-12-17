import json
from pathlib import Path
items=json.load(open('Studio/scenes.json'))
blinks=[
[1.26,5.68,8.66],[.94,4.45,8.72],[1.77,6.83],[],[1.60,4.85,8.94],[2.18,7.3],[.98,4.89,8.1],[1.6,6.7],[1.08,5.17,8.86],[1.9,6.53],[2.07,7.1],[1.99,5.8,9.08],[1.55,6.46],[.85,4.46,8.48],[1.5,6.26],[1.19,5.58,8.73],[1.89,6.74],[1.55,5.72,9.2],[1.15,5.91],[.77,4.63,8.91],[],[2.94,7.57]]
for i,row in enumerate(items):
 slow=i+1 in (9,10,13,14,17,18,19,22)
 speed=1.18 if slow else 1
 b=blinks[i]
 def beat(n,t):
  return [t,round(speed*(.125+.014*(n%2)),3),.075 if n!=1 else .09,round((.205+.025*(n%2))*speed,3)]
 cfg=dict(wind=1.,cloth=1.,life=1.,blinks=[beat(n,t) for n,t in enumerate(b)],partner=([beat(0,3.6),beat(1,8.76)] if i+1 in (11,13) else []),
      looks=[[round(t+.09,3),round(min(t+1.54,9.77),3),[.68,-.61,.43][n]*(-1 if i+1 in (5,8,16) else 1)] for n,t in enumerate(b)])
 p=Path('Studio',row['key'],'controls.json')
 if not p.exists():p.write_text(json.dumps(cfg,indent=1))

