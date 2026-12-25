# その子に、3冊。
絵本に特化した独立した選書サイト。生活の場面・気持ち・好みから、絵本を3冊ずつ提案する。
公開ドメイン: https://ehon.3satsu.com/

## 開発
Python 3.10+（標準ライブラリのみ）。
```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8789 --directory docs
```

- `data/books.json`: 実在と書誌情報を出版社で確認した絵本。出版社ページへのリンク、税込定価（price_yen）、ページ数（pages、特殊な判型はpage_format）、書誌情報確認日（metadata_checked）を保持。出版社に記載がないページ数はpages_sourceに確認元を記録。
- `data/collections.json`: テーマ・大分類・小分類（subcategory）・年齢の目安・3冊の選書理由。必ず異なる3冊。
- `assets/`: 独自のデザイン・SVG。選書・書影の第一候補は版元ドットコム。各ISBNページの書影利用可・連絡不要と個別条件を確認し、同サイトまたはopenBDの実書影を利用する。許可不明・画像なしの場合は明示的な許可がある出版社公式書影のみ。data/cover-policy.json の根拠、各書籍の公式取得元URL・画像SHA256・確認日、版元ドットコムの場合は cover_evidence に個別ISBNページを必須とする。表紙画像をトリミング・加工せず、出典を近接表示。本文・中面は対象外。アフィリエイト開始前に営利サイトでの書影利用条件を再確認し、必要な掲載物・URLの通知等を行う。
- 年齢は各テーマの選書目安であり、一律の発達評価ではない。
- Amazonアソシエイト：出版社公式書誌のISBN-13（isbn13, isbn_checked）からチェック桁を検証しISBN-10を導出して、テキストのみの紹介リンクを生成。出版社リンク、リンク近傍の紹介料開示、フッターの明記を維持。書影は広告リンクにしない。ポプラ社は個人サイトの掲載条件に合わせて対象外とする。
- GitHub Pages（mainブランチの /docs）に静的HTMLを公開。データやデザインを変更したら build.py と check.py を実行し、生成済み docs/ も同じコミットに含める。カスタムドメインの CNAME は生成時にも維持する。Pages設定とCloudflare CNAME を紐づける。トップドメインの設定は変更しない。

- `data/selection-review.json`: 出版社横断で既存テーマを再選定した記録。旧選書・新選書・判断理由・確認元を保持する。書影の変更・削除要請を反映する。
