from pathlib import Path
import json,os
os.chdir(Path(__file__).resolve().parent)
def shots():
 text=Path('shots.tsv').read_text(encoding='utf-8-sig').strip().splitlines()
 out=[]
 for row in json.loads(Path('scenes.json').read_text()):
  key,name=row['key'],row['name']
  tag=key+'_'+name
  test=Path('../Review')/tag
  k,title,motion,note=text[int(key)-1].split('\t')
  assert k==key
  art=json.loads((test/'art.json').read_text())
  info=json.loads((test/'geometry.json').read_text())
  a,b=row['canvas']
  dims=lambda l:[l,round(l*b/a/2)*2] if a>=b else [round(l*a/b/2)*2,l]
  out.append(dict(id=k,tag=tag,name=name,title=title,motion=motion,note=note,eye=art.get('blink_frame'),crop=art['crop'],raw=row['canvas'],hd=[1080,2266] if k=="51" else dims(1920),large=[2160,4530] if k=="51" else dims(3840),count=len(info['meshes']),layers=row['layers']))
 return out
if __name__=='__main__':
 from reading import generate
 generate()
 import seven
 paired=seven.build()
 html=Path('player.html.in').read_text(encoding='utf-8-sig').replace('__PLATES__',json.dumps(shots(),ensure_ascii=False).replace('</','<\\/'))
 if paired:
  html=html.replace('<!--wind-->','<a id="paired" href="七组修订.html" target="_blank">七组修订</a><!--wind-->')
 if Path('../发丝与嘴线.html').is_file():
  html=html.replace('<!--wind-->','<a id="focuslink" href="发丝与嘴线.html" target="_blank">发丝与嘴线</a><!--wind-->')
 if Path('../风量.html').is_file():
  html=html.replace('<!--wind-->','<a id="wind" href="风量.html" target="_blank">风量对照</a>')
 if Path('../对照.html').is_file():
  html=html.replace('<!--compare-->','<a id="compare" href="对照.html" target="_blank">身体对照</a>')
 Path('../index.html').write_text(html,encoding='utf8')
