"""Small offline reading copies for this collection's Chinese manual and report."""
from pathlib import Path
from html import escape
import re
def page(name,path):
 content=path.read_text(encoding='utf-8-sig').splitlines()
 out=['''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+name+''' · 风的间隙</title>
<style>body{margin:0;background:#f3f0eb;color:#232835;font:16px/1.85 "Segoe UI","Microsoft YaHei",sans-serif}main{margin:auto;max-width:1130px;padding:30px 4vw 80px}nav{display:flex;gap:26px;align-items:center;padding-bottom:22px;border-bottom:1px solid #b9b5ae}nav span{color:#916140;font:13px Consolas;letter-spacing:1px;margin-left:auto}h1{font:600 32px/1.5 "STSong","SimSun",serif;margin:1.1em 0}h2{margin:1.5em 0 .7em;font-size:22px}p{margin:.6em 0 .95em}li{margin:.65em 0}pre{background:#252b37;color:#fffdfc;border-radius:6px;padding:18px;overflow:auto;line-height:1.6;font-size:14px}a{color:#85502e;text-underline-offset:4px}.scroll{overflow:auto}table{width:100%;font-size:14px;border-collapse:collapse;line-height:1.6}td,th{text-align:left;padding:10px 12px;border-bottom:1px solid #d9d4cc;vertical-align:top}th{background:#262e3b;color:white;white-space:nowrap}td:first-child,td:nth-child(2),td:nth-child(3){white-space:nowrap}tr:nth-child(even) td{background:#eae6df}td:last-child{min-width:225px} @media(max-width:630px){nav span{display:none}nav{gap:13px}h1{font-size:24px}} </style></head>
<body><main><nav><a href="index.html">← 动画选集</a><a href="使用说明.html">使用说明</a><a href="验收记录.html">验收记录</a><span>SION　 /　52</span></nav>''']
 code=ul=table=False
 def text(s):return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',escape(s))
 for l in content+['']:
  if l.startswith(chr(96)*3):
   out.append('</pre>' if code else '<pre>');code=not code;continue
  if code:out.append(escape(l));continue
  if not l.startswith('- ') and ul:out.append('</ul>');ul=False
  if not l.startswith('|') and table:out.append('</table></div>');table=False
  if l.startswith('# '):out.append('<h1>'+text(l[2:])+'</h1>')
  elif l.startswith('## '):out.append('<h2>'+text(l[3:])+'</h2>')
  elif l.startswith('- '):
   if not ul:out.append('<ul>');ul=True
   out.append('<li>'+text(l[2:])+'</li>')
  elif l.startswith('|'):
   if set(l.strip())<=set(' |:-'):continue
   tag='td' if table else 'th'
   if not table:out.append('<div class="scroll"><table>');table=True
   out.append('<tr>'+''.join('<'+tag+'>'+text(c.strip())+'</'+tag+'>' for c in l.strip('|').split('|'))+'</tr>')
  elif l:out.append('<p>'+text(l)+'</p>')
 out.append('</main></body></html>')
 path.with_suffix('.html').write_text('\n'.join(out),encoding='utf8')
def generate():
 root=Path(__file__).resolve().parent
 for n in ['使用说明','验收记录']:
  dst=root.parent/(n+'.md')
  if n=='使用说明':dst.write_bytes((root/(n+'.md')).read_bytes())
  elif not dst.exists():dst.write_text('# 当前工程\n\n交付验收记录对应最初版本。重新渲染后的抽帧和解码数据请查看各组 Review 目录。',encoding='utf8')
  page(n,dst)
if __name__=='__main__':generate()
