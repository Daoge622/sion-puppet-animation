"""Run from Studio. A fresh project is deliberately inert until free areas have been marked."""
from pathlib import Path
import json,sys,subprocess,argparse,os
os.chdir(Path(__file__).resolve().parent)
def run(*args):subprocess.run([sys.executable,*args],check=True)
p=argparse.ArgumentParser()
p.add_argument("key",nargs="?",default='01')
p.add_argument('--stage',choices=['fit','preview','masters'],default='fit')
p.add_argument('--replace',action='store_true')
p.add_argument('--limit',type=float,default=1.5,help='distance change, at width 1024')
opt=p.parse_args();k=opt.key
labels=json.loads(Path('anchors.json').read_text(encoding='utf-8-sig'))[k]
if opt.stage!='fit' and not opt.replace:
 scene=next(m for m in json.load(open('scenes.json')) if m['key']==k)
 dest=Path('../Films',k+'_'+scene['name'])
 if any(dest.glob('*.webm')) or (opt.stage=='masters' and any(dest.glob('*.mov'))):
  p.error('成片已存在。要替换该镜头，请加 --replace')
if not labels or any(len(v)<3 for v in labels.values()):p.error('请在 anchors.json 为肩胸或承重部位标记至少三点')
run('stills.py',k)
run('render.py',k,'--modes','check')
run('measure_support.py',k)
run('windcheck.py',k)
run('coverage.py',k)
report=json.loads(Path('../Review/Travel',k+'.json').read_text())
print('支撑间距最大变化',report['arm'],'限制',opt.limit,flush=True)
if report['arm']>opt.limit:sys.exit('请收紧检查区的柔性权重，复看肩、膝或握点')
if max(r['range'] for r in report['active'].values())<.1:sys.exit('未检测到有效动作，检查绑定')
if min(r[0] for r in report['area'])<.22:sys.exit('局部网格过度挤压，先检查形变')
if opt.stage!='fit':
 modes=['watch','mesh']+(['HD','4K'] if opt.stage=='masters' else [])
 run('render.py',k,'--modes',*modes,*(['--replace'] if opt.replace else []))
 run('audit.py',k)
 if opt.stage=='masters':run('reproduce.py',k,'--against','../Review','--record','../Review/restore')
print('请查看 Review/Travel 的摆幅图、网格、neutral_delta.png 和 leaks.png，并核查成片抽帧。')
