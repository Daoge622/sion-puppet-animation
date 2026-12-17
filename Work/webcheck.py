from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,os,json
work=Path(__file__).resolve().parent
base=work.parent if len(sys.argv)<2 else Path(sys.argv[1]).resolve()
with sync_playwright() as p:
 browser=p.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu'])
 page=browser.new_page(viewport={'width':1366,'height':768})
 page.set_default_timeout(16000)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
 page.goto((base/'index.html').as_uri())
 page.wait_for_function('()=>document.querySelectorAll(".card img").length===32')
 def ready(k,mode):
  page.wait_for_function('''arg=>d.id==arg[0] && mode==arg[1] && v.currentSrc.endsWith("_"+arg[1]+".webm") && v.readyState>=2 && !v.seeking''',arg=[k,mode])
  assert page.evaluate('()=>Math.abs(v.duration-10.1)<.005 && !v.hidden && !v.error && v.loop && v.muted')
 for i in range(1,33):
  k=f'{i:02d}'
  page.locator('#c'+k).click()
  if i==1:ready(k,'watch')
  else:ready(k,'mesh')
  assert page.locator('#compare').get_attribute('href')=='对照.html#'+k
  assert (base/'对照.html').is_file()
  assert (base/'Review/Before'/(k+'.webm')).is_file()
  page.locator('[data-mode="watch"]').click();ready(k,'watch')
  if k=='02':page.screenshot(path=str(work/'Anatomy'/'gallery.jpg'),quality=94)
  page.keyboard.press('Space')
  page.keyboard.press('ArrowLeft')
  ready(k,'watch')
  assert page.evaluate('()=>!run && v.paused')
  pos=page.evaluate('()=>f')
  page.locator('[data-mode="mesh"]').click();ready(k,'mesh')
  assert page.evaluate('()=> !run && v.paused')
  assert pos==page.evaluate('()=>f')
  links=page.eval_on_selector_all('#links a','xs=>xs.map(x=>x.getAttribute("href"))')
  for ref in links:
   assert (base/ref).exists(),(k,ref)
  for item in ['neutral','delta','original']:
   page.locator('[data-mode='+item+']').click()
   page.wait_for_function('()=>still.complete&&still.naturalWidth>0&&!still.hidden')
  page.locator('[data-mode="mesh"]').click();ready(k,'mesh')
  if i%4==0:print('Passed',k,flush=True)
 assert page.eval_on_selector_all('.card img','xs=>xs.every(x=>x.naturalWidth>0)')
 for name in ['使用说明','验收记录']:
  page.goto((base/(name+'.html')).as_uri())
  assert page.locator('h1').count()
  for ref in page.eval_on_selector_all('a','xs=>xs.map(x=>x.getAttribute("href"))'):
   assert (base/ref.split('#')[0]).exists(),ref
  if name=='验收记录':print('QA rows',page.locator('tr').count())
  page.screenshot(path=str(work/(name+'.jpg')),quality=90)
 assert not errors,errors
 browser.close()
 print('Local gallery passed')
