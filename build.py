#!/usr/bin/env python3
"""u-aim.com のトップ(各サイトの入り口)を作る。

使い方: python3 build.py
- サイトの一覧は下の SITES を書きかえる(準備中のサイトは url を空に)
- 各サイトの新着記事は、ページを開いたときにブラウザが各サイトの feed.xml を読んで表示する
- WordPress 時代の URL(content/aim-old-paths.txt)には、aim.u-aim.com の同じパスへ転送するページを置く
"""
import html, os, shutil
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.abspath(__file__))
JST = timezone(timedelta(hours=9))
esc = lambda s: html.escape(str(s), quote=True)

SITE = {
    "name": "U-AIM",
    "url": "https://u-aim.com",
    "lead": "好きなことを、深く。",
    "about": "U-AIM は、テーマごとに小さな読みものサイトを運営しています。FPS のための PC 設定から、宇宙や神話のふしぎまで。",
    "contact": "",                         # お問い合わせフォームの URL(Google フォームなど)
    "ga": "",                              # Google アナリティクスの測定 ID
    "adsense": "ca-pub-8050823753741478",
}
# サイト: (キー, 名前, ひとこと, 説明, URL, 色, 文字色)
SITES = [
    ("aim", "AIM UNIVERSITY", "FPS × PC設定", "撃ち勝つ環境は、設定で作る。PC設定・回線・デバイスを、勝ちに直結する順番で。", "https://aim.u-aim.com/", "#FFD84D", "#1E1F24"),
    ("myon", "Myon ミュオン", "宇宙・自然・神話・こころ", "世界は、思ったより不思議。日常をちょっと面白くする知識マガジン。", "https://spirit.u-aim.com/", "#f5c2d6", "#2a2321"),
    ("en", "English", "英語", "準備中です。", "", "#dfe7f2", "#1f3a5f"),
    ("travel", "Travel", "旅行", "準備中です。", "", "#e8efe2", "#2f4a2a"),
]


def page(title, body, desc, path, extra=""):
    full = f"{title}｜{SITE['name']}" if title != SITE["name"] else f"{SITE['name']}｜{SITE['lead']}"
    ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={SITE["ga"]}"></script>'
          f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{SITE['ga']}');</script>\n") if SITE["ga"] else ""
    ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={SITE["adsense"]}" crossorigin="anonymous"></script>\n') if SITE["adsense"] else ""
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="google-site-verification" content="je_pc231iBQYWUbg4uSlQ4kXUlQir4-WV-FEVbzVlks">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE['url']}{path}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;700;800&family=Zen+Kaku+Gothic+New:wght@900&display=swap" onload="this.onload=null;this.rel=\'stylesheet\'">\n<noscript><link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;700;800&family=Zen+Kaku+Gothic+New:wght@900&display=swap" rel="stylesheet"></noscript>
<link rel="stylesheet" href="/style.css">
{ga}{ads}{extra}</head>
<body>
<header class="top"><div class="in"><a class="logo" href="/">U-AIM</a><nav><a href="/#sites">Sites</a><a href="/#latest">Latest</a><a href="/about/">About</a></nav></div></header>
<main>
{body}
</main>
<footer class="foot"><div class="in">
<a class="logo" href="/">U-AIM</a>
<ul>{"".join(f'<li><a href="{s[4]}">{esc(s[1])}</a></li>' for s in SITES if s[4])}<li><a href="/about/">運営者情報</a></li><li><a href="/privacy/">プライバシーポリシー</a></li><li><a href="/contact/">お問い合わせ</a></li></ul>
<p>&copy; {datetime.now(JST).year} U-AIM</p>
</div></footer>
</body>
</html>
"""


FEED_JS = """<script>
(async()=>{
  const box=document.getElementById('feed');if(!box)return;
  const feeds=JSON.parse(box.dataset.feeds);
  const all=[];
  await Promise.all(feeds.map(async([key,name,url,bg,fg])=>{
    try{
      const r=await fetch(url+'feed.xml',{cache:'no-cache'});if(!r.ok)return;
      const x=new DOMParser().parseFromString(await r.text(),'text/xml');
      x.querySelectorAll('item').forEach((it,i)=>{if(i>=8)return;
        all.push({key,name,bg,fg,title:it.querySelector('title')?.textContent||'',link:it.querySelector('link')?.textContent||'',
          date:new Date(it.querySelector('pubDate')?.textContent||0),desc:it.querySelector('description')?.textContent||''});});
    }catch(e){}
  }));
  if(!all.length){box.innerHTML='<p class="feed-empty">新着記事を読み込めませんでした。各サイトから記事をご覧ください。</p>';return;}
  all.sort((a,b)=>b.date-a.date);
  const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  box.innerHTML=all.slice(0,12).map(p=>`<a class="post" href="${esc(p.link)}"><span class="post-site" style="--bg:${p.bg};--fg:${p.fg}">${esc(p.name)}</span><span class="post-t">${esc(p.title)}</span><span class="post-d">${esc(p.desc.slice(0,70))}…</span><time>${p.date.getFullYear()}.${String(p.date.getMonth()+1).padStart(2,'0')}.${String(p.date.getDate()).padStart(2,'0')}</time></a>`).join('');
})();
</script>"""


def home():
    import json
    cards = ""
    for i, (key, name, kicker, desc, url, bg, fg) in enumerate(SITES, 1):
        inner = (f'<span class="site-n">{i:02d}</span><span class="site-k">{esc(kicker)}</span>'
                 f'<span class="site-t">{esc(name)}</span><span class="site-d">{esc(desc)}</span>'
                 + (f'<span class="site-go">{esc(url.replace("https://", "").rstrip("/"))} →</span>' if url else '<span class="site-go">COMING SOON</span>'))
        style = f'style="--bg:{bg};--fg:{fg}"'
        cards += (f'<a class="site site-{key}" href="{url}" {style}>{inner}</a>' if url
                  else f'<div class="site site-{key} soon" {style}>{inner}</div>')
    feeds = [[k, n, u, b, f] for k, n, _, _, u, b, f in SITES if u]
    body = f"""<section class="hero"><div class="in">
<p class="hero-k">U-AIM — independent media</p>
<h1>{esc(SITE['lead'])}</h1>
<p class="hero-d">{esc(SITE['about'])}</p>
</div></section>
<section class="in" id="sites"><h2 class="h">Sites</h2><div class="sites">{cards}</div></section>
<section class="in" id="latest"><h2 class="h">Latest</h2><div class="feed" id="feed" data-feeds="{esc(json.dumps(feeds, ensure_ascii=False))}"><p class="feed-empty">読み込み中…</p></div></section>"""
    return page(SITE["name"], body, SITE["about"], "/", FEED_JS)


def text_page(title, inner, path, desc=""):
    body = f'<article class="in doc"><h1>{esc(title)}</h1>{inner}</article>'
    return page(title, body, desc or title, path)


ABOUT = """<p>U-AIM は、テーマごとに分けた読みものサイトをまとめて運営しています。</p>
<h2>運営しているサイト</h2><ul>{sites}</ul>
<h2>運営者</h2><p>U-AIM 編集部</p>
<p>お問い合わせは<a href="/contact/">お問い合わせページ</a>からお願いします。</p>"""

PRIVACY = """<h2>基本方針</h2><p>個人情報の重要性を深く認識し、法令を守って、個人情報の取得・利用・管理を適切に行います。このポリシーは u-aim.com と、そのサブドメインで運営するすべてのサイト(aim.u-aim.com、spirit.u-aim.com など)に適用します。</p>
<h2>個人情報の利用目的</h2><p>お問い合わせへの返信など、ご本人に同意いただいた目的のためにだけ使います。</p>
<h2>第三者への提供</h2><p>法令にもとづく場合やご本人の同意がある場合を除き、個人情報を第三者に提供しません。</p>
<h2>アクセス解析</h2><p>サイトの改善のため、Google アナリティクスを使うことがあります。Cookie を使って、個人を特定しない形でアクセス情報を集めます。ブラウザの設定で Cookie を無効にできます。</p>
<h2>広告</h2><p>第三者配信の広告サービス(Google AdSense)を利用しています。広告配信事業者は、ユーザーの興味に応じた広告を表示するために Cookie を使うことがあります。パーソナライズ広告は <a href="https://www.google.com/settings/ads" rel="noopener" target="_blank">広告設定</a> で無効にできます。</p>
<h2>アフィリエイト</h2><p>Amazon アソシエイト・プログラム、楽天アフィリエイト、バリューコマースなどのアフィリエイトプログラムに参加しています。記事内の商品リンクから購入があった場合、サイトに紹介料が支払われることがあります。</p>
<h2>免責事項</h2><p>掲載している情報は、できるかぎり正確になるよう努めていますが、正確性や安全性を保証するものではありません。サイトの利用によって生じた損害について、責任を負いかねます。</p>
<h2>著作権</h2><p>サイトの文章・画像の著作権は、運営者または権利者にあります。リンクは自由ですが、画像への直接リンクはご遠慮ください。</p>
<h2>改定</h2><p>このポリシーは必要に応じて見直し、変更したときはこのページでお知らせします。</p>
<p class="small">制定・改定: {date}</p>"""


def redirect(to):
    u = esc(to)
    return (f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>移動しました</title>'
            f'<link rel="canonical" href="{u}">'
            f'<meta http-equiv="refresh" content="0; url={u}"><script>location.replace({to!r}+location.hash)</script></head>'
            f'<body><p>このページは <a href="{u}">{u}</a> に移動しました。</p></body></html>')


NOT_FOUND = """<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>ページが見つかりません｜U-AIM</title>
<script>
// WordPress 時代の URL(記事・画像)は aim.u-aim.com へ
(function(){var p=location.pathname;
if(/^\\/(archives|wp-content|aim)(\\/|$)/.test(p)){location.replace('https://aim.u-aim.com'+p+location.search+location.hash);}})();
</script><link rel="stylesheet" href="/style.css"></head>
<body><main class="in doc"><h1>ページが見つかりません</h1><p>URL が変わったか、ページが削除された可能性があります。</p><p><a href="/">U-AIM トップへ</a></p></main></body></html>"""

GENERATED = ["index.html", "about", "privacy", "contact", "archives", "aim", "feed", "プライバシーポリシー", "お問い合わせ", "404.html"]


def write(path, text):
    full = os.path.join(ROOT, path.strip("/"), "index.html") if path.strip("/") else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(text)


def build():
    for g in GENERATED:
        full = os.path.join(ROOT, g)
        if os.path.isdir(full):
            shutil.rmtree(full)
        elif os.path.exists(full):
            os.remove(full)
    write("/", home())
    sites = "".join(f'<li><a href="{s[4]}">{esc(s[1])}</a>({esc(s[2])})</li>' for s in SITES if s[4])
    write("/about/", text_page("運営者情報", ABOUT.format(sites=sites), "/about/", SITE["about"]))
    write("/privacy/", text_page("プライバシーポリシー", PRIVACY.format(date="2026年12月9日"), "/privacy/"))
    contact = (f'<p>お問い合わせは、下のフォームからお送りください。</p><p><a class="btn" href="{esc(SITE["contact"])}" rel="noopener" target="_blank">お問い合わせフォーム →</a></p>'
               if SITE["contact"] else "<p>お問い合わせフォームは現在準備中です。</p>")
    write("/contact/", text_page("お問い合わせ", contact, "/contact/"))
    # WordPress 時代の URL
    n = 0
    for line in open(os.path.join(ROOT, "content", "aim-old-paths.txt"), encoding="utf-8"):
        p = line.strip()
        if p and not p.startswith("#"):
            write(p, redirect("https://aim.u-aim.com" + p))
            n += 1
    write("/feed/", redirect("https://aim.u-aim.com/feed.xml"))
    write("/プライバシーポリシー/", redirect("/privacy/"))
    write("/お問い合わせ/", redirect("/contact/"))
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(NOT_FOUND)
    urls = ["/", "/about/", "/privacy/", "/contact/"]
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{SITE['url']}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    print(f"トップを作りました(旧 URL の転送ページ {n} 件)")


if __name__ == "__main__":
    build()
