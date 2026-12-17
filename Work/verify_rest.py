from pathlib import Path
import json,os,sys,subprocess,time
work=Path(__file__).resolve().parent
dst=work.parent
original=dst/'Studio'
studio=Path((work/'unpacked.txt').read_text())/'Studio'
def task(cwd,*args):
 print(time.strftime('%H:%M:%S'),args[0],args[1],flush=True)
 subprocess.run([sys.executable,'-u',*args],cwd=cwd,check=True)
for i in range(18,29):
 key=f'{i:02d}'
 start=time.perf_counter()
 while True:
  content=(work/'final_pass.log').read_text(encoding='utf-8-sig')
  if f'verify_{key} pass' in content:break
  if 'failed:' in content or f'pass_{key} failed' in content or f'verify_{key} failed' in content or time.perf_counter()-start>700:
   raise RuntimeError(key)
  time.sleep(8)
 task(original,'closeups.py',key)
 task(studio,'reproduce.py',key,'--against',str(dst/'Review'),'--record',str(work/'reproduced'))
print('Rechecked 18-28',flush=True)
