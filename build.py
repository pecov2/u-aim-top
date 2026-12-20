#!/usr/bin/env python3
"""u-aim.com のトップ(各サイトの入り口)を作る。

使い方: python3 build.py
- サイトの一覧は下の SITES を書きかえる(準備中のサイトは url を空に)
- 各サイトの新着記事は、ページを開いたときにブラウザが各サイトの feed.xml を読んで表示する(feed=True のサイトだけ)
- サイトの絵(一覧でマウスを乗せたときに出る絵)は ART に SVG で書く
- WordPress 時代の URL(content/aim-old-paths.txt)には、aim.u-aim.com の同じパスへ転送するページを置く
- og.png(SNS でシェアされたときの画像)は tools/og.html をブラウザで 1200×630 に撮ったもの
"""
import html, json, os, shutil
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.abspath(__file__))
JST = timezone(timedelta(hours=9))
esc = lambda s: html.escape(str(s), quote=True)

SITE = {
    "name": "U-AIM",
    "url": "https://u-aim.com",
    "lead": "好きなことを、深く。",
    "about": "U-AIM は、テーマごとに小さな読みものサイトとアプリを運営しています。FPS のための PC 設定から、宇宙や神話のふしぎ、外国語の学び直しまで。",
    "contact": "",                         # お問い合わせフォームの URL(Google フォームなど)
    "ga": "",                              # Google アナリティクスの測定 ID
    "adsense": "ca-pub-8050823753741478",
}

# サイト一覧。url が空のサイトは「準備中」として出る。feed=True のサイトは新着記事を読みに行く。
# ac: そのサイトの差し色 / bg・fg: 絵の地の色と文字色
SITES = [
    dict(key="aim", name="AIM UNIVERSITY", kicker="FPS × PC設定", en="Settings for winning",
         desc="撃ち勝つ環境は、設定で作る。PC設定・回線・デバイスを、勝ちに直結する順番で。",
         url="https://aim.u-aim.com/", ac="#FF5A1F", bg="#17181C", fg="#F4F2EE", feed=True),
    dict(key="myon", name="Myon ミュオン", kicker="宇宙・自然・神話・こころ", en="A magazine of wonder",
         desc="世界は、思ったより不思議。日常をちょっと面白くする知識マガジン。",
         url="https://spirit.u-aim.com/", ac="#D985A5", bg="#D985A5", fg="#2A2321", feed=True),
    dict(key="lang", name="ことばラボ", kicker="外国語の学び直し", en="Kotoba Lab",
         desc="英語・韓国語・中国語・スペイン語…。大人の学び直しのための、ことばの教科書。単語クイズや聞き取りパズルも。",
         url="https://lang.u-aim.com/", ac="#2F5BD3", bg="#FBF7EE", fg="#1E2433", feed=True),
    dict(key="shogi", name="詰将棋", kicker="詰将棋・必至問題", en="Tsume Shogi",
         desc="1手詰から13手詰までの詰将棋388問と、必至問題105問。ブラウザで盤を動かして、そのまま解けます。",
         url="https://shogi.u-aim.com/", ac="#C23A20", bg="#F1ECE2", fg="#1B1814", feed=False),
    dict(key="anzan", name="フラッシュ暗算", kicker="フラッシュ暗算・そろばん", en="Flash Anzan",
         desc="20級から二十段まで、検定の条件どおりに数字が出るフラッシュ暗算の練習。画面で使えるそろばんと見取り算も。",
         url="https://anzan.u-aim.com/", ac="#D4432C", bg="#1B1C21", fg="#F4F1E9", feed=False),
    dict(key="app", name="Apps", kicker="黄金比ツールとアプリ案内", en="Tools & app guide",
         desc="画面に黄金比の図形を重ねる PHI OVERLAY(Windows ソフトとブラウザ拡張)。ほかのアプリは、テーマごとのサイトへの案内です。",
         url="https://app.u-aim.com/", ac="#2E9E6B", bg="#1E2433", fg="#F1EEE6", feed=False),
    dict(key="travel", name="Travel", kicker="旅行", en="Coming next",
         desc="準備中です。", url="", ac="#8A8A80", bg="#E6E2D8", fg="#121214", feed=False),
]

# 自社ソフト(AIM UNIVERSITY の記事で案内しているもの)
TUNER = dict(url="https://aim.u-aim.com/archives/2776/",
             lead="ゲームの前に、PC の設定をまとめて診断。",
             desc="リフレッシュレート・メモリ速度・電源プラン・マウス加速など、ゲームに関わる Windows の設定を 20 項目まとめて診断。回線の遅延・揺れ・パケットロスも測れます。診断と回線テストは無料、変えた設定はいつでも元に戻せます。")

# トップの中ほどに置く、スクロールで文字が濃くなる文章
MANIFESTO = "U-AIM は、好きなことを深く掘るための、小さなメディアの集まりです。FPS の設定、宇宙と神話、外国語、ブラウザのアプリ。テーマごとにサイトを分けて、毎日すこしずつ育てています。"

# 一覧の帯に流れることば
TOPICS = ["PC設定", "Ping", "宇宙", "神話", "英語", "韓国語", "詰将棋", "フラッシュ暗算", "回線", "こころ", "中国語", "マウス感度", "星座"]

FONTS = "https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700;800&family=Instrument+Serif:ital@0;1&family=Zen+Kaku+Gothic+New:wght@700;900&display=swap"

# サイトの絵(viewBox 0 0 400 300)
ART = {
    "aim": """<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="300" fill="#17181C"/>
<g fill="none" stroke="#F4F2EE" stroke-width="1.5"><circle cx="200" cy="150" r="104" opacity=".18"/><circle cx="200" cy="150" r="70" opacity=".35"/><circle cx="200" cy="150" r="36"/>
<path d="M200 20v80M200 200v80M40 150h120M240 150h120"/></g>
<g stroke="#F4F2EE" stroke-width="1" opacity=".35">""" + "".join(f'<path d="M{20+i*20} 284v8"/>' for i in range(19)) + """</g>
<circle cx="200" cy="150" r="7" fill="#FF5A1F"/><circle cx="200" cy="150" r="18" fill="none" stroke="#FF5A1F" stroke-width="2"/>
<text x="24" y="40" fill="#F4F2EE" font-family="Inter Tight,sans-serif" font-weight="700" font-size="13" letter-spacing="2">PING 08ms</text>
<text x="376" y="40" fill="#FF5A1F" text-anchor="end" font-family="Inter Tight,sans-serif" font-weight="700" font-size="13" letter-spacing="2">240Hz</text></svg>""",
    "myon": """<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="300" fill="#D985A5"/>
<circle cx="268" cy="118" r="70" fill="#F5D66D"/><circle cx="268" cy="118" r="70" fill="none" stroke="#2A2321" stroke-width="2"/>
<path d="M-10 214C60 160 110 262 190 210S320 150 410 200V300H-10Z" fill="#F4EBD5" stroke="#2A2321" stroke-width="2"/>
<path d="M-10 250C70 205 120 290 200 248S330 200 410 238" fill="none" stroke="#E87950" stroke-width="10"/>
<g fill="#2A2321"><path d="M80 70l4 10 10 4-10 4-4 10-4-10-10-4 10-4z"/><path d="M130 120l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/><path d="M350 40l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/></g>
<circle cx="56" cy="138" r="4" fill="#2A2321"/></svg>""",
    "lang": """<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="300" fill="#FBF7EE"/>
<g stroke="#1E2433" stroke-width="1" opacity=".12">""" + "".join(f'<path d="M0 {30+i*30}h400"/>' for i in range(9)) + """</g>
<path d="M48 60h150a20 20 0 0 1 20 20v62a20 20 0 0 1-20 20H104l-30 26v-26H48a20 20 0 0 1-20-20V80a20 20 0 0 1 20-20z" fill="#2F5BD3"/>
<text x="123" y="132" text-anchor="middle" fill="#FBF7EE" font-family="Inter Tight,sans-serif" font-weight="800" font-size="52">Hello</text>
<path d="M352 130H220a20 20 0 0 0-20 20v58a20 20 0 0 0 20 20h86l28 24v-24h18a20 20 0 0 0 20-20v-58a20 20 0 0 0-20-20z" fill="#fff" stroke="#1E2433" stroke-width="2"/>
<text x="286" y="191" text-anchor="middle" fill="#1E2433" font-family="Zen Kaku Gothic New,sans-serif" font-weight="900" font-size="30">こんにちは</text>
<g font-family="sans-serif" font-weight="700" font-size="22"><circle cx="300" cy="66" r="26" fill="#D9465B"/><text x="300" y="74" text-anchor="middle" fill="#fff">가</text>
<circle cx="356" cy="76" r="20" fill="#C8402B"/><text x="356" y="83" text-anchor="middle" fill="#fff" font-size="18">你</text>
<circle cx="70" cy="240" r="22" fill="#E7B53C"/><text x="70" y="248" text-anchor="middle" fill="#1E2433" font-size="20">ñ</text></g></svg>""",
    "shogi": """<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="300" fill="#F1ECE2"/>
<rect x="104" y="64" width="192" height="192" fill="#E0B46E" stroke="#1B1814" stroke-width="2"/>
<g stroke="#1B1814" stroke-width="1" opacity=".55">""" + "".join(f'<path d="M{110+i*20} 70v180M110 {70+i*20}h180"/>' for i in range(1, 9)) + """</g>
<rect x="110" y="70" width="180" height="180" fill="none" stroke="#1B1814" stroke-width="1.5"/>
<g font-family="Zen Kaku Gothic New,serif" font-weight="900" font-size="15" text-anchor="middle" fill="#1B1814">
<path d="M200 92l8 3 2 16h-20l2-16z" fill="#F4E3BD" stroke="#1B1814" stroke-width="1" transform="rotate(180 200 101)"/><text x="200" y="106" transform="rotate(180 200 101)">玉</text>
<path d="M200 112l8 3 2 16h-20l2-16z" fill="#F4E3BD" stroke="#1B1814" stroke-width="1"/><text x="200" y="127">金</text>
<path d="M180 132l8 3 2 16h-20l2-16z" fill="#F4E3BD" stroke="#1B1814" stroke-width="1"/><text x="180" y="147">歩</text></g>
<circle cx="324" cy="78" r="30" fill="#C23A20"/><text x="324" y="89" text-anchor="middle" fill="#F1ECE2" font-family="Zen Kaku Gothic New,serif" font-weight="900" font-size="30">詰</text>
<text x="36" y="270" fill="#1B1814" font-family="Inter Tight,sans-serif" font-weight="700" font-size="13" letter-spacing="2" opacity=".7">388 + 105</text></svg>""",
    "anzan": """<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="300" fill="#1B1C21"/>
<text x="40" y="200" fill="#F4F1E9" font-family="Inter Tight,sans-serif" font-weight="800" font-size="150" letter-spacing="-4">857</text>
<g transform="translate(318 40)"><rect x="-34" y="0" width="68" height="220" rx="8" fill="none" stroke="#F4F1E9" stroke-opacity=".25" stroke-width="2"/>
<line x1="0" y1="8" x2="0" y2="212" stroke="#F4F1E9" stroke-opacity=".35" stroke-width="2"/><rect x="-34" y="64" width="68" height="6" fill="#F4F1E9" fill-opacity=".6"/>
<path d="M-28 50L-12 38H12L28 50L12 62H-12Z" fill="#D4432C"/>
<path d="M-28 84L-12 72H12L28 84L12 96H-12Z" fill="#D4432C"/><path d="M-28 110L-12 98H12L28 110L12 122H-12Z" fill="#D4432C"/>
<path d="M-28 160L-12 148H12L28 160L12 172H-12Z" fill="#F4F1E9" fill-opacity=".3"/><path d="M-28 186L-12 174H12L28 186L12 198H-12Z" fill="#F4F1E9" fill-opacity=".3"/></g>
<text x="40" y="250" fill="#F4F1E9" font-family="Inter Tight,sans-serif" font-weight="700" font-size="13" letter-spacing="2" opacity=".6">3桁 15口 1.5秒</text></svg>""",
    "app": """<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="300" fill="#1E2433"/>
<g fill="none" stroke="#F1EEE6" stroke-width="1.2" opacity=".45"><rect x="40" y="51.1" width="320" height="197.8"/><path d="M237.8 51.1L237.8 248.9"/><path d="M237.8 173.3L360 173.3"/><path d="M284.5 173.3L284.5 248.9"/><path d="M237.8 202.2L284.5 202.2"/><path d="M266.6 173.3L266.6 202.2"/><path d="M266.6 191.2L284.5 191.2"/><path d="M273.4 191.2L273.4 202.2"/><path d="M266.6 195.4L273.4 195.4"/><path d="M270.8 191.2L270.8 195.4"/></g>
<path d="M40 248.9A197.8 197.8 0 0 1 237.8 51.1A122.2 122.2 0 0 1 360 173.3A75.5 75.5 0 0 1 284.5 248.9A46.7 46.7 0 0 1 237.8 202.2A28.9 28.9 0 0 1 266.6 173.3A17.8 17.8 0 0 1 284.5 191.2A11 11 0 0 1 273.4 202.2A6.8 6.8 0 0 1 266.6 195.4A4.2 4.2 0 0 1 270.8 191.2" fill="none" stroke="#2E9E6B" stroke-width="3" stroke-linecap="round"/>
<circle cx="270.8" cy="191.2" r="5" fill="#F5D66D"/>
<text x="360" y="37.1" text-anchor="end" fill="#F1EEE6" font-family="Instrument Serif,serif" font-style="italic" font-size="26">φ 1.618</text></svg>""",
}


def page(title, body, desc, path, extra="", tail="", body_class=""):
    full = f"{title}｜{SITE['name']}" if title != SITE["name"] else f"{SITE['name']}｜{SITE['lead']}"
    ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={SITE["ga"]}"></script>'
          f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{SITE['ga']}');</script>\n") if SITE["ga"] else ""
    ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={SITE["adsense"]}" crossorigin="anonymous"></script>\n') if SITE["adsense"] else ""
    live = [s for s in SITES if s["url"]]
    foot_sites = "".join(f'<li><a href="{s["url"]}">{esc(s["name"])}</a></li>' for s in live)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="google-site-verification" content="je_pc231iBQYWUbg4uSlQ4kXUlQir4-WV-FEVbzVlks">
<meta name="theme-color" content="#F1EEE6">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE['url']}{path}">
<meta property="og:image" content="{SITE['url']}/og.png">
<meta property="og:site_name" content="U-AIM">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONTS}" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link href="{FONTS}" rel="stylesheet"></noscript>
<link rel="stylesheet" href="/style.css">
<script>document.documentElement.classList.add('js')</script>
{ga}{ads}{extra}</head>
<body class="{body_class}">
<a class="skip" href="#main">本文へ</a>
<header class="top"><div class="in">
<a class="logo" href="/" aria-label="U-AIM トップ"><svg class="logo-m" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 1v6M12 17v6M1 12h6M17 12h6" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="2.4" fill="var(--hot)"/></svg><span>U-AIM</span></a>
<nav aria-label="メイン"><a href="/#sites">Sites</a><a href="/#software">Software</a><a href="/#latest">Latest</a><a href="/about/">About</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot">
<div class="in foot-g">
<div class="foot-c"><p class="foot-h">Sites</p><ul>{foot_sites}</ul></div>
<div class="foot-c"><p class="foot-h">Software</p><ul><li><a href="{TUNER['url']}">AIM TUNER</a></li></ul></div>
<div class="foot-c"><p class="foot-h">Info</p><ul><li><a href="/about/">運営者情報</a></li><li><a href="/privacy/">プライバシーポリシー</a></li><li><a href="/contact/">お問い合わせ</a></li></ul></div>
<div class="foot-c foot-r"><a class="totop" href="#main">Back to top <span aria-hidden="true">↑</span></a></div>
</div>
<div class="in"><p class="foot-word" aria-hidden="true">U-AIM</p></div>
<div class="in foot-b"><p>&copy; {datetime.now(JST).year} U-AIM</p><p class="foot-tag">{esc(SITE['lead'])}</p></div>
</footer>
{tail}</body>
</html>
"""


HOME_JS = r"""<script>
(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const fine=matchMedia('(pointer: fine)').matches;

/* ---- reveal ---- */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
$$('.rv').forEach(el=>io.observe(el));

/* ---- hero: the reticle is a scope; inside it the words are magnified ---- */
const hero=$('.hero'),ret=$('.reticle'),coord=$('.hero-coord'),ht=$('.hero-t'),scope=$('.scope');
if(hero&&ret&&!calm){
  let tx=0,ty=0,x=-200,y=-200,user=false,t0=performance.now(),vis=true,raf=0;
  hero.classList.add('live');
  // 誰も触っていないときは、照準が文字を一つずつ狙っていく
  const cs=$$('.hero-t > .hero-chars i'),order=[0,4,8,2,6,9,3,1,7,5];let k=0,next=0;
  const idle=t=>{if(t>next){k=(k+1)%order.length;next=t+1500}
    const b=hero.getBoundingClientRect(),r=(cs[order[k]%cs.length]||ht).getBoundingClientRect();
    return [r.left+r.width/2-b.left,r.top+r.height/2-b.top]};
  hero.addEventListener('pointermove',e=>{if(e.pointerType!=='mouse')return;const b=hero.getBoundingClientRect();tx=e.clientX-b.left;ty=e.clientY-b.top;user=true;hero.classList.add('aiming')});
  hero.addEventListener('pointerleave',()=>{user=false;hero.classList.remove('aiming')});
  hero.addEventListener('pointerdown',e=>{const b=hero.getBoundingClientRect(),r=document.createElement('span');r.className='hit';r.style.left=(e.clientX-b.left)+'px';r.style.top=(e.clientY-b.top)+'px';hero.appendChild(r);setTimeout(()=>r.remove(),700)});
  new IntersectionObserver(es=>{vis=es[0].isIntersecting;if(vis&&!raf)raf=requestAnimationFrame(loop)}).observe(hero);
  const loop=t=>{raf=0;if(!vis)return;
    if(!user){[tx,ty]=idle(t-t0)}
    if(x<-100){x=tx;y=ty}
    x+=(tx-x)*(user?.2:.07);y+=(ty-y)*(user?.2:.07);
    ret.style.transform=`translate3d(${x}px,${y}px,0)`;
    if(coord)coord.textContent=`X ${String(Math.max(0,Math.round(x))).padStart(4,'0')}  Y ${String(Math.max(0,Math.round(y))).padStart(4,'0')}`;
    if(scope){const b=hero.getBoundingClientRect(),h=ht.getBoundingClientRect();
      scope.style.setProperty('--sr',(ret.offsetWidth*.43)+'px');scope.style.setProperty('--sx',(x-(h.left-b.left)+160)+'px');scope.style.setProperty('--sy',(y-(h.top-b.top)+160)+'px')}
    raf=requestAnimationFrame(loop)};
  raf=requestAnimationFrame(loop);
}

/* ---- manifesto: words darken as you scroll ---- */
const mt=$$('.mani-t [aria-hidden] i');
if(mt.length&&!calm){
  const sec=$('.mani');let ticking=false;
  const upd=()=>{ticking=false;const r=sec.getBoundingClientRect(),vh=innerHeight;
    const p=Math.min(1,Math.max(0,(vh*.85-r.top)/(r.height*.9)));const n=Math.round(p*mt.length);
    mt.forEach((c,i)=>c.classList.toggle('lit',i<n))};
  addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(upd)}},{passive:true});upd();
}

/* ---- sites: a preview follows the pointer ---- */
const peek=$('.peek');
if(peek&&fine&&!calm){
  let px=0,py=0,qx=0,qy=0,on=false,raf=0;
  const step=()=>{qx+=(px-qx)*.18;qy+=(py-qy)*.18;peek.style.transform=`translate3d(${qx}px,${qy}px,0)`;raf=on||Math.abs(px-qx)>.5?requestAnimationFrame(step):0};
  $$('.row[data-art]').forEach(a=>{
    a.addEventListener('pointerenter',e=>{peek.innerHTML=$('.row-art',a).innerHTML;peek.classList.add('on');on=true;if(!qx){qx=e.clientX;qy=e.clientY}if(!raf)raf=requestAnimationFrame(step)});
    a.addEventListener('pointermove',e=>{px=e.clientX;py=e.clientY});
    a.addEventListener('pointerleave',()=>{peek.classList.remove('on');on=false});
  });
}

/* ---- latest posts from each site ---- */
const box=$('#feed');
if(box){
  const feeds=JSON.parse(box.dataset.feeds),all=[];
  const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const fmt=d=>`${d.getFullYear()}.${String(d.getMonth()+1).padStart(2,'0')}.${String(d.getDate()).padStart(2,'0')}`;
  let cur='all';
  const draw=()=>{
    const list=all.filter(p=>cur==='all'||p.key===cur).slice(0,9);
    box.innerHTML=list.map((p,i)=>`<a class="post" href="${esc(p.link)}" style="--ac:${p.ac}"><span class="post-n">${String(i+1).padStart(2,'0')}</span><span class="post-site">${esc(p.name)}</span><span class="post-b"><span class="post-t">${esc(p.title)}</span><span class="post-d">${esc(p.desc.slice(0,80))}…</span></span><time datetime="${p.date.toISOString()}">${fmt(p.date)}</time><span class="post-go" aria-hidden="true">↗</span></a>`).join('')||'<p class="feed-empty">まだ記事がありません。</p>';
  };
  Promise.all(feeds.map(async([key,name,url,ac])=>{
    try{const r=await fetch(url+'feed.xml',{cache:'no-cache'});if(!r.ok)return;
      const x=new DOMParser().parseFromString(await r.text(),'text/xml');
      x.querySelectorAll('item').forEach((it,i)=>{if(i>=9)return;
        all.push({key,name,ac,title:it.querySelector('title')?.textContent||'',link:it.querySelector('link')?.textContent||'',
          date:new Date(it.querySelector('pubDate')?.textContent||0),desc:(it.querySelector('description')?.textContent||'').replace(/<[^>]+>/g,'')});});
    }catch(e){}
  })).then(()=>{
    if(!all.length){box.innerHTML='<p class="feed-empty">新着記事を読み込めませんでした。各サイトから記事をご覧ください。</p>';return}
    all.sort((a,b)=>b.date-a.date);draw();
    $$('.chip').forEach(b=>b.addEventListener('click',()=>{cur=b.dataset.k;$$('.chip').forEach(c=>c.setAttribute('aria-pressed',c===b));draw()}));
    $('.chips')?.removeAttribute('hidden');
  });
}
})();
</script>"""


def home():
    live = [s for s in SITES if s["url"]]
    # 見出しを 1 文字ずつに(照準を合わせると文字が反応する)
    lines = [["好きな", "ことを、"], ["深く。"]]   # スマホでは区切りごとに改行
    n = iter(range(99))
    chars = "".join('<span class="ln">' + "".join('<span class="seg">' + "".join(f'<i style="--d:{next(n)}">{esc(c)}</i>' for c in seg) + '</span>' for seg in ln) + '</span>' for ln in lines)
    rows = ""
    for i, s in enumerate(SITES, 1):
        st = f'style="--ac:{s["ac"]};--abg:{s["bg"]};--afg:{s["fg"]}"'
        art = ART.get(s["key"], "")
        inner = (f'<span class="row-n">{i:02d}</span>'
                 f'<span class="row-t">{esc(s["name"])}</span>'
                 f'<span class="row-k"><span class="row-en">{esc(s["en"])}</span>{esc(s["kicker"])}</span>'
                 f'<span class="row-d">{esc(s["desc"])}</span>'
                 + (f'<span class="row-u">{esc(s["url"].replace("https://", "").rstrip("/"))}<span aria-hidden="true"> ↗</span></span>' if s["url"] else '<span class="row-u">Coming soon</span>')
                 + (f'<span class="row-art">{art}</span>' if art else ""))
        rows += (f'<li class="rv"><a class="row row-{s["key"]}" href="{s["url"]}" {st} data-art>{inner}</a></li>' if s["url"]
                 else f'<li class="rv"><div class="row row-{s["key"]} soon" {st}>{inner}</div></li>')
    marquee = "".join(f'<span>{esc(t)}</span><span class="mq-dot" aria-hidden="true">✳</span>' for t in TOPICS)
    feeds = [[s["key"], s["name"], s["url"], s["ac"]] for s in live if s["feed"]]
    chips = '<button class="chip" type="button" data-k="all" aria-pressed="true">All</button>' + "".join(
        f'<button class="chip" type="button" data-k="{s["key"]}" aria-pressed="false" style="--ac:{s["ac"]}">{esc(s["name"])}</button>' for s in live if s["feed"])
    checks = [("リフレッシュレート", "OK", 1), ("電源プラン", "要確認", .55), ("マウス加速", "OK", 1), ("メモリ速度", "OK", .9), ("Game Mode", "OK", 1), ("回線の揺れ", "4ms", .8)]
    ui = "".join(f'<li style="--w:{w}"><span>{esc(n)}</span><span class="bar"><i></i></span><b class="{"warn" if v == "要確認" else ""}">{esc(v)}</b></li>' for n, v, w in checks)
    body = f"""<section class="hero" aria-labelledby="hero-t">
<div class="in hero-top"><p class="eyebrow">Independent media &amp; tools</p><p class="hero-coord" aria-hidden="true">X 0000  Y 0000</p></div>
<div class="in"><h1 class="hero-t" id="hero-t"><span class="sr">{esc(SITE['lead'])}</span><span class="hero-chars" aria-hidden="true">{chars}</span><span class="scope" aria-hidden="true"><span class="scope-in"><span class="hero-chars">{chars}</span></span></span></h1></div>
<div class="in hero-foot">
<p class="hero-d">{esc(SITE['about'])}</p>
<ul class="hero-stats"><li><b>{len(live):02d}</b><span>Sites</span></li><li><b>01</b><span>Software</span></li><li><b>Daily</b><span>毎日更新</span></li></ul>
<a class="hero-go" href="#sites"><span>Explore</span><span class="arr" aria-hidden="true">↓</span></a>
</div>
<div class="reticle" aria-hidden="true"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="34" fill="none" stroke="currentColor" stroke-width="1"/><circle class="ret-o" cx="60" cy="60" r="52" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="4 8"/><path d="M60 4v30M60 86v30M4 60h30M86 60h30" stroke="currentColor" stroke-width="1.5"/><circle cx="60" cy="60" r="2.5" fill="currentColor"/></svg></div>
</section>
<div class="mq" aria-hidden="true"><div class="mq-in">{marquee}{marquee}</div></div>
<section class="sec mani" aria-label="U-AIM について"><div class="in mani-g"><p class="eyebrow"><span class="idx">(00)</span> About</p><p class="mani-t"><span class="sr">{esc(MANIFESTO)}</span><span aria-hidden="true">{"".join(f"<i>{esc(c)}</i>" for c in MANIFESTO)}</span></p></div></section>
<section class="sec" id="sites" aria-labelledby="sites-t">
<div class="in sec-h rv"><p class="eyebrow"><span class="idx">(01)</span> Index</p><h2 class="sec-t" id="sites-t">Sites<em>&amp; apps</em></h2><p class="sec-d">読みものサイトが 3 つと、詰将棋、フラッシュ暗算、ツールとアプリの案内。それぞれのテーマを、ひとつずつ深く。</p></div>
<ol class="in index">{rows}</ol>
<div class="peek" aria-hidden="true"></div>
</section>
<section class="sec tuner" id="software" aria-labelledby="sw-t">
<div class="in tuner-g">
<div class="tuner-txt rv"><p class="eyebrow"><span class="idx">(02)</span> Software</p><h2 class="sec-t" id="sw-t">AIM TUNER</h2>
<p class="tuner-lead">{esc(TUNER['lead'])}</p><p class="tuner-d">{esc(TUNER['desc'])}</p>
<p class="tuner-cta"><a class="btn" href="{TUNER['url']}">AIM TUNER を見る<span aria-hidden="true">→</span></a><span class="tuner-note">Windows 用 · 診断は無料</span></p></div>
<div class="tuner-ui rv" aria-hidden="true"><div class="win"><div class="win-bar"><i></i><i></i><i></i><span>AIM TUNER — 診断</span></div>
<div class="win-b"><div class="gauge"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="50" fill="none" stroke="currentColor" stroke-opacity=".12" stroke-width="10"/><circle class="g-arc" cx="60" cy="60" r="50" fill="none" stroke="var(--hot)" stroke-width="10" stroke-linecap="round" pathLength="100" stroke-dasharray="90 100" transform="rotate(-90 60 60)"/></svg><b>18<small>/20</small></b><span>項目 OK</span></div>
<ul class="checks">{ui}</ul></div></div></div>
</div>
</section>
<section class="sec" id="latest" aria-labelledby="latest-t">
<div class="in sec-h rv"><p class="eyebrow"><span class="idx">(03)</span> Journal</p><h2 class="sec-t" id="latest-t">Latest<em>from the sites</em></h2>
<div class="chips" role="group" aria-label="サイトで絞りこむ" hidden>{chips}</div></div>
<div class="in"><div class="feed" id="feed" aria-live="polite" data-feeds="{esc(json.dumps(feeds, ensure_ascii=False))}"><p class="feed-empty">読み込み中…</p></div></div>
</section>"""
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "alternateName": ["u-aim.com"], "url": SITE["url"] + "/"}
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    return page(SITE["name"], body, SITE["about"], "/", extra=extra, tail=HOME_JS, body_class="home")


def text_page(title, inner, path, desc=""):
    body = f'<article class="in doc"><h1>{esc(title)}</h1>{inner}</article>'
    return page(title, body, desc or title, path)


ABOUT = """<p>U-AIM は、テーマごとに分けた読みものサイトとアプリをまとめて運営しています。</p>
<h2>運営しているサイト</h2><ul>{sites}</ul>
<h2>ソフトウェア</h2><ul><li><a href="{tuner}">AIM TUNER</a>(FPS のための Windows 設定の診断・調整ソフト)</li></ul>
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
            f'<link rel="canonical" href="{u}"><link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml">'
            f'<meta http-equiv="refresh" content="0; url={u}"><script>location.replace({to!r}+location.hash)</script></head>'
            f'<body><p>このページは <a href="{u}">{u}</a> に移動しました。</p></body></html>')


NOT_FOUND = """<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>ページが見つかりません｜U-AIM</title>
<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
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
    sites = "".join(f'<li><a href="{s["url"]}">{esc(s["name"])}</a>({esc(s["kicker"])})</li>' for s in SITES if s["url"])
    write("/about/", text_page("運営者情報", ABOUT.format(sites=sites, tuner=TUNER["url"]), "/about/", SITE["about"]))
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
