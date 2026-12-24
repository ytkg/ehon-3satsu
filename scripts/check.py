from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, parse_qs
import json, xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
dist=root/'docs'
books=json.loads((root/'data/books.json').read_text())
sets=json.loads((root/'data/collections.json').read_text())
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.links=[];self.h1=0;self.collections=[];self.amazon=[];self.has_affiliate_note=False;self.footer_disclosure=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='h1':self.h1+=1
        if tag=='a' and urlsplit(a.get('href','')).hostname=='www.amazon.co.jp':
            assert tag=='a' and a.get('target')=='_blank' and 'sponsored' in a.get('rel','').split()
            assert parse_qs(urlsplit(a['href']).query)=={'tag':['ytkg04-22']}, a
            assert 'amazon-link' in a.get('class','').split() and 'aria-label' in a, a
            self.amazon.append(a['href'])
        if tag=='p' and 'affiliate-note' in a.get('class','').split(): self.has_affiliate_note=True
        if tag=='p' and 'affiliate-disclosure' in a.get('class','').split(): self.footer_disclosure=True
        if tag=='article' and 'collection' in a.get('class','').split():self.collections.append(a)
        for name in ('href','src'):
            if name in a:self.links.append(a[name])
def expected_amazon(b):
    if b['publisher']=='ポプラ社' or not b.get('isbn13'):return None
    isbn=b['isbn13']
    assert len(isbn)==13 and isbn.startswith('978') and isbn.isdigit() and sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(isbn))%10==0
    stem=isbn[3:-1]
    check=(-sum(int(c)*(10-i) for i,c in enumerate(stem)))%11
    asin=stem+('X' if check==10 else str(check))
    return f'https://www.amazon.co.jp/dp/{asin}?tag=ytkg04-22'
book_by_id={b['id']:b for b in books}
assert all(b['publisher']!='ポプラ社' for b in books)
assert len({tuple(sorted(x[0] for x in t['books'])) for t in sets})==len(sets)
pages=list(dist.rglob('index.html'))
count=0
assert len(pages)==len(sets)+len(books)+3
for p in pages:
    parser=Parser(); text=p.read_text();parser.feed(text);assert parser.h1==1,p
    assert parser.footer_disclosure and 'Amazonのアソシエイトとして、「その子に、3冊。」は適格販売により収入を得ています。' in text,p
    if parser.amazon:
        assert parser.has_affiliate_note and '紹介料が入ることがあります。' in text,p
    rel=p.relative_to(dist).parts
    expected=[]
    if len(rel)==3 and rel[0]=='books':
        b=book_by_id[rel[1]]; expected=[expected_amazon(b)]
        assert b['source'] in text.replace('&amp;','&'),p
    elif len(rel)==3 and rel[0]=='sets':
        t=next(t for t in sets if t['id']==rel[1]);expected=[expected_amazon(book_by_id[x[0]]) for x in t['books']]
        for x in t['books']:assert book_by_id[x[0]]['source'] in text.replace('&amp;','&'),p
    assert parser.amazon==[u for u in expected if u],(p,parser.amazon,expected)
    count+=len(parser.amazon)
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
print(f"Verified {len(pages)} pages, internal links, sitemap, exactly three books per collection, {count} affiliate links and disclosures.")
