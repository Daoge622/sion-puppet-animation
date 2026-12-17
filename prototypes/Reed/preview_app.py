import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import render as r
import json,time,sys
from pathlib import Path
root=tk.Tk()
if '--check' in sys.argv:root.withdraw()
root.title('诗音节奏测试 · 二维关键帧   /   10.1 s    ·    60 fps')
root.configure(bg='#1b1a28')
view=tk.Label(root,bg='#1b1a28',bd=0)
view.pack()
panel=ttk.Frame(root,padding=10)
panel.pack(fill='x')
frame=tk.IntVar(value=0)
wind=tk.DoubleVar(value=r.settings['wind'])
life=tk.DoubleVar(value=r.settings['life'])
mode=tk.StringVar(value='透明')
cloth=tk.DoubleVar(value=r.settings.get('cloth',1.))
playing=True
last=time.monotonic()
start=0
status=tk.StringVar(value='')
def play():
 global playing,last,start
 playing=not playing
 last=time.monotonic()
 start=frame.get()
 playbutton.config(text='暂停' if playing else '播放')
def scrub(e):
 if playing:play()
def write():
 r.settings.update(wind=wind.get(),life=life.get(),cloth=cloth.get())
 Path('controls.json').write_text(json.dumps(r.settings,indent=2))
 status.set('已保存到 controls.json')
def reset():
 wind.set(1);life.set(1);cloth.set(1)
playbutton=ttk.Button(panel,text='暂停',command=play)
playbutton.grid(row=0,column=0)
slider=tk.Scale(panel,variable=frame,from_=0,to=605,orient='horizontal',showvalue=False,length=690)
slider.grid(row=0,column=1,columnspan=5)
slider.bind('<ButtonPress-1>',scrub)
count=ttk.Label(panel,width=12)
count.grid(row=0,column=6)
ttk.Combobox(panel,state='readonly',values=['透明','网格','白底','深底'],width=9,textvariable=mode).grid(row=1,column=0)
for i,(name,var) in enumerate([('摆幅',wind),('身体起伏',life)]):
 ttk.Label(panel,text=name).grid(row=1,column=i*2+1)
 tk.Scale(panel,variable=var,from_=0,to=1.25,resolution=.01,length=195,orient='horizontal').grid(row=1,column=i*2+2)
ttk.Button(panel,text='恢复默认',command=reset).grid(row=1,column=5)
ttk.Button(panel,text='保存参数',command=write).grid(row=1,column=6)
ttk.Label(panel,textvariable=status).grid(row=2,column=0,columnspan=7)
ttk.Label(panel,text='衣料与丝带').grid(row=3,column=1)
tk.Scale(panel,variable=cloth,from_=0,to=1.25,resolution=.01,length=195,orient='horizontal').grid(row=3,column=2)
a,b=r.buffer((896,560)),r.buffer((896,560))
def tick():
 if playing:frame.set((start+int((time.monotonic()-last)*60))%606)
 f=frame.get()
 count.config(text='%03d  /  605'%f)
 m=mode.get()
 r.puppet(f,a,int(m=='网格'),{'life':life.get(),'wind':wind.get(),'cloth':cloth.get()})
 if m in ['白底','深底']:
  pixels=r.flat(r.readfb(a),(255,255,255) if m=='白底' else (16,20,38))
 else:
  r.stage(a,b)
  pixels=r.readfb(b)
 view.img=ImageTk.PhotoImage(Image.fromarray(pixels))
 view.config(image=view.img)
 root.after(14,tick)
root.bind('<space>',lambda e:play())
tick()
if '--check' in sys.argv:
 for m in ['网格','白底','深底','透明']:
  mode.set(m);tick()
 root.destroy()
else:root.mainloop()

