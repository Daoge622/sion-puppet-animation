"""Side by side review of free ends. Supply the previous watch previews in Review/Soft."""
from comparison import *
def make():
 rows=[];items=[]
 names={'21':[('over the bow','胸前主束',[586,482,286,332]),('sunlit thread','左侧亮发束',[178,431,375,442]),('fine cheek curl','脸侧细卷发',[555,499,180,300]),('thread of light','逆光细丝',[610,492,200,227])]}
 titles={'01':'上方卷发','02':'前发','03':'发梢','04':'左侧发束','05':'高马尾','06':'人物网格','07':'领前卷发','08':'远侧长发','09':'前发','10':'前发','11':'左侧发梢','12':'头饰垂带','13':'裙上发束','14':'领口前发','15':'远侧发束','16':'左侧卷发','17':'右侧长发','18':'右侧长发','19':'双飘带','22':'亮面前发','25':'刘海','26':'刘海','28':'头顶卷发','29':'回卷长发','31':'脑后发束','32':'外侧金色发梢'}
 for shot in shots()[:32]:
  k=shot['id'];path=review/'Travel'/(k+'.json')
  regs=[]
  if path.exists():
   q=js(path)
   prev=js(Path('previous_21.json')) if k=='21' else q['quiet']
   active=q['active']
   fac=js(Path(k,'controls.json'))['accent']['parts']
   for n,v in active.items():
    a=prev.get(n,{}).get('range')
    rows.append([k,shot['title'],n,a if a is not None else '新增',v['range'],*v['times'],*fac.get(n,[1,1,0]),q['arm']])
   part=max(fac,key=lambda n:active[n]['range'])
   part={'07':'loop across collar','14':'forelock over the collar','19':'twin ribbons','29':'long return and flyaways'}.get(k,part)
   for n,label,roi in names.get(k,[(part,titles.get(k),None)]):
    v=active[n]
    x,y=v['coord'];h=1024*shot['raw'][1]/shot['raw'][0]
    if not roi:
     w=min(680,max(330,v['range']*3.2))
     roi=[x,y,w,min(h,w*.87)]
    regs.append(dict(label=label,roi=roi,before=prev.get(n,{}).get('range'),after=v['range'],f=v['times'][0],other=v['times'][1]))
  else:
   assert k in ('20','23','24','27','30'),k
   regs.append(dict(label='原构图',roi=[512,320,1024,1024*shot['raw'][1]/shot['raw'][0]],before=None,after=None,f=47,other=507))
  items.append(dict(id=k,title=shot['title'],tag=shot['tag'],motion=shot['motion'],canvas=shot['raw'],regions=regs,keep=not path.exists()))
 with (root/'风量复核.csv').open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f)
  wr.writerow(['编号','镜头','网格','轻风版最大轨迹范围px','加强版最大轨迹范围px','主轴负端帧','主轴正端帧','风倍率','衣料倍率','末梢延迟帧','本镜检查点最大间距变化px'])
  wr.writerows(rows)
 s=Path('compare.html.in').read_text(encoding='utf8')
 for a,b in [('动作对照','风量对照'),('动作复核','风量复核'),('Review/Before','Review/Soft'),('data[1]','data.find(d=>d.id==="21")'),("item.id==='24'","item.keep"),("上版 <strong","轻风版 <strong"),('修订版','加强版'),('focus=true','focus=false'),('id="focus" aria-pressed="true"','id="focus" aria-pressed="false"'),('id="all" aria-pressed="false"','id="all" aria-pressed="true"'),('上版拉伸峰值</button>','摆到一侧</button><button id="opposite">摆到另一侧</button>'),("q('region').onchange=region","q('region').onchange=()=>{region();q('focus').click()}"),("q('peak').onclick","q('opposite').onclick=()=>seek(area.other);q('peak').onclick")]:
  assert a in s,a
  s=s.replace(a,b)
 start=s.index(" q('a').textContent");end=s.index(' layout()',start)
 s=s[:start]+""" const px=n=>n.toFixed(1)+' px'
 q('a').textContent=item.keep?'沿用':area.before===null?'未独立拆出':px(area.before)
 q('b').textContent=item.keep?'沿用':px(area.after)
 q('info').textContent=item.keep?'此镜沿用轻风版。':'数值表示'+area.label+'采样点中最大的轨迹包围框对角线，按画宽 1024 px 折算，包含整体移动。'+(item.id==='21'?'发束重新拆分，端点取样位置有变化。':'')+'两端取自加强版同一点的主方向极值。暂停后两路对齐。'
 q('peak').textContent='◁ '+String(area.f).padStart(3,'0')+' F'
 q('opposite').textContent=String(area.other).padStart(3,'0')+' F ▷'
 """+s[end:]
 (root/'风量.html').write_text(s.replace('__DATA__',json.dumps(items,ensure_ascii=False)),encoding='utf8')
 print(len(items),'shots',len(rows),'surfaces')
if __name__=='__main__':make()
