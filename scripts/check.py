from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
dist=root/'docs'
books=json.loads((root/'data/books.json').read_text())
sets=json.loads((root/'data/collections.json').read_text())
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.links=[];self.h1=0;self.collections=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='h1':self.h1+=1
        if tag=='article' and 'collection' in a.get('class','').split():self.collections.append(a)
        for name in ('href','src'):
            if name in a:self.links.append(a[name])
pages=list(dist.rglob('index.html'))
assert len(pages)==len(sets)+len(books)+3
for p in pages:
    parser=Parser(); parser.feed(p.read_text());assert parser.h1==1,p
    for link in parser.links:
        u=urlsplit(link)
        if u.scheme or u.netloc or not u.path:continue
        target=p.parent/unquote(u.path)
        if target.is_dir():target=target/'index.html'
        assert target.is_file(),(p,link)
home=Parser();home.feed((dist/'index.html').read_text())
assert len(home.collections)==len(sets)
assert [(c['data-category'],c['data-subcategory']) for c in home.collections]==[(s['category'],s['subcategory']) for s in sets]
for b in books:
    page=(dist/'books'/b['id']/'index.html').read_text()
    if b.get('pages'):
        assert f"{b['pages']}ページ" in page,b['id']
    else:
        assert b['page_format'] in page,b['id']
    assert f"定価 {b['price_yen']:,}円（税込）" in page,b['id']
for s in sets:
    page=(dist/'sets'/s['id']/'index.html').read_text()
    assert page.count('class="pick"')==3 and page.count('class="credit book-meta"')==3,s['id']
assert len(ET.parse(dist/'sitemap.xml').getroot())==len(pages)
print(f"Verified {len(pages)} pages, internal links, sitemap, exactly three books per collection.")
