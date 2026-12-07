#!/usr/bin/env python3
# ============================================================
# ===== build_jobdetail v1 =====
# 求人データ（jobs/jobs-detail.json）から、求人詳細ページを生成する。
#
#   ・現在公開しているページと同じマークアップを出す。
#     デザイン（クラス・レイアウト・共通ヘッダー/フッター）は変更しない。
#   ・原稿は PRM（pal-recruit-manager）が書き出す JSON を正本とする。
#   ・同じ原稿から何度生成しても同じ結果になる（冪等）。
#
#   使い方:
#     python3 -I tools/build_jobdetail.py                 生成
#     python3 -I tools/build_jobdetail.py --check         現在のファイルと一致するか確認
#     python3 -I tools/build_jobdetail.py --root <dir>    出力先を変える（PRMの公開処理が使う）
#     python3 -I tools/build_jobdetail.py --json          結果をJSONで返す
# ============================================================
import json, html, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _opt(name, default):
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


SITE = os.path.abspath(_opt('--root', os.path.join(ROOT, 'site', 'redesign')))
DATA = os.path.abspath(_opt('--data', os.path.join(SITE, 'jobs', 'jobs-detail.json')))
CHECK = '--check' in sys.argv
JSON_OUT = '--json' in sys.argv

E = html.escape

# ============================================================
# ===== 応募受付状態 v1 =====
# PRM が書き出す jobs/jobs-detail.json の accepting を見て、
# 応募を受け付けていない求人には「応募する」ボタンを出さない。
# 古いデータ（この項目が無いもの）は従来どおり募集中として扱う。
# ============================================================


def accepting(j):
    return j.get('accepting', True) is not False


def entry_cta(j, p):
    """NEXT STEP のボタン。p は entry/ までの相対パス（'../../' または '../'）"""
    if accepting(j):
        return (f'      <a class="btn btn--red btn--lg" href="{p}entry/{E(j["slug"])}.html" '
                f'data-cta="job-detail" data-job-slug="{E(j["slug"])}">この求人に応募する</a>')
    return (f'      <span class="btn btn--ghost btn--lg" aria-disabled="true" '
            f'data-accept-state="{E(j.get("accept_state", "soon"))}">この求人は募集予定です（受付開始前）</span>\n'
            f'      <a class="btn btn--red btn--lg" href="{p}contact.html" '
            f'data-cta="job-detail-notyet">この求人について質問する</a>')
# 既存ページの書き方に合わせる。HOMEだけ相対HTML、ほかは本番サイトのパス。
NAV = [('home', 'ホーム', 'HOME'), ('about', 'PALを知る', 'ABOUT'),
       ('work', '仕事を知る', 'WORK'), ('people', '人を知る', 'PEOPLE'),
       ('career', 'キャリア', 'CAREER'), ('jobs', '募集職種', 'JOBS'),
       ('faq', 'FAQ', 'Q&amp;A')]


def nav_href(key, depth):
    if key == 'home':
        return '../' * depth + 'home.html'
    return '../' * (depth + 1) + key + '/'

LOGO = ('<span class="logo__plate"><img class="logo__img" src="{a}assets/images/pal-logo.webp" '
        'srcset="{a}assets/images/pal-logo-240.webp 240w, {a}assets/images/pal-logo.webp 600w" '
        'sizes="(max-width:760px) 62px, 70px" width="600" height="240" alt="" decoding="async">'
        '</span><span class="logo__txt">RECRUIT<small>株式会社PAL 採用サイト</small></span>')


def head(j, depth):
    """depth: redesign/ から何階層下か（jobs/ は1、jobs/openings/ は2）"""
    p = '../' * depth
    a = '../' * (depth + 1)
    ld = '\n'.join(
        f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>'
        for x in j.get('jsonld', []))
    # ===== 構造化データの出力方針 v1 =====
    # JobPosting を出さなかったときは、意図した動きであることが分かるよう
    # HTMLコメントで理由を残す（表示はされない）。
    if j.get('jsonld_note'):
        ld += (f'\n<!-- JobPosting は出力していません：{E(j["jsonld_note"])} -->')
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{E(j["seo_title"])}</title>
<meta name="description" content="{E(j["seo_description"])}">
<link rel="canonical" href="{j["canonical"]}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<!-- ===== FONT-ASYNC v1 START：Noto Sans JP の css2 は 570KB 超（gz 152KB）あり、
     render-blocking のままだと 4G で FCP を約 3 秒まで押し下げていた。
     Lato（2.5KB）だけ同期で読み、日本語は非同期にして描画を先に通す。
     ウェイト指定・display=swap・フォールバック（Hiragino / Yu Gothic）は変更しない。
     JS 無効時は noscript で従来どおり同期読み込みになる。 ===== -->
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=swap">
<link rel="stylesheet" media="print" onload="this.media='all';this.onload=null" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;800&display=swap">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;800&display=swap"></noscript>
<!-- ===== FONT-ASYNC v1 END ===== -->
<link rel="stylesheet" href="{a}assets/css/style.css?v=logo1">
<link rel="stylesheet" href="{p}assets/css/system-h.css">
<!-- ===== WHITE-EDITORIAL v1：採用サイト共通の白基調デザイン（A案）。
     NEXT STEP（.entry）とフッター（.ftr）の配色は
     assets/css/white-editorial.css が .we スコープで後勝ち上書きする。
     文言・リンク・会社情報は変更していない。
     戻すときは <body> の we と、この link の2行を外す。 ===== -->
<link rel="stylesheet" href="{p}assets/css/white-editorial.css?v=5">
<!-- ===== JOB PHOTOS v1：求人写真の掲載用。写真が無い求人では何も描画されない ===== -->
<link rel="stylesheet" href="{p}assets/css/job-photos.css?v=1">
{ld}
<style>
.proto-bar{{background:#000;color:#fff;padding:10px 20px;font-size:12.5px;text-align:center;position:relative;z-index:600}}
.proto-bar b{{color:#ff8186}}
@media (prefers-reduced-motion:reduce){{ .reveal{{opacity:1!important;transform:none!important}} }}
</style>
</head>'''


def header(j, depth):
    p = '../' * depth
    a = '../' * (depth + 1)
    nl = '\n'
    cur = ' aria-current="page" class="is-current"'
    gnav = nl.join(
        f'      <a href="{nav_href(h, depth)}"{cur if h == "jobs" else ""}>{ja}<small>{en}</small></a>'
        for h, ja, en in NAV)
    drawer = nl.join(
        f'  <a href="{nav_href(h, depth)}"{cur if h == "jobs" else ""}>{ja}<span>{en}</span></a>'
        for h, ja, en in NAV)
    return f'''<body class="we">
<div class="proto-bar">{j["proto_note"]}</div>
<a class="skip-link" href="#main">本文へスキップ</a>
<header class="hdr" id="hdr">
  <div class="hdr__inner">
    <a class="logo" href="{p}home.html" aria-label="PAL RECRUIT トップへ">{LOGO.format(a=a)}</a>
    <nav class="gnav" aria-label="グローバルメニュー">
{gnav}
    </nav>
    <!-- ===== ENTRY CTA v2 START：準備中のボタンを、求人ごとのエントリーページへの導線に差し替え ===== -->
    <a class="btn btn--red hdr__cta" href="{p}entry/index.html" data-cta="header">ENTRY</a>
    <!-- ===== ENTRY CTA v2 END ===== -->
    <button class="hdr__toggle" id="navToggle" aria-expanded="false" aria-controls="drawer" aria-label="メニューを開く"><span></span><span></span><span></span>MENU</button>
  </div>
</header>
<div class="drawer" id="drawer">
{drawer}
  <!-- ===== ENTRY CTA v2 START：準備中のボタンを、求人ごとのエントリーページへの導線に差し替え ===== -->
  <a class="btn btn--red" href="{p}entry/index.html" data-cta="drawer">エントリーする</a>
  <a class="btn btn--ghost" href="{p}contact.html" data-cta="drawer-contact">採用に関するお問い合わせ</a>
  <!-- ===== ENTRY CTA v2 END ===== -->
</div>
'''


def footer(depth):
    p = '../' * depth
    a = '../' * (depth + 1)
    n = '../' * (depth + 1)
    return f'''<footer class="ftr">
  <div class="wrap">
    <div class="ftr__top">
      <div class="ftr__about">
        <a class="logo" href="{p}home.html">{LOGO.format(a=a)}</a>
        <p>株式会社PAL｜DXソリューションカンパニー。「物流をコストから、戦略資産に。」を掲げ、分断された物流現場・システム・設備・データをつなぎ、物流DXの設計・実装・運用・改善までを担います。</p>
        <dl class="ftr__info"><dt>会社名</dt><dd>株式会社PAL</dd><dt>設立</dt><dd>2000年12月</dd><dt>代表</dt><dd>辻 有吾</dd><dt>資本金</dt><dd>9,000万円</dd><dt>従業員</dt><dd>120名<br>アルバイト・パートを含めると約1,600名</dd><dt>拠点</dt><dd>大阪本社 / 東京オフィス</dd></dl>
      </div>
      <div><h3>RECRUIT</h3><nav aria-label="採用サイト内ナビゲーション"><a href="{n}about/">PALを知る</a><a href="{n}work/">仕事を知る</a><a href="{n}career/">キャリアパス</a><a href="{n}people/">社員インタビュー・1日の流れ</a><a href="{n}jobs/">募集要項</a><a href="{n}faq/">よくある質問</a><a href="{p}entry/index.html" data-cta="footer">エントリー</a><a href="{p}contact.html" data-cta="footer-contact">採用に関するお問い合わせ</a></nav></div>
      <div><h3>COMPANY</h3><nav aria-label="コーポレートサイトへのリンク">
        <a href="https://www.pal-style.co.jp/about/mission/" target="_blank" rel="noopener">ミッション・バリュー</a>
        <a href="https://www.pal-style.co.jp/about/message/" target="_blank" rel="noopener">トップメッセージ</a>
        <a href="https://www.pal-style.co.jp/about/role/" target="_blank" rel="noopener">私たちの役割</a>
        <a href="https://www.pal-style.co.jp/service/" target="_blank" rel="noopener">サービス・事業</a>
        <a href="https://www.pal-style.co.jp/case/" target="_blank" rel="noopener">物流DX事例</a>
        <a href="https://www.pal-style.co.jp/company/" target="_blank" rel="noopener">会社概要</a>
        <a href="https://www.pal-style.co.jp/contact-service/" target="_blank" rel="noopener">お問い合わせ（サービスについて）</a>
      </nav></div>
    </div>
    <div class="ftr__bottom"><small>© 2026 PAL Co., Ltd.</small><small>株式会社PAL コーポレートサイト：<a href="https://www.pal-style.co.jp/" target="_blank" rel="noopener">www.pal-style.co.jp</a></small></div>
  </div>
</footer>
<script src="{a}assets/js/app.js" defer></script>
<script>
(function(){{
  "use strict";
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches;
  var targets = document.querySelectorAll('.reveal');
  if(reduce){{ targets.forEach(function(el){{ el.classList.add('is-in'); }}); return; }}
  if('IntersectionObserver' in window && targets.length){{
    var io = new IntersectionObserver(function(entries){{
      entries.forEach(function(en){{ if(en.isIntersecting){{ en.target.classList.add('is-in'); io.unobserve(en.target); }} }});
    }},{{threshold:.12, rootMargin:'0px 0px -6% 0px'}});
    targets.forEach(function(t){{ io.observe(t); }});
  }} else {{ targets.forEach(function(t){{ t.classList.add('is-in'); }}); }}
}})();
</script>
</body>
</html>
'''


# ---------- 本文（A型：jobs/openings/*.html） ----------------------------

def crumb(j, depth):
    p = '../' * depth
    jobs = f'{p}jobs.html' if depth == 2 else '../' * (depth + 1) + 'jobs/'
    return (f'<nav class="crumb" aria-label="パンくず"><div class="wrap">'
            f'<a href="{p}home.html">採用情報</a><a href="{jobs}">募集職種</a>'
            f'<span aria-current="page">{E(j["crumb"])}</span></div></nav>')


# ============================================================
# ===== JOB PHOTOS v1：求人写真 =====
# PRM が渡す写真データだけを描く。写真が無ければ空文字を返すので、
# 既存の求人（写真なし）のHTMLは1文字も変わらない。
# 画像のパスは PRM 側で検証済みのサイト内相対パス。
# ============================================================

def _img(ph, pre, cls='jdfig', lazy=True):
    """写真1枚。width/height を必ず入れてレイアウトのずれを防ぐ"""
    src = ph.get('src') or ''
    if not src:
        return ''
    wh = ''
    if ph.get('w') and ph.get('h'):
        wh = ' width="%d" height="%d"' % (int(ph['w']), int(ph['h']))
    # 管理画面のプレビューでは、PRM が配信する絶対パス（/api/...）が来る。
    # その場合はサイト内の相対パスを前に付けない。
    if src.startswith('/') or src.startswith('http'):
        pre = ''
    focus = ph.get('focus') or 'center'
    cap = ph.get('caption') or ''
    cap_html = '<figcaption>%s</figcaption>' % E(cap) if cap else ''
    ld = ' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    return ('<figure class="%s %s--%s"><img src="%s%s" alt="%s"%s%s>%s</figure>'
            % (cls, cls, focus, pre, E(src), E(ph.get('alt') or ''), wh, ld, cap_html))


def hero_html(j, pre):
    ph = j.get('hero')
    if not ph or not ph.get('src'):
        return ''
    body = '    ' + _img(ph, pre, lazy=False)
    return '\n<section class="jdhero reveal">\n  <div class="wrap">\n' + body + '\n  </div>\n</section>'


def photos_html(items, pre):
    """節のうしろに並べる写真。layout=pair が続くときは2枚を横に並べる"""
    if not items:
        return ''
    out, i = [], 0
    while i < len(items):
        cur = items[i]
        if (cur.get('layout') == 'pair') and i + 1 < len(items) and items[i + 1].get('layout') == 'pair':
            out.append('      <div class="jdfigs">%s%s</div>'
                       % (_img(cur, pre), _img(items[i + 1], pre)))
            i += 2
        else:
            out.append('      ' + _img(cur, pre))
            i += 1
    return '\n'.join(out)


def gallery_html(j, pre):
    items = j.get('gallery') or []
    if not items:
        return ''
    figs = '\n'.join('        ' + _img(x, pre) for x in items)
    return ('\n    <section class="jdsec jdgal reveal">\n'
            '      <h2 class="jdsec__h"><span class="en">PHOTO</span>職場の様子</h2>\n'
            '      <div class="jdgal__g">\n' + figs + '\n      </div>\n    </section>')


def blocks_html(blocks):
    out = []
    for b in blocks:
        t = b['type']
        if t == 'text':
            out.append(f'      <p class="jdtext">{b["value"]}</p>')
        elif t == 'sub':
            cls = 'jdsub jdsub--first' if b.get('first') else 'jdsub'
            out.append(f'      <p class="{cls}">{E(b["value"])}</p>')
        elif t == 'tag':
            cls = 'jdtag jdtag--w' if b.get('w') else 'jdtag'
            out.append(f'      <p class="{cls}">{E(b["value"])}</p>')
        elif t in ('jdcards', 'jdlist', 'jdben'):
            # 箇条書きは「1行1項目」の文字列でも受け取れる（PRMの入力欄がその形式）
            raw = b['items']
            lst = [x for x in raw.split('\n') if x.strip()] if isinstance(raw, str) else raw
            items = ''.join(f'<li>{i}</li>' for i in lst)
            out.append(f'      <ul class="{t}">{items}</ul>')
        elif t == 'spec':
            rows = ''.join(f'<dt>{E(k)}</dt><dd>{v}</dd>' for k, v in b['rows'])
            out.append(f'      <div class="jdspec"><dl>{rows}</dl></div>')
        elif t == 'note':
            out.append(f'      <p class="note">{b["html"]}</p>')
        elif t == 'rel':
            links = '\n'.join(
                f'        <a class="btn btn--ghost" href="{l["href"]}">{E(l["label"])}'
                f'<span class="btn__ico" aria-hidden="true">▶</span></a>' for l in b['links'])
            out.append(f'      <p class="jdrel">\n{links}\n      </p>')
    return '\n'.join(out)


def main_openings(j):
    sums = []
    for r in j['summary']:
        cls = 'jdsum__v jdsum__v--big' if r.get('big') else 'jdsum__v'
        sub = f'<span class="jdsum__s">{E(r["sub"])}</span>' if r.get('sub') else ''
        sums.append(f'      <div class="jdsum__i"><dt>{E(r["dt"])}</dt>'
                    f'<dd class="{cls}">{E(r["dd"])}{sub}</dd></div>')
    secs = []
    # ===== JOB PHOTOS v1：節番号ごとの写真を、その節のうしろに置く =====
    pre = '../../'
    photos = j.get('photos') or {}
    for s in j['sections']:
        ph = photos_html(photos.get(str(s.get('no') or '')) or [], pre)
        ph = ('\n' + ph) if ph else ''
        secs.append(
            f'''    <section class="jdsec reveal">
      <h2 class="jdsec__h"><span class="en">{E(s["no"])}</span>{E(s["title"])}</h2>
{blocks_html(s["blocks"])}{ph}
    </section>''')
    # 節に結びつかない写真は、本文の最後にまとめる
    tail = photos_html(photos.get('_end') or [], pre)
    if tail:
        secs.append('    <section class="jdsec reveal">\n' + tail + '\n    </section>')
    gal = gallery_html(j, pre)
    if gal:
        secs.append(gal.strip('\n'))
    nl2 = '\n\n'
    e = j.get('entry', {})
    cm = (j['head_comment'] + '\n') if j.get('head_comment') else ''
    st = f'\n    <p class="jdh__st">{j["status_note"]}</p>' if j.get('status_note') else ''
    hn = f'\n    <p class="note">{j["header_note"]}</p>' if j.get('header_note') else ''
    return f'''<main id="main">
{crumb(j, 2)}

{cm}<section class="jdh reveal">
  <div class="wrap">
    <p class="slabel">{E(j["slabel"])}</p>
    <h1 class="jdh__t">{E(j["title"])}</h1>
    <p class="jdh__lv">{E(j["level_label"])}</p>{st}
    <dl class="jdsum">
{chr(10).join(sums)}
    </dl>{hn}
  </div>
</section>
{hero_html(j, '../../')}
<section class="sec sec--tight">
  <div class="wrap">
{nl2.join(secs)}
  </div>
</section>

<section class="entry">
  <div class="entry__inner wrap--narrow reveal">
    <p class="entry__label en">NEXT STEP</p>
    <h2>{e.get("h2", "")}</h2>
    <p>{e.get("lead", "")}</p>
    <div class="entry__ctas"><!-- ===== ENTRY CTA v3 START：受付中の求人だけ応募ボタンを出す（募集予定は問い合わせへ） ===== -->
{entry_cta(j, "../../")}
      <!-- ===== ENTRY CTA v3 END ===== --></div>
    <p class="entry__sec" style="margin-bottom:6px"><a href="../../contact.html" data-cta="job-detail-contact">応募の前に質問する（採用に関するお問い合わせ）</a></p>
    <p class="entry__sec"><a href="../../jobs.html">ほかの募集中の求人を見る</a></p>
  </div>
</section>
</main>'''


# ---------- 本文（B型：ドライバー jobs/*.html） --------------------------

def main_driver(j):
    secs = []
    for s in j['sections']:
        sid = f' id="{s["id"]}"' if s.get('id') else ''
        lead = f'<p class="slead">{s["lead"]}</p>' if s.get('lead') else ''
        if s.get('points'):
            head_html = (f'<div class="shead reveal" style="margin-bottom:20px">'
                         f'<p class="slabel">{E(s["slabel"])}</p>'
                         f'<h2 class="stitle" style="font-size:clamp(21px,2.5vw,29px)">{s["title"]}</h2></div>')
            items = '\n'.join(
                f'      <li class="drvpt"><span class="en">{E(p["no"])}</span><b>{p["h"]}</b>'
                f'<p>{p["body"]}</p></li>' for p in s['points'])
            inner = f'    {head_html}\n    <ul class="drvpts reveal">\n{items}\n    </ul>'
        elif s.get('cards'):
            inner = (f'    <div class="shead reveal" style="margin-bottom:20px">\n'
                     f'      <p class="slabel">{E(s["slabel"])}</p>\n'
                     f'      <h2 class="stitle" style="font-size:clamp(21px,2.5vw,29px)">{s["title"]}</h2>\n'
                     f'      {lead}\n    </div>\n'
                     '    <ul class="jdcards reveal">\n'
                     + '\n'.join(f'      <li>{c}</li>' for c in s['cards']) + '\n    </ul>')
        elif s.get('flow'):
            head_html = (f'<div class="shead reveal" style="margin-bottom:20px">'
                         f'<p class="slabel">{E(s["slabel"])}</p>'
                         f'<h2 class="stitle" style="font-size:clamp(21px,2.5vw,29px)">{s["title"]}</h2></div>')
            items = '\n'.join(
                f'      <li><span class="en">{E(f_["no"])}</span><b>{f_["h"]}</b><ul>'
                + ''.join(f'<li>{i}</li>' for i in f_['items']) + '</ul></li>'
                for f_ in s['flow'])
            inner = f'    {head_html}\n    <ol class="drvflow reveal">\n{items}\n    </ol>'
        elif s.get('boxes'):
            head_html = (f'<div class="shead reveal" style="margin-bottom:20px">'
                         f'<p class="slabel">{E(s["slabel"])}</p>'
                         f'<h2 class="stitle" style="font-size:clamp(21px,2.5vw,29px)">{s["title"]}</h2></div>')
            boxes = []
            for b in s['boxes']:
                cls = 'drvbox drvbox--wide' if b.get('wide') else 'drvbox'
                gs = []
                for g in b['groups']:
                    rows = '\n'.join(f'          <dt>{E(k)}</dt><dd>{v}</dd>' for k, v in g['rows'])
                    sty = f' style="{g["style"]}"' if g.get('style') else ''
                    gs.append(f'''        <h3 class="drvbox__h"{sty}><span class="en">{E(g["no"])}</span>{E(g["title"])}</h3>
        <div class="spec"><dl>
{rows}
        </dl></div>''')
                boxes.append(f'''      <section class="{cls}">
{chr(10).join(gs)}
      </section>''')
            notes = ''.join(
                f'\n    <p class="note"{" style=" + chr(34) + n["style"] + chr(34) if n.get("style") else ""}>'
                f'{n["html"]}</p>' for n in s.get('notes', []))
            inner = (f'    {head_html}\n    <div class="drvboxes reveal">\n'
                     + '\n'.join(boxes) + '\n    </div>' + notes)
        elif s.get('compare'):
            rows = '\n'.join(f'      <dt>{E(k)}</dt><dd>{v}</dd>' for k, v in s['compare'])
            links = '\n'.join(
                f'    <p{" style=" + chr(34) + l["style"] + chr(34) if l.get("style") else ""}>'
                f'<a class="btn btn--ghost" href="{l["href"]}">{E(l["label"])}'
                f'<span class="btn__ico" aria-hidden="true">▶</span></a></p>' for l in s.get('links', []))
            inner = (f'    <div class="shead reveal" style="margin-bottom:18px">\n'
                     f'      <p class="slabel">{E(s["slabel"])}</p>\n'
                     f'      <h2 class="stitle" style="font-size:clamp(21px,2.5vw,29px)">{s["title"]}</h2>\n'
                     f'      {lead}\n    </div>\n'
                     f'    <div class="spec reveal"><dl class="drvcmp">\n{rows}\n    </dl></div>\n{links}')
        else:
            links = '\n'.join(
                f'    <p{" style=" + chr(34) + l["style"] + chr(34) if l.get("style") else ""}>'
                f'<a class="btn btn--ghost" href="{l["href"]}">{E(l["label"])}'
                f'<span class="btn__ico" aria-hidden="true">▶</span></a></p>' for l in s.get('links', []))
            inner = (f'    <div class="shead reveal" style="margin-bottom:18px">'
                     f'<p class="slabel">{E(s["slabel"])}</p>'
                     f'<h2 class="stitle" style="font-size:clamp(21px,2.5vw,29px)">{s["title"]}</h2>'
                     f'{lead}</div>\n{links}')
        secs.append(f'<section class="sec sec--tight"{sid}>\n  <div class="wrap">\n{inner}\n  </div>\n</section>')

    e = j.get('entry', {})
    extra = ''
    if j.get('entry_extra_link'):
        l = j['entry_extra_link']
        extra = (f'\n    <div class="entry__ctas" style="margin-top:14px">'
                 f'<a class="btn btn--ghost btn--lg" href="{l["href"]}">{E(l["label"])}'
                 f'<span class="btn__ico" aria-hidden="true">▶</span></a></div>')
    sec2 = ''
    if j.get('entry_sec_link'):
        l = j['entry_sec_link']
        sec2 = f'\n    <p class="entry__sec"><a href="{l["href"]}">{E(l["label"])}</a></p>'
    # ===== JOB PHOTOS v1：ドライバー型は本文のうしろに写真を置く =====
    _ph = j.get('photos') or {}
    _all = []
    for _k in sorted(_ph.keys()):
        _all.extend(_ph[_k])
    _body = photos_html(_all, '../')
    driver_photos = ('\n<section class="sec sec--tight"><div class="wrap">\n'
                     + _body + '\n</div></section>') if _body else ''
    _gal = gallery_html(j, '../')
    if _gal:
        driver_photos += ('\n<section class="sec sec--tight"><div class="wrap">'
                          + _gal + '\n</div></section>')

    nl2 = '\n\n'
    return f'''<main id="main">
{crumb(j, 1)}

<section class="phead reveal">
  <div class="wrap">
    <p class="slabel">{E(j["slabel"])}</p>
    <h1 class="ptitle">{j["title"]}</h1>
    <p class="plead">{j["lead"]}</p>
  </div>
</section>
{hero_html(j, '../')}
{nl2.join(secs)}{driver_photos}

<section class="entry">
  <div class="entry__inner wrap--narrow reveal">
    <p class="entry__label en">NEXT STEP</p>
    <h2>{e.get("h2", "")}</h2>
    <p>{e.get("lead", "")}</p>
    <div class="entry__ctas"><!-- ===== ENTRY CTA v3 START：受付中の求人だけ応募ボタンを出す（募集予定は問い合わせへ） ===== -->
{entry_cta(j, "../")}
      <!-- ===== ENTRY CTA v3 END ===== --></div>{extra}
    <p class="entry__sec" style="margin-bottom:6px"><a href="../contact.html" data-cta="job-detail-contact">応募の前に質問する（採用に関するお問い合わせ）</a></p>{sec2}
  </div>
</section>
</main>'''


# ---------- 書き出し ------------------------------------------------------

def render(j):
    depth = 2 if j['template'] == 'openings' else 1
    body = main_openings(j) if j['template'] == 'openings' else main_driver(j)
    return head(j, depth) + '\n' + header(j, depth) + '\n' + body + '\n' + footer(depth)


def main():
    with open(DATA, encoding='utf-8') as f:
        data = json.load(f)
    results = []
    for j in data['jobs']:
        rel = j['detail_path']
        path = os.path.join(SITE, rel)
        content = render(j)
        old = None
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                old = f.read()
        if CHECK:
            results.append((rel, 'OK' if old == content else ('DIFF' if old is not None else 'MISSING')))
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        results.append((rel, 'same' if old == content else ('updated' if old is not None else 'created')))

    ng = [r for r in results if r[1] in ('DIFF', 'MISSING')]
    if JSON_OUT:
        print(json.dumps({'ok': not (CHECK and ng), 'root': SITE, 'jobs': len(data['jobs']),
                          'files': [{'path': r, 'state': s} for r, s in results],
                          'changed': [r for r, s in results if s in ('created', 'updated')],
                          'ng': [r for r, s in ng]}, ensure_ascii=False))
        sys.exit(1 if (CHECK and ng) else 0)
    for rel, st in results:
        print(f'  {st:8} {rel}')
    print(f'{len(results)} files')
    if CHECK and ng:
        print(f'NG: {len(ng)} 件が一致しません。')
        sys.exit(1)
    if CHECK:
        print('OK: 生成物と一致しています。')


if __name__ == '__main__':
    main()
