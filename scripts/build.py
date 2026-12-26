"""Build a fully static reading guide with no runtime dependencies."""
import json, shutil, html, os, re, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAVICON_VERSION = hashlib.sha256((ROOT / "assets/favicon.png").read_bytes()).hexdigest()[:12]
OUT = ROOT / "docs"
BOOKS = json.loads((ROOT / "data/books.json").read_text())
SETS = json.loads((ROOT / "data/collections.json").read_text())
RIGHTS = json.loads((ROOT / "data/cover-policy.json").read_text())
BOOK = {b["id"]: b for b in BOOKS}
NAME = "その子に、3冊。"
AMAZON_TAG = "ytkg04-22"
AMAZON_DISCLOSURE = f"Amazonのアソシエイトとして、「{NAME}」は適格販売により収入を得ています。"
# Book introductions retain their unaltered publisher covers and attributions.
# Hold affiliate links for publishers with unresolved publication restrictions.
AMAZON_HOLD_PUBLISHERS = {"ポプラ社"}
SITE = os.getenv("SITE_URL", "https://ehon.3satsu.com").rstrip("/")
AGES = ["0〜1歳", "2〜3歳", "4〜6歳"]
CATS = ["暮らし", "遊び", "気持ち", "好きなもの", "贈りもの"]
COLORS = {"lilac", "yellow", "peach", "mint", "sky"}
def e(s): return html.escape(str(s), quote=True)
def amazon_url(b):
    if b["publisher"] in AMAZON_HOLD_PUBLISHERS or not b.get("isbn13"):
        return ""
    isbn = b["isbn13"]
    assert re.fullmatch(r"978[0-9]{10}", isbn)
    assert sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(isbn))%10 == 0
    stem = isbn[3:12]
    digit = (11-sum(int(c)*(10-i) for i,c in enumerate(stem))%11)%11
    asin = stem + ("X" if digit==10 else str(digit))
    return f"https://www.amazon.co.jp/dp/{asin}?tag={AMAZON_TAG}"
def purchase_links(b, detail=False):
    source_label = "版元ドットコムで詳細を見る" if b["source"].startswith("https://www.hanmoto.com/") else "出版社で詳細を見る"
    publisher = f'<a class="{"source-link" if amazon_url(b) or not detail else "primary"}" href="{e(b["source"])}" target="_blank" rel="noopener noreferrer">{source_label} ↗</a>'
    url = amazon_url(b)
    if not url: return publisher
    return f'<div class="purchase-links"><a class="amazon-link" href="{e(url)}" target="_blank" rel="noopener sponsored" aria-label="{e(b["title"])}をAmazonで見る（別タブ）">Amazonで見る ↗</a>{publisher}<p class="affiliate-note">Amazonの紹介リンクから購入されると、当サイトに紹介料が入ることがあります。</p></div>'
def validate():
    assert len(BOOK) == len(BOOKS)
    assert len({s["id"] for s in SETS}) == len(SETS)
    assert all(re.fullmatch(r"[a-z0-9-]+", b["id"]) and b["source"].startswith("https://") and all(b.get(k) for k in ("title","credit","publisher")) for b in BOOKS)
    for b in BOOKS:
        if b.get("isbn13"):
            isbn=b["isbn13"]
            assert re.fullmatch(r"978[0-9]{10}", isbn) and sum(int(c)*(1 if i%2==0 else 3) for i,c in enumerate(isbn))%10==0 and b.get("isbn_checked"), b["id"]
        assert b["publisher"] in RIGHTS and b["cover_rights"] == RIGHTS[b["publisher"]]["url"]
        if b["cover_rights"] == "https://www.hanmoto.com/use_bibliographic_information":
            assert b.get("cover_evidence") == "https://www.hanmoto.com/bd/isbn/" + b["isbn13"]
            assert b["cover_source"].startswith("https://img.hanmoto.com/") or b["cover_source"].startswith("https://cover.openbd.jp/")
        assert b["cover_source"].startswith("https://") and b["cover_checked"] and b["cover_width"] > 0 and b["cover_height"] > 0
        assert isinstance(b.get("price_yen"), int) and b["price_yen"] > 0 and b.get("metadata_checked"), b["id"]
        assert (isinstance(b.get("pages"), int) and b["pages"] > 0) or b.get("page_format"), b["id"]
        cover = ROOT / "assets" / b["cover"]
        assert cover.is_file() and hashlib.sha256(cover.read_bytes()).hexdigest() == b["cover_sha256"], b["id"]
    for s in SETS:
        assert re.fullmatch(r"[a-z0-9-]+",s["id"])
        assert s["category"] in CATS and set(s["ages"]) <= set(AGES) and s["color"] in COLORS
        assert isinstance(s.get("subcategory"), str) and s["subcategory"].strip(), s["id"]
        assert len(s["books"]) == 3 and len({x[0] for x in s["books"]}) == 3
        assert all(len(item)==3 and item[0] in BOOK and item[1] and item[2] for item in s["books"])
    assert {x[0] for s in SETS for x in s["books"]} == set(BOOK)

ICONS = {
 "moon":'<path d="M39 8a22 22 0 1 0 17 35A25 25 0 0 1 39 8Z" fill="#f6c757"/><path d="m62 9 2 6 6 2-6 2-2 6-2-6-6-2 6-2Z" fill="#e67a64"/>',
 "sound":'<path d="M23 47V16l36-8v30" fill="none" stroke="#30564e" stroke-width="5" stroke-linecap="round"/><ellipse cx="14" cy="47" rx="11" ry="8" fill="#e67a64"/><ellipse cx="50" cy="38" rx="11" ry="8" fill="#e67a64"/><path d="M70 18l8-6m-6 17 10-2" stroke="#30564e" stroke-width="4" stroke-linecap="round"/>',
 "shirt":'<path d="m25 11-19 13 10 17 12-7v24h34V34l12 7 10-17-19-13-10 4a12 12 0 0 1-20 0Z" fill="#f6c757" stroke="#30564e" stroke-width="3" stroke-linejoin="round"/><circle cx="45" cy="35" r="5" fill="#e67a64"/>',
 "search":'<circle cx="35" cy="28" r="22" fill="#fff9ec" stroke="#30564e" stroke-width="5"/><path d="m51 45 23 18" stroke="#30564e" stroke-width="9" stroke-linecap="round"/><path d="M22 29q12-14 24 0-12 14-24 0Z" fill="#e67a64"/><circle cx="35" cy="29" r="3" fill="#30564e"/>',
 "apple":'<path d="M43 18c-20-17-39 4-30 26 5 15 13 23 22 19l8-3 8 3c9 4 17-4 22-19 9-22-10-43-30-26Z" fill="#db705b"/><path d="M43 18q-3-12 5-17m-2 12q19-14 25-5-9 13-25 5Z" stroke="#30564e" fill="#80a791" stroke-width="3" stroke-linecap="round"/>',
 "door":'<rect x="21" y="3" width="42" height="61" rx="3" fill="#fff9ec" stroke="#30564e" stroke-width="3"/><path d="m24 6 27 9v48l-27-5Z" fill="#e67a64" stroke="#30564e" stroke-width="3"/><circle cx="43" cy="37" r="3" fill="#f6c757"/><path d="m66 18 8-7m-6 20 11-2m-9 14 8 4" stroke="#30564e" stroke-width="3" stroke-linecap="round"/>',
 "hands":'<path d="M43 57 13 29C-3 11 22-3 43 18 64-3 89 11 73 29Z" fill="#e67a64"/><path d="M35 21 19 37l24 20 25-23-13-9-12 9-7-6 12-13" fill="none" stroke="#fff9ec" stroke-width="4" stroke-linejoin="round"/>',
 "train":'<path d="M13 34h12V15h26v19h16l10 10v11H9V42Z" fill="#e67a64" stroke="#30564e" stroke-width="3"/><rect x="31" y="20" width="13" height="14" rx="2" fill="#fff9ec"/><path d="M55 33V18h9v15m-23-25q10-9 20 0" fill="none" stroke="#30564e" stroke-width="3"/><circle cx="24" cy="55" r="8" fill="#30564e"/><circle cx="61" cy="55" r="8" fill="#30564e"/>',
 "star":'<path d="m43 3 12 20 24 5-16 17 2 24-22-10-22 10 2-24L7 28l24-5Z" fill="#f6c757" stroke="#30564e" stroke-width="3" stroke-linejoin="round"/><circle cx="36" cy="36" r="3" fill="#30564e"/><circle cx="51" cy="36" r="3" fill="#30564e"/><path d="M36 44q7 7 15 0" fill="none" stroke="#30564e" stroke-width="3" stroke-linecap="round"/>',
 "gift":'<rect x="13" y="25" width="60" height="39" rx="3" fill="#f6c757" stroke="#30564e" stroke-width="3"/><rect x="9" y="17" width="68" height="12" rx="2" fill="#e67a64" stroke="#30564e" stroke-width="3"/><path d="M43 17v47M43 17C10 17 25-14 43 17 61-14 76 17 43 17Z" fill="none" stroke="#30564e" stroke-width="4" stroke-linejoin="round"/>'
}
def icon(key): return '<svg viewBox="0 0 86 74" aria-hidden="true" focusable="false">'+ICONS[key]+'</svg>'
def nav(prefix): return f'<header class="header mast"><div class="wrap head-inner"><a class="brand" href="{prefix}"><span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span><span>その子に、<b>3冊。</b><small>えほんの選書室</small></span></a><nav aria-label="サイト内"><a href="{prefix}#find">絵本を探す</a><a href="{prefix}books/">絵本の一覧</a></nav></div></header>'
def book_schema(b):
    url=SITE+"/books/"+b["id"]+"/"
    book={"@type":"Book","@id":url+"#book","url":url,"name":b["title"],"creditText":b["credit"],
          "publisher":{"@type":"Organization","name":b["publisher"]},"image":SITE+"/assets/"+b["cover"],
          "sameAs":b["source"]}
    if b.get("isbn13"): book["isbn"]=b["isbn13"]
    if b.get("pages"): book["numberOfPages"]=b["pages"]
    return book
def breadcrumb(path, title):
    entries=[(NAME,SITE+"/")]
    if path.startswith("books/") and path!="books/": entries.append(("絵本の一覧",SITE+"/books/"))
    entries.append((title.removesuffix("｜絵本3冊"),SITE+"/"+path))
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i,"name":name,"item":url} for i,(name,url) in enumerate(entries,1)]}
def page(title, description, path, body, depth=0, main_entity=None):
    # The graph describes the same visible content, not additional claims.
    graph=[{"@type":"WebSite","@id":SITE+"/#website","url":SITE+"/","name":NAME,"inLanguage":"ja"}] if not path else [breadcrumb(path,title)]
    if main_entity: graph.append(main_entity)
    ld=json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False).replace("<","\\u003c")
    prefix="../"*depth or "./"
    canonical=SITE+"/"+path
    full = NAME if not title else title+"｜"+NAME
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{e(canonical)}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{e(canonical)}"><meta property="og:site_name" content="{NAME}"><meta name="theme-color" content="#fff9ec"><link rel="icon" type="image/png" sizes="64x64" href="{prefix}assets/favicon.png?v={FAVICON_VERSION}"><link rel="stylesheet" href="{prefix}assets/style.css"><script defer src="{prefix}assets/filter.js"></script><script defer src="{prefix}assets/mast-scroll.js"></script><script type="application/ld+json">{ld}</script></head>
<body><a class="skip" href="#main">本文へ</a>{nav(prefix)}<main id="main">{body}</main><footer class="site-footer"><div class="wrap footer"><div class="footer-top"><div class="footer-intro"><a class="footer-brand" href="{prefix}">その子に、<b>3冊。</b></a><p>絵本を通して、今日の小さな時間を。</p><a href="{prefix}about/" class="footer-link">このサイトについて</a></div><nav class="footer-sisters" aria-label="姉妹サイト"><h2>姉妹サイト</h2><a class="footer-link" href="https://toi.3satsu.com/">その問いに、3冊。</a><a class="footer-link" href="https://nayami.3satsu.com/">その悩みに、3冊。</a></nav></div><div class="footer-bottom"><p class="affiliate-disclosure">{e(AMAZON_DISCLOSURE)}</p></div></div></footer></body></html>'''
def write(path, doc):
    p=OUT/path/"index.html";p.parent.mkdir(parents=True,exist_ok=True);p.write_text(doc)
def tags(s): return "".join(f'<span class="tag">{e(a)}</span>' for a in s["ages"])
def cover(b, prefix, cls=""):
    return f'<img class="{cls} book-cover" src="{prefix}assets/{e(b["cover"])}" width="{b["cover_width"]}" height="{b["cover_height"]}" alt="{e(b["title"])}の表紙" loading="lazy">'
def mini_book(b, prefix):
    return f'<figure>{cover(b,prefix)}<figcaption><b>{e(b["title"])}</b><small>{e(b["credit"])}<br>{e(b["publisher"])}</small></figcaption></figure>'
def card(s, prefix="./"):
    terms=" ".join([s["title"],s["theme"],s["category"],s["intro"]]+[BOOK[x[0]]["title"]+" "+BOOK[x[0]]["credit"] for x in s["books"]])
    sub = f' data-subcategory="{e(s["subcategory"])}"' if prefix == "./" else ""
    if sub: terms += " " + s["subcategory"]
    return f'''<article class="collection {s["color"]}"{sub} data-ages="{e("|".join(s["ages"]))}" data-category="{e(s["category"])}" data-search="{e(terms)}"><a href="{prefix}sets/{s["id"]}/" class="collection-link"><div class="card-top"><span class="theme">{e(s["theme"])}</span>{icon(s["icon"])}</div><h3>{e(s["title"])}</h3><div class="tags">{tags(s)}</div><div class="mini-books" aria-label="選んだ3冊">{''.join(mini_book(BOOK[x[0]],prefix) for x in s["books"])}</div><span class="card-action">この3冊を見る <span aria-hidden="true">→</span></span></a></article>'''
def book_meta(b):
    return " ・ ".join(filter(None, (
        f"{b['pages']}ページ" if b.get("pages") else b.get("page_format", ""),
        f"定価 {b['price_yen']:,}円（税込）" if b.get("price_yen") else "",
    )))
def book_link(b,prefix):
    return f'<a href="{prefix}books/{b["id"]}/">{e(b["title"])}</a>'
def main():
    validate()
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(); shutil.copytree(ROOT/"assets", OUT/"assets")
    intro='年齢や好きなこと、今日の気分から絵本を3冊。親子で読む時間や贈りものに、次の一冊を見つける選書室です。'
    hero='''<section class="hero wrap"><div class="hero-text"><span class="eyebrow"><i></i> えほんの選書室</span><h1>きょう読む絵本を、<br>いっしょに選ぼう。</h1><p>ねるまえ。おでかけのまえ。<br class="mobile">ちょっと泣きたい日。<br>その子の今日に寄り添う絵本を、3冊ずつ。</p><a class="primary" href="#find">絵本を探す <span aria-hidden="true">↓</span></a></div><div class="hero-art"><img src="./assets/hero.svg" alt="" width="520" height="310"><span class="art-label">いっしょに、ページをめくる時間。</span></div></section>'''
    controls=f'''<section id="find" class="wrap find"><div class="section-head"><span class="eyebrow">FIND YOUR THREE</span><h2>どんな絵本を探している？</h2><p>年齢は選書の目安。気になるテーマから自由に。</p></div><div class="filters" id="filters" hidden><div class="filter-group"><span class="filter-label">年齢</span><div class="chips" role="group" aria-label="年齢で絞り込む">{''.join(f'<button type="button" data-age="{e(a)}" aria-pressed="{str(a=="すべて").lower()}">{e(a)}</button>' for a in ["すべて"]+AGES)}</div></div><div class="filter-group"><span class="filter-label">テーマ</span><div class="chips" role="group" aria-label="テーマで絞り込む">{''.join(f'<button type="button" data-cat="{e(c)}" aria-pressed="{str(c=="すべて").lower()}">{e(c)}</button>' for c in ["すべて"]+CATS)}</div></div><div id="subcategory-group" class="filter-group subcategory-group" hidden><span class="filter-label">もう少し絞る</span><div class="chips subcategory-chips" id="subcategory-chips" role="group" aria-label="小分類で絞り込む"></div></div><label class="search-label">キーワード<input id="query" type="search" placeholder="絵本名・作家・テーマ"></label></div><p class="result-count" id="result-count" aria-live="polite">{len(SETS)}テーマ</p><div class="collections">{''.join(card(s) for s in SETS)}</div><p id="empty" hidden>当てはまるテーマが見つかりませんでした。年齢やテーマ、キーワードを変えてみてください。</p></section>'''
    write("", page("",intro,"",hero+controls+'<section class="wrap closing"><h2>絵本は、何度読んでもいい。</h2><p>年齢はあくまで目安。お気に入りとの出会いを大切に。</p></section>'))
    for s in SETS:
        prefix="../../"
        rows=""
        for i,(id,role,why) in enumerate(s["books"],1):
            b=BOOK[id]
            rows+=f'''<article class="pick"><div class="pick-cover"><span class="pick-number" aria-label="{i}冊目">0{i}</span>{cover(b,prefix)}</div><div class="pick-body"><span class="pick-role">{e(role)}</span><h2>{book_link(b,prefix)}</h2><p class="credit">{e(b["credit"])} ／ {e(b["publisher"])}</p><p class="credit book-meta">{e(book_meta(b))}</p><p>{e(why)}</p>{purchase_links(b)}</div></article>'''
        related=[t for t in SETS if t!=s and (t["category"]==s["category"] or set(t["ages"])&set(s["ages"]))][:3]
        body=f'''<div class="wrap detail"><a class="back" href="../../#find">← テーマ一覧へ</a><div class="detail-header {s["color"]}"><div><span class="eyebrow">{e(s["theme"])}</span><h1>{e(s["title"])}</h1><div class="tags">{tags(s)}</div><p>{e(s["intro"])}</p></div>{icon(s["icon"])}</div><section aria-label="選んだ3冊" class="picks">{rows}</section><div class="note">年齢はこの選書の目安です。子どもの好みや読書経験に合わせて楽しんでください。</div><h2 class="related-heading">こんな3冊も</h2><div class="collections">{''.join(card(t,prefix) for t in related)}</div></div>'''
        item_list={"@type":"ItemList","name":s["title"],"description":s["intro"],
                   "itemListOrder":"https://schema.org/ItemListUnordered","numberOfItems":3,
                   "itemListElement":[{"@type":"ListItem","position":i,"item":{"@type":"Book","name":BOOK[id]["title"],"url":SITE+"/books/"+id+"/","@id":SITE+"/books/"+id+"/#book"},"description":why}
                                      for i,(id,role,why) in enumerate(s["books"],1)]}
        description=f'{s["theme"]}に合わせた絵本3冊（{"、".join(s["ages"])}向けの目安）：'+"、".join(BOOK[x[0]]["title"] for x in s["books"])+"。"+s["intro"]
        write("sets/"+s["id"],page(s["title"]+"｜絵本3冊",description,"sets/"+s["id"]+"/",body,2,item_list))
    index_rows="".join(f'<li><a href="./{b["id"]}/">{cover(b,"../")}<div><b>{e(b["title"])}</b><small>{e(b["credit"])} ／ {e(b["publisher"])}</small></div><span aria-hidden="true">→</span></a></li>' for b in BOOKS)
    write("books",page("絵本の一覧","紹介した絵本を本の名前から探す。","books/",f'<div class="wrap detail"><a class="back" href="../#find">← テーマ一覧へ</a><h1>絵本の一覧</h1><p>掲載している{len(BOOKS)}冊の絵本から、気になる一冊を探せます。</p><ul class="book-index">{index_rows}</ul></div>',1))
    for b in BOOKS:
        related=[s for s in SETS if any(x[0]==b["id"] for x in s["books"])]
        details=f'ISBN：{e(b["isbn13"])}<br>' if b.get("isbn13") else ""
        details+=f'書誌情報の確認日：<time datetime="{e(b["metadata_checked"])}">{e(b["metadata_checked"])}</time>'
        if b.get("pages_source"): details+=f' ・ <a class="source-link" href="{e(b["pages_source"])}" target="_blank" rel="noopener noreferrer">ページ数の出典</a>'
        body=f'''<div class="wrap detail"><a class="back" href="../">← 絵本の一覧</a><div class="detail-header mint"><div><span class="eyebrow">絵本</span><h1>{e(b["title"])}</h1><p>{e(b["credit"])}<br>{e(b["publisher"])}</p><p class="credit book-meta">{e(book_meta(b))}</p><p class="credit book-meta">{details}</p>{purchase_links(b,True)}</div>{cover(b,"../../","detail-cover")}</div><h2 class="related-heading">この絵本を紹介しているテーマ</h2><div class="collections">{''.join(card(s,"../../") for s in related)}</div></div>'''
        write("books/"+b["id"],page(b["title"],f'{b["title"]}（{b["credit"]}・{b["publisher"]}）を紹介しているテーマと、一緒に読みたい絵本を紹介します。',"books/"+b["id"]+"/",body,2,book_schema(b)))
    about = """<div class="wrap about-page">
<h1>このサイトについて</h1>
<p class="about-intro">「その子に、3冊。」は、毎日の小さな場面や好きなもの、気持ちを入口に、絵本を3冊ずつ選ぶ個人運営のサイトです。</p>
<section><h2>選書について</h2><p>3冊は順位ではなく、それぞれ違う楽しみ方ができるように組み合わせています。年齢表示は選書の目安であり、すべての子どもに同じ本が合うという意味ではありません。</p></section>
<section><h2>書誌・書影について</h2><p>書名・著者・出版社・ISBN・ページ数・税込定価は各出版社の公開情報（ページ数の記載がない場合は書誌情報）を確認しています。個別の絵本ページではISBNと書誌情報の確認日、公式の出版社ページを確認できます。定価は確認時点の情報で、販売価格や最新の価格は出版社・書店でご確認ください。</p><p>各作品の書影は、版元ドットコムで書影の利用が認められているもの、または紹介掲載を認めている出版社の公式ページから取得し、書名・著者・出版社を併記して無加工で掲載しています。書影は各出版社・著作権者に帰属します。表紙以外のイラスト・本文は転載していません。サイトの装飾イラストは独自のものです。</p></section>
<section><h2>アフィリエイトについて</h2><p>Amazonの紹介リンクを掲載する場合があります。リンクを経由して商品を購入されると、当サイトが紹介料を受け取ることがあります。掲載定価は出版社の公開情報に基づくもので、Amazonの実際の販売価格ではありません。</p></section>
<section><h2>姉妹サイト</h2><ul class="about-sisters"><li><a href="https://toi.3satsu.com/">その問いに、3冊。</a><p>日々の問いをきっかけに、異なる視点から本を3冊選ぶサイトです。</p></li><li><a href="https://nayami.3satsu.com/">その悩みに、3冊。</a><p>悩みや今の気持ちに合わせ、目的別に本を3冊紹介するサイトです。</p></li></ul></section>
</div>"""
    write("about",page("このサイトについて","絵本を3冊ずつ選ぶ小さな選書室。","about/",about,1))
    paths=["","books/","about/"]+[f"sets/{s['id']}/" for s in SETS]+[f"books/{b['id']}/" for b in BOOKS]
    (OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{e(SITE+"/"+p)}</loc></url>' for p in paths)+'</urlset>\n')
    (OUT/"robots.txt").write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    (OUT/".nojekyll").touch()
    (OUT/"CNAME").write_text("ehon.3satsu.com\n")
    print(f"{len(SETS)} collections / {len(BOOKS)} books / {len(paths)} pages")
if __name__=="__main__": main()
