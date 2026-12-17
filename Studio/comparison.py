"""Build the offline revision player. The old preview and old readings are
optional review data, independent of rendering the current puppet."""
from pathlib import Path
import json,csv
from gallery import shots
root=Path('..')
review=root/'Review'
def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def make():
 items=[];lines=[]
 for shot in shots()[:32]:
  k=shot['id'];tag=shot['tag']
  old=js(review/'Before'/(k+'.json'));new=js(review/'measurements'/(k+'.json'))
  regions=[]
  for title,a in old.items():
   b=new[title]
   assert a['points']==b['points'],(k,title)
   unit=1024/a['width']
   x,y=zip(*a['points'])
   w=max(353,(max(x)-min(x))*unit+208)
   h=max(216,(max(y)-min(y))*unit+145)
   roi=[(min(x)+max(x))/2*unit,(min(y)+max(y))/2*unit,w,h]
   oq,nq,ot,nt=[round(r[f]*unit,3) for f in ['max_length_change','travel'] for r in [a,b]]
   regions.append(dict(label=title,roi=roi,before=oq,after=nq,f=a['peak'],now=b['peak'],count=len(x)))
   lines.append([k,shot['title'],title,b['surface'],len(x),oq,nq,a['peak'],b['peak'],ot,nt,'原样保留' if k=='24' else '重新绑定'])
  items.append(dict(id=k,title=shot['title'],tag=tag,motion=shot['motion'],canvas=shot['raw'],regions=regions))
 assert len(items)==32
 with (root/'动作复核.csv').open('w',encoding='utf-8-sig',newline='') as f:
  out=csv.writer(f)
  out.writerow(['编号','镜头','检查部位','网格','采样点数','旧版最大间距变化px','修订最大间距变化px','旧版峰值帧','修订峰值帧','旧版最大轨迹包围框对角线px','修订最大轨迹包围框对角线px','处理'])
  out.writerows(lines)
 s=Path('compare.html.in').read_text(encoding='utf8')
 (root/'对照.html').write_text(s.replace('__DATA__',json.dumps(items,ensure_ascii=False)),encoding='utf8')
 print(len(items),'shots',len(lines),'checks',sum(1 for i in lines if i[6]<i[5]),'improved')
 print('largest current deviation outside 24',max((r[6],r[0]) for r in lines if r[0]!='24'))
if __name__=='__main__':make()
