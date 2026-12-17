from pathlib import Path
import json,csv,sys,os,hashlib
from PIL import Image
import numpy as np
work=Path(__file__).resolve().parent
home=work.parent
sys.path.insert(0,str(home/'Studio'))
from gallery import shots
db=json.loads(Path('sources.json').read_text(encoding='utf8'))
zipinfo=json.loads((work/'zip.json').read_text())
assert hashlib.sha256((home/zipinfo['file']).read_bytes()).hexdigest()==zipinfo['sha256']
old={'01','03','07','08','11','13','16','20','22'}
allshots=shots()
large=0;small=0;draft=0;eyes=0;lines=[];rows=[];gmins=[];gmax=[];virtual=[];nmesh=0;ratio=[];p95=[];adiff=[];nareas=[]
assert len(allshots)==len(db)==32
def take(p):return json.loads(p.read_text(encoding='utf8'))
for d in allshots:
 k=d['id']
 if '--sample' in sys.argv and not (work/'reproduced'/(k+'.json')).exists():continue
 src=db[d['name']]
 assert src['zip_matches'] and src['pixels_checked']==src['layers']+1
 test=home/'Review'/d['tag'];folder=home/'Films'/d['tag']
 out=take(test/'audit.json');g=take(test/'geometry.json');still=take(test/'art.json')
 trace=take(test/'coverage.json')
 restore=take(work/'reproduced'/(k+'.json'))
 assert len(trace['samples'])==28
 assert len(list(folder.iterdir()))==4
 for name in ['cover.webp','neutral.png','neutral_delta.png','detail.png','leaks.png','4K_decoded.jpg','046.jpg','mesh.jpg']+(['eyes.png'] if still['eye_animation'] else []):
  with Image.open(test/name) as pic:pic.verify()
 eyes+=int(still['eye_animation']);p95.append(still['atlas']['p95'])
 assert g['max_loop_error']==0
 gmins.extend(i['area_ink'][0] for i in g['meshes'])
 gmax.extend(i['area_ink'][1] for i in g['meshes'])
 nmesh+=len(g['meshes'])
 nareas.append(still['atlas']['visible']);adiff.append(still['atlas']['delta_over_32'])
 for mode,meta in out.items():
  master=mode in ['4K','HD']
  path=folder/(d['tag']+'_'+mode+('.mov' if master else '.webm'))
  status=path.stat()
  assert (status.st_size,status.st_mtime_ns)==(meta['bytes'],meta['mtime']),path
  assert meta['frames_decoded']==606 and meta['r_frame_rate']=='60/1'
  assert 0<meta['alpha_range'][0]<=meta['alpha_range'][1]<1
  assert status.st_mtime>=max(Path(k,'controls.json').stat().st_mtime,Path(k,'choreography.py').stat().st_mtime,Path('surface.frag').stat().st_mtime),k
  if master:
   assert [meta['width'],meta['height']]==d['large' if mode=='4K' else 'hd']
   assert meta['lossless_frames_matched']==[0,50,119,460,605]
   assert restore[mode]==take(test/(mode+'_digest.json'))
   assert meta['codec_name']=='qtrle' and meta['pix_fmt']=='argb'
   assert abs(float(meta['duration'])-10.1)<.0001
  else:
   assert meta['codec_name']=='vp9' and meta['tags']['alpha_mode']=='1'
  if mode=='4K':
   a,b,c=meta['step_604_605_0_1']
   q=b/((a+c)/2);ratio.append(q)
   assert take(test/'detail.json')['mtime']==status.st_mtime_ns
   large+=status.st_size
  elif mode=='HD':small+=status.st_size
  else:draft+=status.st_size
  rows.append([k,d['name'],d['title'],mode,path.relative_to(home).as_posix(),status.st_size,meta['width'],meta['height'],606,60,'10.10',meta['codec_name'],meta['pix_fmt'],'是',len(meta.get('lossless_frames_matched',[])),*['%.6f'%float(x) for x in meta['step_604_605_0_1']]])
 assert len(out)==4
 group='替换' if k in old else '新增' if int(k)>22 else '沿用'
 text=d['motion']+' '+d['note']
 size='×'.join(map(str,d['large']))
 lines.append(f"| [{k}　{d['title']}](index.html#{k}) | {d['name']} | {group} | {size} | {len(g['meshes'])} | {q:.3f} | {text} |")
print(len(lines),'masters',large,small,'previews',draft,'meshes',nmesh,'eye count',eyes,'area',min(gmins),max(gmax),'ratio',min(ratio),max(ratio),'p95',max(p95),'changed',sum(adiff)/sum(nareas))
if '--sample' in sys.argv:sys.exit()
assert min(gmins)>0 and len(rows)==128 and len(ratio)==32
assert len(list((home/'Films').rglob('*.mov')))==64 and len(list((home/'Films').rglob('*.webm')))==64
assert not list((home/'Films').rglob('*.partial.*'))
with (home/'文件清单.csv').open('w',newline='',encoding='utf-8-sig') as file:
 writer=csv.writer(file)
 writer.writerow(['编号','素材名','预览标题','版本','相对路径','字节数','宽','高','帧数','帧率','时长秒','编码','解码报告像素格式','逐帧有透明通道','母版无损核对帧数','604到605帧差','605到0帧差','0到1帧差'])
 writer.writerows(rows)
import zipfile
with zipfile.ZipFile(work/'Anatomy'/'PreviewBefore.zip') as backup:
 for d in allshots:
  k=d['id'];tag=d['tag']
  current=take(home/'Review'/tag/'audit.json')
  before=json.loads(backup.read('Review/'+tag+'/audit.json'))
  for m,i in current.items():
   assert (i['mtime']==before[m]['mtime'])==(k=='24'),(k,m)
  assert (home/'Review/Before'/(k+'.webm')).read_bytes()==backup.read('Films/'+tag+'/'+tag+'_watch.webm')
  if k=='24':
   assert current==before
   for suffix in ['watch','mesh']:
    fname='Films/'+tag+'/'+tag+'_'+suffix+'.webm'
    assert backup.read(fname)==(home/fname).read_bytes()
with open(home/'动作复核.csv',encoding='utf-8-sig') as inp:
 metrics=list(csv.reader(inp))[1:]
assert len(metrics)==49 and sum(float(r[6])<float(r[5]) for r in metrics)==46
assert all(float(r[5])>=float(r[6]) for r in metrics)
assert len(take(home/'Review/30_shion_hand_01/rebuild_check.json'))==4
summary='\n'.join(f"| [{k}　{t}](对照.html#{k}) | {zone} | {float(a):.2f} | {float(b):.2f} | {peak} |" for k,t,zone,_,_,a,b,peak,*rest in metrics if k in '02 05 07 09 10 13 14 17 18 19 21 22 24 26'.split())
keep={'20','23','24','27','30'}
with zipfile.ZipFile(work/'Gust'/'Sion_Preview_32.zip') as prev:
 for d in allshots:
  k=d['id'];tag=d['tag']
  oldaudit=json.loads(prev.read('Review/'+tag+'/audit.json'))
  now=take(home/'Review'/tag/'audit.json')
  for mode in now:assert (oldaudit[mode]['mtime']==now[mode]['mtime'])==(k in keep),(k,mode)
  assert (home/'Review/Soft'/(k+'.webm')).read_bytes()==prev.read('Films/'+tag+'/'+tag+'_watch.webm')
  if k in keep:assert now==oldaudit
  else:assert (home/'Review/Travel'/(k+'.json')).exists()
assert (home/'Review/21_ev224a01/wind.png').is_file()
trace21=take(home/'Review/21_ev224a01/rim_trace.json')
assert not trace21['islands_6plus'] and len(trace21['bright_runs'])==606
rim=np.array([sum(r[1][0])*.5 for r in trace21['bright_runs']])
assert abs(rim-np.roll(rim,1)).max()<=5
with zipfile.ZipFile(work/'Locks'/'PreviewBefore.zip') as prev:
 for d in allshots:
  k=d['id'];tag=d['tag']
  changed=k in ['02','09','10','14','18','21']
  oldaudit=json.loads(prev.read('Review/'+tag+'/audit.json'))
  now=take(home/'Review'/tag/'audit.json')
  for mode in now:assert (oldaudit[mode]['mtime']!=now[mode]['mtime'])==changed,(k,mode)
  if changed:assert (home/'Review/Focus'/(k+'.webm')).read_bytes()==prev.read('Films/'+tag+'/'+tag+'_watch.webm')
lip=take(home/'Review/Focus/mouth.json')['contrast']
assert len(lip)==606 and min(lip)==80 and max(lip)==87
report=f"""# 风的间隙　·　成片验收记录

32 组均已渲染。每组有 HD 和 4K 两份透明无损母版、透明观看片和网格片各一份。每条 606 帧，60 FPS，10.10 秒。交付共 128 条视频，64 条母版约 {(large+small)/1e9:.2f} GB，64 条预览约 {draft/1e9:.2f} GB。容量按十进制计算。[文件清单](文件清单.csv) 列出各文件的尺寸、大小、编码及循环帧差。

## 发丝和嘴线专项修订

[专项对照](发丝与嘴线.html)使用上轮加强版作为左侧参照。此次更新 02、09、10、14、18、21 共六组，重新生成 24 条成片。其余 26 组沿用上轮成片。保留全部原始输入。

- 18 的原始画面有很短的嘴线，透明输入和头部层里已非常淡。用同名原画恢复该处，保留原画的小嘴和闭口表情。按 606 帧 HD 母版检测嘴部位置 36×28 像素区域，绿色通道中位数和最低值的差值为 80 至 87。[原画与嘴线](Review/Focus/mouth.png)和[整段数据](Review/Focus/mouth.json)可查。已有资料不足以区分抠图、降噪或导出哪个环节使线条变淡。
- 09、10 原来的右侧后发与身体共享局部权重。肩线受保护后，发中摆得多，外侧发尾反而收住。这次分开后发、细亮发束和领前发束。14 同类处理。02 解开裁边限制，21 分离右侧亮发，保持左侧和胸前的修补。
- [发束测点](发束测点.csv)按同一处画面笔画选择网格点，记录面积以外的实际移动趋势。贴身、碰到手或肩的发梢可能停住，不能机械要求每个测点都比上一个大。WebM 在细亮线和嘴线上会有压缩差异。

## 相对轻风版的累计修订

本轮在轻风版上累计更新 27 组，共 108 条文件。20 的长发已有足够摆幅，23、24、27、30 保留手部动作。五组沿用镜头的文件信息与上次记录一致。可用[风量对照](风量.html#21)看轻风版和当前成片，旧片在 Review/Soft。

- 21 按原走向接回左下两条残缺背光细发，去掉悬空色块。胸前分出三层发丝，补齐被遮挡的领口、蝴蝶结边缘和交叉高光。左侧亮发束的最大轨迹范围从 97.05 增至 129.11，胸前主束从 49.92 增至 74.06。颈肩测点最大间距变化 1.009。见[四个极值附近的母版抽帧](Review/21_ev224a01/wind.png)。
- 另从 21 的 1920×1200 透明母版逐帧解码左侧局部。在画面第 1106 行跟踪亮发丝横截面，实际横向范围为 {np.ptp(rim):.1f} 个 HD 像素，最大相邻跳动 {abs(rim-np.roll(rim,1)).max():.1f} 像素，跨循环为 {abs(rim[0]-rim[-1]):.1f} 像素。在 x=0 至 515、y=320 至 1199 内，以 Alpha 32/255 为阈值，未发现不触边且面积至少 6 像素的孤立块。详见[逐帧记录](Review/21_ev224a01/rim_trace.json)。
- 风量表中的范围为 606 帧中各采样点的轨迹包围框对角线最大值，画宽折算到 1024 像素。网格采样包含整体运动，重新拆分的 21 对应区域有差异。详见[分层记录](风量复核.csv)。06 将前臂与手腕旋转合成，手与卡片间距变化在测量精度内为零。
- [后续导入说明](Studio/风量与换图.md)包含独立建档和试摆步骤。换图测试用 21 的原 ZIP 新建独立工程，另行标记试摆区域，导出并解码两条 606 帧透明预览。示例绑定不含成片中的逐束修补。新素材需要重新标注轮廓、承重点与补画区域。

## 身体动作与最初预览对照

从最初预览起，累计 31 组重新绑定并重渲染，每组重新输出四条视频。第 24 组按要求原样保留，核对了四个文件的大小、时间与原验收记录，并逐字节比对两条 WebM。上版观看片另存于 Review/Before，仅供[新旧对照](对照.html#02)使用。成片目录仍为 128 条。

- 肩胸、贴身衣料和袖中的前臂共享身体动作。02 分开领结的两条带尾。09、10、14 分开右肩前的发束并补齐遮挡处。17、18 保持手、杯口或手掌和衣袖的接触。26 收住白衫的横向摆动。
- 03、11、13、15 的小腿保持原位，风留给裙子两侧。19 围绕袖子下端轻微转动，20 保留左下方的松袖和前卷。16、23、27、30 限制掌面形变，保留手腕和手指的动作。
- [12 组实片轮廓叠帧](Review/轮廓叠帧.png) 从交付的透明观看片与上版观看片中取相同的两个时刻。红色取第 0 帧，青色取上版标记点间距变化最大的帧。观察领口、肩缝、发梢及膝下轮廓的分离程度。叠帧包含整体运动，和下表的局部拉伸含义不同。
- 逐帧核对 49 个局部区域。相对上版，46 处变化减小，08 前景手掌、24 握点和 29 支撑脚保持原值。两点间距变化以静止网格为基准，取区域内所有检查点对在 606 帧内的最大绝对差，统一折算至画宽 1024 像素。这个数值不包含整体平移与转动，只反映所选网格点之间的拉伸。全部结果见[动作复核表](动作复核.csv)。

| 镜头 | 区域 | 上版 px | 本版 px | 上版峰值帧 |
| --- | --- | --- | --- | --- |
{summary}

## 素材与画面

- 已按本次输入逐组复核 32 张原图和 394 张基础分层。比对解压目录及同名 ZIP 的清单、原图、分层与可用表情。包含 9 组覆盖版及后加的 10 组。保留了 39 张实际存在的辅助表情图。10 缺少清单所列的 eyes_closed.png，使用原眼形、睫毛和眼皮遮罩完成眨眼。
- 以原画可见纹理为主，利用输入分层分离发束、衣物和手，补回运动时会露出的局部。{nmesh} 个形变表面服务于 32 个镜头，部分近景在同一网格内局部控制。{eyes} 组具有可见眼睑动画。对闭眼、背影、遮眼及手部特写保留原姿势。
- 已查看每组母版的深浅底抽帧，并检查局部、眼部和轮廓标记。排查过刘海压住眼睑时的残线、卷发转折、裙边、指根和透明边界。将预乘颜色和透明度一起处理，抑制插值过冲形成的亮线。第 03 组仅在本版显示时移去叠在小腿上的草叶。第 31 组移去原画中的石块，输入保留。
- 静止对照在原始尺寸计算。比较预乘 RGBA 的最大通道误差，统计范围为任一图中透明度高于 32/255 的像素。31 排除石块遮罩。合计 {sum(nareas):,} 个纳入像素中，差值超过 32/255 的占 {100*sum(adiff)/sum(nareas):.3f}%。该统计包含局部补画和遮挡修整，不能单凭这个比例判断动态观感。

## 解码、循环和源工程复算

- 全部 128 条视频解码至结尾，共 {len(rows)*606:,} 帧。逐帧缩到长边 512 检查透明度，所有帧均有透明区和实色区。两档 MOV 为 8 位 ARGB 的 QuickTime Animation，WebM 用 libvpx-vp9 解码透明通道。通用探测器可能只报告 yuv420p。
- 64 份母版逐份核对第 0、50、119、460、605 帧。全分辨率 RGBA 解码值与编码前的 SHA-256 相符，累计 320 帧。再用另行解压的工程独立复算这 320 帧，摘要也一致。上一轮另行从工程包完整重做第 30 组，本轮保留该镜头。两份 MOV 的全文件哈希与交付版一致。两份 WebM 核对完整解码后的 YUVA 哈希，结果一致。详见 [第 30 组复验数据](Review/30_shion_hand_01/rebuild_check.json)。
- 逐帧检查各形变网格的可见区域，三角形相对静止面积范围为 {min(gmins):.4f} 至 {max(gmax):.4f}，未发现反向三角形。面积变化较大的弯曲内侧及透明边缘仍需结合画面判断。每组另取静止及 27 个运动时刻检查细缝、孤立区域和内部空隙。
- 四种输出规格在渲染器中的虚拟第 606 帧与第 0 帧相同。视频保留第 605 帧作为最后一帧。下表的接缝比取 4K 成片缩小后的预乘 RGBA 平均绝对帧差，分子为 605 到 0，分母为 604 到 605 和 0 到 1 的平均。32 组范围为 {min(ratio):.3f} 至 {max(ratio):.3f}，衔接处未测到突增。个别播放器切换循环时仍可能等待解码。WebM 是有损预览，循环回到首帧时会有轻微压缩纹理差异。第 27 组的网格片在 605 到 0 的平均通道差约为 0.14（满量程 255），同一镜头的 4K 母版约为 0.008。合成应采用 MOV 母版。
- 本次源工程 ZIP 共 {zipinfo['files']} 个文件，已测试压缩包完整性并逐文件比对。源工程 ZIP 的 SHA-256 为
""" + '\n'+chr(96)*3+'\n'+zipinfo['sha256']+'\n'+chr(96)*3+'\n'+"""
## 可见限制

- 视觉检查使用抽帧、局部放大和循环预览。逐帧程序检查覆盖了完整视频，未对全部帧逐帧人工观看。建议在最终合成比例、背景和剪辑速度下再看一次发丝与袖口边缘。
- 4K 保留原构图，原画本身的柔焦、线条分辨率、残留辉光和裁边仍在。少量发梢小于单个源像素，在极端底色下可能显出淡边。局部补全受原有遮挡关系限制，眼睑近看可能比原画线条更规整。
- 动作按这一批构图设定。手部、双人接触、已闭眼近景的幅度比长发全身画面更小。大幅修改参数后应重做几何、遮挡与回环检查。无附加背景和额外镜头运动。

## 分镜核对表

点击编号可进入对应预览。“沿用”指沿用现有素材包，这些镜头也参加了本次成片检查。网格列是独立形变表面的数量。

| 镜头 | 素材 | 来源 | 4K 尺寸 | 网格 | 接缝比 | 动作与检查重点 |
| --- | --- | --- | --- | --- | --- | --- |
""" + '\n'.join(lines)+'\n'
(home/'验收记录.md').write_text(report,encoding='utf8')
from reading import generate
generate()
print('Validated',len(rows),'movies')
