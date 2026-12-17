from pathlib import Path
import sys,os
sys.path.insert(0,str(Path.cwd()))
import editor
from editor import *
import hashlib
initctx()
app=tk.Tk()
app.withdraw()
editor.ROOT=Path('../Work/EditorTest/Studio').resolve()
scene=Player(app,'20')
app.update()
assert scene.photo.width()>0 and scene.photo.height()>0
print('preview',scene.photo.width(),scene.photo.height())
def h():
 return hashlib.sha256(scene.s.frame(46,scene.s.dims('sample'))).hexdigest()
a=h()
scene.vars['wind'].set(.81);scene.queue();scene.refresh()
b=h()
assert a!=b
scene.step(1);scene.grid();scene.swap();scene.draw()
scene.reload()
assert a==h()
scene.load('30')
scene.vars['life'].set(.76);scene.queue();scene.refresh()
a=h()
file=scene.save()
print(file)
assert json.loads(file.read_text())['controls']['life']==.76
scene.close()
s=Scene('30',json.loads(file.read_text())['controls'],file.parent)
assert hashlib.sha256(s.frame(46,s.dims('sample'))).hexdigest()==a
s.release()
print('edited, reloaded, exported variant')
subprocess.run([sys.executable,'render.py','30','--take',str(file),'--modes','check','watch'],check=True)
print('Preview OK')
