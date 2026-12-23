# その子に、3冊。
絵本に特化した独立した選書サイト。生活の場面・気持ち・好みから、絵本を3冊ずつ提案する。
予定ドメイン: https://ehon.3satsu.com/

## 開発
Python 3.10+（標準ライブラリのみ）。
```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8789 --directory docs
```

- `data/books.json`: 実在と書誌情報を出版社で確認した絵本。出版社ページへのリンクを保持。
- `data/collections.json`: テーマ・年齢の目安・3冊の選書理由。必ず異なる3冊。
- `assets/`: 独自のデザイン・SVG。作品の表紙や本文は無断転載しない。表紙を加える場合はタイトル・著者・出版社・取得元と利用条件（営利サイトでの扱いを含む）を確認のうえ、無加工・縦横比維持で掲載。
- 年齢は各テーマの選書目安であり、一律の発達評価ではない。
- Amazonアソシエイトは現時点で未導入。公開URLの登録、商品リンクの確認、必要な広告開示を行ってから導入。
- GitHub Pages（mainブランチの /docs）に静的HTMLを公開。データやデザインを変更したら build.py と check.py を実行し、生成済み docs/ も同じコミットに含める。カスタムドメイン移行時は SITE_URL と docs/CNAME を更新し、Pages設定とCloudflare CNAMEを紐づける。トップドメインの設定は変更しない。
