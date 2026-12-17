import requests,bs4
def page(id):
 r=requests.get('https://steamcommunity.com/sharedfiles/filedetails/?id='+str(id)+'&l=english',timeout=15)
 print(r.status_code,len(r.content))
 return bs4.BeautifulSoup(r.content,'html.parser')
if __name__=='__main__':
 for id in [974416417,3009090018]:
  p=page(id)
  print(p.title)
  for a in p.select('.collectionItem'):
   if any(t in a.get_text().lower() for t in ['aeolian','winds_yorha','windy','wind v','wlop']):print(a.select_one('a').get('href'),a.select_one('.workshopItemTitle').get_text())
  print([i.get('src','')[:150] for i in p.select('img') if 'steamusercontent' in i.get('src','')][:3])
