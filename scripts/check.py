import hashlib
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, parse_qs
import json, struct, xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
dist=root/'docs'
books=json.loads((root/'data/books.json').read_text())
sets=json.loads((root/'data/collections.json').read_text())
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.links=[];self.h1=0;self.collections=[];self.amazon=[];self.has_affiliate_note=False;self.footer_disclosure=False;self.canonical=[];self.ld=[];self.in_ld=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='h1':self.h1+=1
        if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
        if tag=='script' and a.get('type')=='application/ld+json':self.in_ld=True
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
    def handle_endtag(self,tag):
        if tag=='script':self.in_ld=False
    def handle_data(self,data):
        if self.in_ld:self.ld.append(data)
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
favicon=(dist/'assets/favicon.png').read_bytes()
assert favicon== (root/'assets/favicon.png').read_bytes()
assert favicon[:8]==b'\x89PNG\r\n\x1a\n' and favicon[12:16]==b'IHDR' and struct.unpack('>II',favicon[16:24])==(64,64)
pages=list(dist.rglob('index.html'))
count=0
assert len(pages)==len(sets)+len(books)+3
for p in pages:
    parser=Parser(); text=p.read_text();parser.feed(text);assert parser.h1==1,p
    assert '<header class="header mast">' in text and 'assets/mast-scroll.js"></script>' in text,p
    footer=text.split('<footer class="site-footer">',1)[1].split('</footer>',1)[0]
    assert footer.count('class="footer-top"')==1 and footer.count('class="footer-bottom"')==1,p
    assert footer.count('href="https://toi.3satsu.com/"')==1 and footer.count('href="https://nayami.3satsu.com/"')==1,p
    assert footer.index('href="https://toi.3satsu.com/"') < footer.index('href="https://nayami.3satsu.com/"'),p
    assert 'aria-label="姉妹サイト"' in footer and 'このサイトについて</a>' in footer,p
    assert parser.footer_disclosure and 'Amazonのアソシエイトとして、「その子に、3冊。」は適格販売により収入を得ています。' in text,p
    if parser.amazon:
        assert parser.has_affiliate_note and '紹介料が入ることがあります。' in text,p
    rel=p.relative_to(dist).parts
    prefix='../'*(len(rel)-1) or './'
    assert text.count(f'<link rel="icon" type="image/png" sizes="64x64" href="{prefix}assets/favicon.png?v={hashlib.sha256(favicon).hexdigest()[:12]}">')==1,p
    expected=[]
    path='/'.join(rel[:-1])
    canonical='https://ehon.3satsu.com/'+(path+'/' if path else '')
    assert parser.canonical==[canonical],p
    assert len(parser.ld)==1,p
    ld=json.loads(parser.ld[0])
    assert ld['@context']=='https://schema.org',p
    graph={node['@type']:node for node in ld['@graph']}
    if path:
        bc=graph['BreadcrumbList']['itemListElement']
        assert bc[0]['item']=='https://ehon.3satsu.com/' and bc[-1]['item']==canonical,p
        assert [x['position'] for x in bc]==list(range(1,len(bc)+1)),p
    else:
        assert graph['WebSite']['url']==canonical,p
    if len(rel)==3 and rel[0]=='books':
        b=book_by_id[rel[1]]; expected=[expected_amazon(b)]
        assert b['source'] in text.replace('&amp;','&'),p
        book=graph['Book']
        assert book['url']==canonical and book['@id']==canonical+'#book',p
        for k,v in [('name',b['title']),('creditText',b['credit']),('isbn',b['isbn13']),('sameAs',b['source'])]:
            assert book[k]==v,p
        assert book['publisher']['name']==b['publisher'] and book.get('numberOfPages')==b.get('pages'),p
        assert 'ISBN：'+b['isbn13'] in text and f'datetime="{b["metadata_checked"]}"' in text,p
        if b.get('pages_source'):assert b['pages_source'] in text.replace('&amp;','&'),p
    elif len(rel)==3 and rel[0]=='sets':
        t=next(t for t in sets if t['id']==rel[1]);expected=[expected_amazon(book_by_id[x[0]]) for x in t['books']]
        for x in t['books']:assert book_by_id[x[0]]['source'] in text.replace('&amp;','&'),p
        item_list=graph['ItemList']
        assert item_list['name']==t['title'] and item_list['description']==t['intro'] and item_list['numberOfItems']==3,p
        for i,(item,(bid,_,why)) in enumerate(zip(item_list['itemListElement'],t['books']),1):
            assert item['position']==i and item['description']==why and item['item']['name']==book_by_id[bid]['title'],p
            assert item['item']['url']=='https://ehon.3satsu.com/books/'+bid+'/',p
        assert len(item_list['itemListElement'])==3,p
    assert parser.amazon==[u for u in expected if u],(p,parser.amazon,expected)
    count+=len(parser.amazon)
    for link in parser.links:
        u=urlsplit(link)
        if u.scheme or u.netloc or not u.path:continue
        target=p.parent/unquote(u.path)
        if target.is_dir():target=target/'index.html'
        assert target.is_file(),(p,link)
about=(dist/'about/index.html').read_text().split('<main id="main">',1)[1].split('</main>',1)[0]
assert [about.index(f'<h2>{title}</h2>') for title in ('選書について','書誌・書影について','アフィリエイトについて','姉妹サイト')]==sorted(about.index(f'<h2>{title}</h2>') for title in ('選書について','書誌・書影について','アフィリエイトについて','姉妹サイト'))
assert about.count('href="https://toi.3satsu.com/"')==1 and about.count('href="https://nayami.3satsu.com/"')==1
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
assert {x[0].text for x in ET.parse(dist/'sitemap.xml').getroot()}=={'https://ehon.3satsu.com/'+('/'.join(p.relative_to(dist).parts[:-1])+'/' if p.parent!=dist else '') for p in pages}
assert (dist/'robots.txt').read_text()=='User-agent: *\nAllow: /\nSitemap: https://ehon.3satsu.com/sitemap.xml\n'
print(f"Verified {len(pages)} pages, canonical URLs, JSON-LD, crawl permissions, internal links, sitemap, exactly three books per collection, {count} affiliate links and disclosures.")
