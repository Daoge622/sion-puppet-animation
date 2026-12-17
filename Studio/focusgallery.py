"""Compare the previous stronger pass against released hair & facial corrections."""
from comparison import *
def make():
 folder=review/'Focus'
 labels={'09':'画面右侧三段发束独立运动，后发从肩后掠过。','10':'领前发束和外侧亮发束错开回摆，保留肩部轮廓。','14':'外侧细束独立转向，手与白袖保持接触。','18':'原透明图中的嘴线接近肤色。这一笔取自同名原画，再叠回头部。','02':'右下方的亮发束与横跨的细丝分离，移出画面时保持弧形。','21':'右侧逆光发束沿肩部滑动，保留左侧和胸前已修订的发丝。'}
 frames={'rim stream':('外侧亮发',[878,418,344,461]),'back cascade':('肩后发束',[897,490,294,352]),'forelock over the collar':('领前发束',[745,512,264,276]),'porcelain lock':('右下交叉处',[909,482,296,346]),'copper glint':('右侧逆光发束',[888,412,369,469])}
 items=[];rows=[]
 for k,note in labels.items():
  s=next(x for x in shots() if x['id']==k)
  if k=='18':
   regs=[dict(label='脸部',roi=[548,208,348,236],f=50,other=173,old=[],new=[]),dict(label='嘴线',roi=[563,253,109,84],f=50,other=173,old=[],new=[])]
  else:
   regs=[]
   for t in js(folder/(k+'_points.json')):
    label,roi=frames[t['part']]
    a,b=t['extremes']
    regs.append(dict(label=label,roi=roi,f=a,other=b,old=t['old'],new=t['new']))
    for i,(pt,old,new) in enumerate(zip(t['points'],t['old'],t['new'])):rows.append([k,s['title'],label,i+1,*pt,round(old,2),round(new,2)])
  items.append(dict(id=k,tag=s['tag'],title=s['title'],motion=note,canvas=s['raw'],regions=regs))
 with (root/'发束测点.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['编号','标题','发束','顺序','取样x','取样y','上轮摆幅px','本轮摆幅px']);w.writerows(rows)
 h=Path('compare.html.in').read_text(encoding='utf8')
 for a,b in [('动作对照','发丝与嘴线'),('32 镜','6 镜'),('动作复核.csv','发束测点.csv'),('data[1]','data[0]'),('Review/Before/','Review/Focus/'),('上版拉伸峰值</button>','姿态 A</button><button id="other">姿态 B</button>'),("q('peak').onclick","q('other').onclick=()=>seek(area.other);q('peak').onclick"),('上版 <strong','上轮加强版 <strong'),('测量表 ↓</a>','测量表 ↓</a><a href="Review/Focus/mouth.png" target="_blank">18 嘴线原图 ↗</a>'),("q('region').onchange=region","q('region').onchange=()=>{region();q('focus').click()}"),('font:16px/1.3 Consolas','font:14px/1.3 Consolas')]:
  assert a in h,a
  h=h.replace(a,b)
 i=h.index(" q('a').textContent");j=h.index(" layout()",i)
 h=h[:i]+""" const fmt=a=>a.map(v=>v.toFixed(1)).join(' → ')+' px'
 const lips=item.id==='18'
 q('a').textContent=lips?'原包纹理':fmt(area.old)
 q('b').textContent=lips?'原画嘴线':fmt(area.new)
 q('info').textContent=lips?'上下或左右两路视频均为压缩预览。右上角可查看原画、拆层包与 HD 母版的放大对照。':'数字按从头顶到发尾的顺序排列。每个数字表示同一处网格点 606 帧内的轨迹包围框对角线，按画宽 1024 像素折算。两侧暂停后对齐。'
 q('peak').textContent='◁ '+String(area.f).padStart(3,'0')+' F'
 q('other').textContent=String(area.other).padStart(3,'0')+' F ▷'
 """+h[j:]
 (root/'发丝与嘴线.html').write_text(h.replace('__DATA__',json.dumps(items,ensure_ascii=False)),encoding='utf8')
 print(len(items),len(rows))
if __name__=='__main__':make()
