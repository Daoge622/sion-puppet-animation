from pathlib import Path
import os,sys,zipfile,json,hashlib
home=Path(__file__).resolve().parents[1]
os.chdir(home)
src=Path('Studio')
dst=home/'Sion_Studio_32.zip'
temp=dst.with_suffix('.partial.zip')
files=sorted(p for p in src.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
assert len([p for p in files if p.name=='choreography.py'])==32
assert len([p for p in files if p.name.startswith('part_')])==394
assert len([p for p in files if p.name=='original.png'])==32
assert len([p for p in files if 'expressions' in p.parts])==39
for p in files:
 if p.suffix=='.py':compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for p in files:z.write(p,arcname=p.as_posix())
h=hashlib.sha256(temp.read_bytes()).hexdigest()
dest=Path('Work')/('Unpack_'+h[:8])
with zipfile.ZipFile(temp) as z:
 assert z.testzip() is None
 z.extractall(dest)
for f in files:
 assert f.read_bytes()==(dest/f).read_bytes(),f
temp.replace(dst)
print('Verified',len(files),dst.stat().st_size,h,dest)
Path('Work/unpacked.txt').write_text(str(dest.resolve()),encoding='utf8')
Path('Work/zip.json').write_text(json.dumps(dict(file=dst.name,sha256=h,files=len(files),size=dst.stat().st_size)),encoding='utf8')
