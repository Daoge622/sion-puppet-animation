from pathlib import Path
import os,zipfile,json,sys,hashlib
home=Path(__file__).resolve().parents[1]
os.chdir(home)
final=Path('Sion_Preview_32.zip')
partial=final.with_suffix('.partial.zip')
html=Path('index.html').read_text(encoding='utf8')
i=html.index("link(movie('4K')")
j=html.index("link(movie('watch')",i)
html=html[:i]+"link(movie('mesh'),'网格 WebM')+"+html[j:]
html=html.replace('透明木偶动画选集','便携预览版').replace('底色和缩放只用于预览，视频均含透明通道。','本包仅含透明预览和源工程，MOV 母版另存。')
meta=json.loads(Path('Work/zip.json').read_text())
notice='这是便携预览包，含 32 组透明 WebM、网格预览、源工程和检查资料。解压后打开 index.html。发丝与嘴线.html 查看 6 组最新变化。风量.html 对比轻风版和加强版，默认显示 21。对照.html 对比最初版和当前版的关节稳定性。Review/Before 和 Review/Soft 内的样片只用于对照。无损 MOV 在正式交付目录的 Films 内，未重复打包。如需重新生成母版，可在 Studio 中运行 python render.py 20 --modes HD 4K，将 20 改为需要的编号。'
with zipfile.ZipFile(partial,'w',compression=zipfile.ZIP_STORED,allowZip64=True) as z:
 z.writestr('index.html',html)
 z.writestr('打开前请读.txt',notice.encode('utf-8-sig'))
 for n in ['使用说明','验收记录']:
  for ext in ['html','md']:
   path=Path(n+'.'+ext)
   s=path.read_text(encoding='utf8')
   if ext=='html':s=s.replace('</nav>','</nav><p>'+notice+'</p>')
   else:s=notice+'\n\n'+s
   z.writestr(str(path),s)
 z.write('文件清单.csv')
 z.write('对照.html')
 z.write('动作复核.csv')
 z.write('风量.html')
 z.write('风量复核.csv')
 z.write('发丝与嘴线.html')
 z.write('发束测点.csv')
 for p in Path('Films').glob('*/*.webm'):
  assert '.partial.' not in p.name
  z.write(p)
 for p in Path('Review').rglob('*'):
  if p.is_file():z.write(p)
 with zipfile.ZipFile(meta['file']) as src:
  for n in src.namelist():z.writestr(n,src.read(n),compress_type=zipfile.ZIP_DEFLATED,compresslevel=3)
with zipfile.ZipFile(partial) as z:
 assert z.testzip() is None
 assert len([p for p in z.namelist() if p.startswith('Films/') and p.endswith('.webm')])==64
 assert len([p for p in z.namelist() if p.startswith('Review/Soft/') and p.endswith('.webm')])==32
 assert len([p for p in z.namelist() if p.startswith('Review/Before/') and p.endswith('.webm')])==32
 assert len([p for p in z.namelist() if p.endswith('/original.png')])==32
 assert len([p for p in z.namelist() if p.endswith('/cover.webp')])==32
 assert not any(p.endswith('.mov') for p in z.namelist())
 print(len(z.namelist()),'members')
partial.replace(final)
hashes=[]
for q in (final,Path(meta['file']),Path('Sion_Next.zip')):
 with q.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 hashes.append(h+'  '+q.name)
 print(q.name,q.stat().st_size,h)
Path('SHA256.txt').write_text('\n'.join(hashes)+'\n')
