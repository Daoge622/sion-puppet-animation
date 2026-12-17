"""Re-render reference frames and compare hashes with the released masters.
Run on the same GPU driver and library versions for a bit-for-bit comparison."""
from puppet import *
import hashlib,argparse
def check_scene(k,base):
 m=Scene(k)
 t=base/m.name
 rec={}
 for mode in ['HD','4K']:
  digests=json.loads((t/(mode+'_digest.json')).read_text())
  assert set(digests)=={'0','50','119','460','605'}
  frames={f:hashlib.sha256(m.frame(int(f),m.dims(mode))).hexdigest() for f in digests}
  rec[mode]=frames
  assert frames==digests,(k,mode,'Different pixels',list(n for n in frames if frames[n]!=digests[n]))
  assert hashlib.sha256(m.frame(606,m.dims(mode))).hexdigest()==digests['0'],(k,mode,'wrap')
 assert m.frame(0,m.dims('watch'))==m.frame(606,m.dims('watch'))
 assert m.frame(0,m.dims('mesh'),True)==m.frame(606,m.dims('mesh'),True)
 m.release()
 return rec
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('keys',nargs='*')
 a.add_argument('--against',type=Path,default=TEST)
 a.add_argument('--record',type=Path)
 opt=a.parse_args()
 initctx()
 for k in opt.keys or [m['key'] for m in json.load(open('scenes.json'))]:
  r=check_scene(k,opt.against)
  if opt.record:
   opt.record.mkdir(parents=True,exist_ok=True)
   (opt.record/(k+'.json')).write_text(json.dumps(r,indent=1))
  print(k,'HD / 4K  5 + 5 digests OK, all 4 loops OK',flush=True)
