"""A shot preview for this collection. Changes are saved in a separate Takes directory."""
from puppet import *
from PIL import ImageTk
import tkinter as tk
from tkinter import ttk,messagebox
from datetime import datetime
import gc
class Player:
 def __init__(self,root,key):
  self.root=root;self.s=None;self.pending=None;self.process=None;self.take=None
  self.paused=True;self.loading=False;self.playtime=0;self.last=-1;self.size=(840,488)
  root.title('风的间隙   /   动作试调')
  root.geometry('1050x710');root.minsize(810,550);root.configure(bg='#1b2029')
  style=ttk.Style();style.theme_use('clam')
  style.configure('.',font=('Microsoft YaHei UI',10),background='#1b2029',foreground='#ede8de',padding=5)
  style.configure('TScale',troughcolor='#494959',background='#d9ac8d',sliderlength=18)
  style.configure('TButton',background='#3c4556',padding=(12,7))
  style.map('TButton',background=[('active','#5b6378')])
  style.configure('TCombobox',fieldbackground='#313949',arrowcolor='#111111')
  style.map('TCombobox',fieldbackground=[('readonly','#3c4556')],selectbackground=[('readonly','#3c4556')])
  top=ttk.Frame(root);top.pack(fill=tk.X)
  self.codes=[s['key'] for s in json.load(open('scenes.json'))]
  self.keys=ttk.Combobox(top,state='readonly',width=26,values=[s['key']+'    '+s['name'] for s in json.load(open('scenes.json'))])
  self.keys.pack(side=tk.LEFT);self.keys.current(self.codes.index(key))
  self.keys.bind('<<ComboboxSelected>>',lambda e:self.load(self.codes[self.keys.current()]))
  self.mesh=False;self.light=False
  self.btn=ttk.Button(top,text='播放',command=self.toggle);self.btn.pack(side=tk.LEFT,padx=6)
  for text,func in [('网格',self.grid),('切换底色',self.swap),('回到原参数',self.reload),('保存试调',self.save),('导出试看片',self.export)]:
   ttk.Button(top,text=text,command=func).pack(side=tk.LEFT,padx=3)
  self.view=tk.Label(root,bg='#303846',bd=0,width=1,height=1);self.view.pack(fill=tk.BOTH,expand=True,padx=12,pady=2)
  self.view.bind('<Configure>',lambda e:self.resize(e))
  nav=ttk.Frame(root);nav.pack(fill=tk.X,padx=5)
  self.frame=tk.DoubleVar(value=46);self.counter=ttk.Label(nav,width=12);self.counter.pack(side='right')
  self.timeline=ttk.Scale(nav,from_=0,to=N-1,variable=self.frame,command=self.scrub)
  self.timeline.pack(fill=tk.X,expand=True,side='left')
  row=ttk.Frame(root);row.pack(fill=tk.X,padx=7)
  self.vars={};self.labels={}
  for name,label in [('wind','风与头发'),('cloth','衣料'),('life','身体起伏')]:
   val=tk.DoubleVar(value=1)
   self.vars[name]=val
   ttk.Label(row,text=label).pack(side=tk.LEFT,padx=2)
   scale=ttk.Scale(row,from_=0,to=1.24,variable=val,command=self.queue)
   scale.pack(side=tk.LEFT,fill=tk.X,expand=True)
   self.labels[name]=ttk.Label(row,width=5);self.labels[name].pack(side=tk.LEFT)
  self.status=ttk.Label(root,anchor='w',font=('Microsoft YaHei UI',9),foreground='#e1bc99')
  self.status.pack(fill=tk.X,padx=10,pady=4)
  self.load(key);root.after(33,self.tick)
  root.bind('<space>',lambda e:self.toggle());root.bind('<Left>',lambda e:self.step(-1));root.bind('<Right>',lambda e:self.step(1))
  root.protocol('WM_DELETE_WINDOW',self.close)
 def close(self):
  if self.s:self.s.release()
  self.root.destroy()
 def resize(self,e):
  if min(e.width,e.height)<2:return
  self.size=(e.width,e.height)
  self.last=-1
 def step(self,d):
  self.frame.set((round(self.frame.get())+d)%N);self.scrub(0)
 def pause(self):
  self.paused=True;self.btn.config(text='播放')
 def scrub(self,_):
  self.pause();self.last=-1
 def swap(self):
  self.light=not self.light;self.last=-1
 def grid(self):
  self.mesh=not self.mesh;self.last=-1
 def toggle(self):
  if self.paused:
   self.paused=False;self.playtime=time.perf_counter()-self.frame.get()/60;self.btn.config(text='暂停')
  else:self.pause()
 def queue(self,_=None):
  if self.loading:return
  for k,v in self.vars.items():self.labels[k].config(text='%.2f'%v.get())
  if self.pending:self.root.after_cancel(self.pending)
  self.pending=self.root.after(280,self.refresh)
 def reload(self):self.load(self.key)
 def load(self,key):
  self.loading=True;self.key=key;self.pause()
  data=json.loads(Path(key,'controls.json').read_text(encoding='utf-8-sig'))
  for k,v in self.vars.items():
   v.set(float(data[k]));self.labels[k].configure(text='%.2f'%v.get())
  self.loading=False
  self.refresh()
 def refresh(self):
  if self.pending:self.root.after_cancel(self.pending);self.pending=None
  self.loading=True;self.last=-1
  self.status.config(text='正在更新形变网格…');self.root.update_idletasks()
  if self.s:self.s.release();self.s=None;gc.collect()
  self.s=Scene(self.key,{k:round(v.get(),3) for k,v in self.vars.items()},ROOT.parent/'Takes'/'Editor')
  self.status.config(text='拖动滑块后自动刷新。左右键逐帧。切换镜头会放弃未保存的试调，成片不受影响。')
  self.loading=False
  self.draw()
 def tick(self):
  if not self.loading:self.draw()
  self.root.after(15,self.tick)
 def draw(self):
  if not self.s:return
  if not self.paused:self.frame.set(int((time.perf_counter()-self.playtime)*60)%N)
  f=round(self.frame.get())
  if f==self.last:return
  self.last=f;self.counter.config(text='%03d  /  605'%f)
  pic=self.s.img(f,self.s.dims('sample'),self.mesh)
  art=Path('../Review',self.s.name,'art.json')
  if art.is_file():
   rect=json.loads(art.read_text())['crop']
   pic=pic.crop(tuple(round(x*m) for x,m in zip(rect,pic.size*2)))
  scale=min(self.size[0]/pic.width,self.size[1]/pic.height)
  col='#eee7db' if self.light else '#303846'
  page=Image.new('RGB',pic.size,col);page.paste(pic,(0,0),pic)
  page=page.resize(tuple(max(1,round(m*scale)) for m in pic.size),Image.Resampling.BILINEAR)
  self.photo=ImageTk.PhotoImage(page)
  self.view.config(image=self.photo,bg=col)
 def save(self):
  if self.pending:self.refresh()
  dest=ROOT.parent/'Takes'/(self.key+'_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
  dest.mkdir(exist_ok=False,parents=True)
  self.take=dest/'take.json'
  self.take.write_text(json.dumps(dict(key=self.key,controls=self.s.settings),indent=2),encoding='utf8')
  cmd='@echo off\ncd /d "%~dp0..\\..\\Studio"\npython render.py '+self.key+' --take "%~dp0take.json" --modes check HD 4K\npause\n'
  (dest/'Export_HD_4K.cmd').write_text(cmd,encoding='ascii')
  self.status.config(text='已保存    '+str(self.take))
  return self.take
 def export(self):
  if self.process and self.process.poll() is None:
   self.status.config(text='上一份试看片仍在生成中。');return
  self.pause();path=self.save()
  with (path.parent/'render.log').open('w',encoding='utf8') as log:
   self.process=subprocess.Popen([sys.executable,'-u','render.py',self.key,'--take',str(path),'--modes','check','watch','mesh'],stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  self.status.config(text='正在导出透明试看片和网格预览    '+str(path.parent))
  def poll():
   if self.process.poll() is None:self.root.after(1200,poll)
   else:self.status.config(text=('已完成    ' if self.process.returncode==0 else '导出失败，请检查 render.log    ')+str(path.parent))
  self.root.after(1200,poll)
if __name__=='__main__':
 initctx()
 app=tk.Tk()
 keys=[s['key'] for s in json.load(open('scenes.json'))]
 scene=Player(app,sys.argv[1] if len(sys.argv)>1 else ('20' if '20' in keys else keys[0]))
 app.mainloop()
