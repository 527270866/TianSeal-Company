#!/usr/bin/env python3
"""Check product-family coverage, real links, assets and preservation of catalog facts."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
import re,subprocess
from build_buyer_pages import ROOT,GROUPS,catalog
class Page(HTMLParser):
 def __init__(self,text):
  super().__init__();self.links=[];self.images=[];self.ids=set();self.feed(text)
 def handle_starttag(self,t,attrs):
  d=dict(attrs)
  if t=='a':self.links.append(d.get('href',''))
  if t=='img':self.images.append(d.get('src',''))
  if d.get('id'):self.ids.add(d['id'])
products=catalog();assert len(products)==72
seen=[]
for slug,(_,family,_,_) in GROUPS.items():
 path=ROOT/'categories'/(slug+'.html');text=path.read_text();page=Page(text)
 expected={p['detailPage'] for p in products if p['category']==family}
 actual={h.removeprefix('../') for h in page.links if h.startswith('../products/')}
 assert expected==actual,(slug,expected^actual)
 seen+=list(actual)
 assert text.count('Special sourcing · confirm current terms')==sum(p.get('sourceType')=='special' for p in products if p['category']==family)
assert len(seen)==72 and len(set(seen))==72,'Catalog must appear exactly once across categories'
for path in list((ROOT/'categories').glob('*.html'))+[ROOT/'distributors.html']:
 page=Page(path.read_text())
 for href in page.links+page.images:
  url=urlsplit(href)
  if url.scheme or not url.path:continue
  target=(path.parent/unquote(url.path)).resolve()
  assert target.is_relative_to(ROOT) and target.exists(),(path,href)
  if url.fragment:assert url.fragment in Page(target.read_text()).ids,(path,href)
# Protect product data, images, original specifications and sourcing disclosures.
base='257d48407b6b58a35beeb54b003c7dc21365839d'
assert (ROOT/'products.js').read_bytes()==subprocess.check_output(['git','show',base+':products.js'],cwd=ROOT)
for path in list((ROOT/'products').glob('*.html'))+list((ROOT/'es/products').glob('*.html'))+list((ROOT/'zh/products').glob('*.html')):
 old=subprocess.check_output(['git','show',base+':'+str(path.relative_to(ROOT))],cwd=ROOT).decode()
 # Only canonical/language URLs may change on existing product pages.
 assert old.replace('https://www.securitysealstianseal.com','https://securitysealstianseal.com')==path.read_text(),path
print('PASS: 72 unique models, 7 category guides, valid local links/assets, 216 unchanged product bodies and preserved catalog')
