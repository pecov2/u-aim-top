# U-AIM トップ(u-aim.com)

u-aim.com の入り口ページです。各サイトはサブドメインで運営しています。

- AIM UNIVERSITY: https://aim.u-aim.com/ (pecov2/aim-u-aim)
- Myon ミュオン: https://spirit.u-aim.com/ (pecov2/spirit-u-aim)

`python3 build.py` でページを作ります。サイトを増やすときは build.py の `SITES` を書きかえます。

- 新着記事は、ページを開いたときに各サイトの `feed.xml` を読んで表示します(ビルドし直す必要はありません)。
- WordPress 時代の URL(`content/aim-old-paths.txt`)には、aim.u-aim.com の同じパスへ転送するページを置いています。一覧にない `/archives/…` や `/wp-content/…` も、404 ページから aim.u-aim.com へ転送します。
- `ads.txt` は u-aim.com 直下に置く必要があります(サブドメインの広告もこのファイルで認証されます)。
