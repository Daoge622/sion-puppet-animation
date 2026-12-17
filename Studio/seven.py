"""Offline paired player for the seven shots revised after the 52-shot delivery."""
from pathlib import Path
import json
from gallery import shots
ids=['36','37','39','42','49','51','52']
regions=[
 [[306,166,742,640],[332,280,550,640]],
 [[306,166,742,640],[332,280,550,640]],
 [[333,229,854,640],[361,347,585,640]],
 [[0,276,661,640],[0,399,258,640]],
 [[480,154,1024,640],[676,379,1024,640]],
 [[157,290,1560,1465],[0,1356,1560,2758]],
 [[158,275,1708,1200],[204,697,1490,1200]]
]
def build():
 data=[s for s in shots() if s['id'] in ids]
 for item,rects in zip(data,regions):
  item['regions']=rects
  a=Path('../Review/Previous7',item['id']+'.webm')
  if not a.exists():return False
 tpl=Path('seven.html.in').read_text(encoding='utf8')
 Path('../七组修订.html').write_text(tpl.replace('__DATA__',json.dumps(data,ensure_ascii=False)),encoding='utf8')
 return True
if __name__=='__main__':assert build()
