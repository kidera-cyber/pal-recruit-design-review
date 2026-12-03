# -*- coding: utf-8 -*-
"""
===== CROSSOVER v3：相関図セクションの正本 =====

site/redesign/newtop-c-v2.html の #crossover セクションを、
HTML + インラインSVG + CSS + JavaScript で組み直す。

  python3 -I tools/build_crossover.py --check   生成結果と現在のファイルを比べる
  python3 -I tools/build_crossover.py --apply   newtop-c-v2.html / CSS / JS を更新する

旧 .xn2（1枚のイメージ画像）は撤去する。画像ファイル自体は
assets/images/home-crossover-bpo*.webp に残すが、どこからも参照しない。
戻すときは git show で XNET v2 のブロックを取り出す。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

import svg_min                                   # noqa: E402
import xv_bbox                                   # noqa: E402
import xv_scenes                                 # noqa: E402
import xv_wires                                  # noqa: E402

SRC_HTML = os.path.join(ROOT, 'site/redesign/newtop-c-v2.html')
CSS_PATH = os.path.join(ROOT, 'site/redesign/assets/css/pal-crossover.css')
JS_PATH = os.path.join(ROOT, 'site/redesign/assets/js/pal-crossover.js')
VER = '20261130a'

START = '<!-- ===== CROSSOVER v3 START'
END = '<!-- ===== CROSSOVER v3 END ===== -->'
OLD_START = '<!-- ============================================================\n     ===== XNET v2 START'
OLD_END = '<!-- ===== XNET v1 END ===== -->'

RED = '#E60012'

# ------------------------------------------------------------------ 文言（承認済み原稿）
#   3領域の名称・英字・一行説明 … about.html#people と同じ文字列
#   説明・関わる相手           … work.html の #role-bpo / #role-fde / #role-system と同じ文字列
FIELDS = [
    dict(k='bpo', no='01', en='BPO / Operation', ja='BPO・現場運営',
         one='現場を安定させ、改善を進める',
         desc='現場を安定して回しながら、より良い運営へ改善していくこと。'
              '改善が、そのまま現場の変化になります。',
         with_='現場スタッフ／拠点責任者／取引先／DX・システム部門',
         href='work.html#role-bpo', cta='物流センター運営の仕事を見る'),
    dict(k='fde', no='02', en='Forward Deployed Engineer', ja='FDE',
         one='現場課題を技術につなぐ',
         desc='現場の課題を技術要件へ整理し、実際に動く仕組みまで持っていくこと。'
              'つくった仕組みが、現場に定着します。',
         with_='物流現場のスタッフ／BPO・現場運営／システム・プロダクト企画',
         href='work.html#role-fde', cta='FDEの仕事を見る'),
    dict(k='sys', no='03', en='System / Product', ja='システム・プロダクト開発',
         one='現場で使われる仕組みをつくる',
         desc='つくって引き渡すのではなく、現場で使われる状態まで関わること。'
              '見えなかったデータが、判断を変えます。',
         with_='物流現場／FDE／プロダクト企画',
         href='work.html#role-system', cta='システム・プロダクト開発の仕事を見る'),
]

EDGES = [
    dict(k='bpo-fde', label='現場課題・知見', note='現場で起きていることが、技術側へ渡る'),
    dict(k='fde-sys', label='技術要件へ', note='課題が、つくれる形に翻訳される'),
    dict(k='sys-bpo', label='現場で使い、改善する', note='仕組みが現場に戻り、次の課題が見つかる'),
]

# PC（viewBox 1200x900）での配置。ステージは aspect-ratio を固定しているので % と一致する。
#   BPO（上）はテキストを左に置き、図版を右に寄せる。
#   中央の統合領域の周りを空け、左上の余白を見出しで埋めるため。
NODE_POS = {
    'bpo': dict(left=4.0, top=1.0, width=70.0),
    'fde': dict(left=0.0, top=54.0, width=29.0),
    'sys': dict(left=70.0, top=50.0, width=30.0),
}
EDGE_POS = {
    'bpo-fde': dict(left=19.8, top=47.8),
    'fde-sys': dict(left=49.2, top=91.0),
    'sys-bpo': dict(left=82.0, top=39.0),
}


# ------------------------------------------------------------------ SVG 生成
def _ns(svg):
    """FV専用のクラス名を CROSSOVER 用へ置き換える（どちらのCSSが効くか迷わないように）。"""
    return svg.replace('palfv-', 'xv-')


def _strip_smil(svg):
    """SMIL（animateMotion）を外し、CSS の offset-path で動かせる形にする。
       SMIL は CSS の animation:none で止められず、停止ボタンと
       prefers-reduced-motion に対応できないため。"""
    paths = []

    def rep(m):
        body = m.group(0)
        pm = re.search(r'<animateMotion\b[^>]*\spath="([^"]+)"[^>]*/>', body)
        if not pm:
            return body
        cm = re.search(r'class="([^"]*)"', body)
        dm = re.search(r'dur="([\d.]+)s"', body)
        bm = re.search(r'begin="(-?[\d.]+)s"', body)
        paths.append(dict(cls=(cm.group(1) if cm else '').split()[-1],
                          d=pm.group(1),
                          dur=float(dm.group(1)) if dm else 7.0,
                          begin=float(bm.group(1)) if bm else 0.0))
        return re.sub(r'<animateMotion\b[^>]*/>', '', body)

    svg = re.sub(r'<circle\b[^>]*>.*?</circle>', rep, svg, flags=re.S)
    return svg, paths


def scene(key):
    body = _ns(xv_scenes.SCENES[key]())
    extra = []
    if key == 'sys':
        body, extra = _strip_smil(body)
    vb, w, h = xv_bbox.view_box(body, pad=5.0)
    svg = (f'<svg class="xv3__scene xv3__scene--{key}" viewBox="{vb}" '
           f'aria-hidden="true" focusable="false">{body}</svg>')
    return svg, extra, w / h


def _map_css(paths):
    out = []
    for i, p in enumerate(paths):
        out.append(f'.xv3 .{p["cls"]}{{offset-path:path("{p["d"]}");offset-distance:0%;'
                   f'offset-rotate:0deg}}')
        out.append(f'.xv3.is-run .{p["cls"]}{{animation:xv-map {p["dur"]:.0f}s linear '
                   f'{p["begin"]:.0f}s infinite}}')
        out.append(f'.xv3.is-static .{p["cls"]}{{offset-distance:{38+i*22}%}}')
    return '\n'.join(out)


# ------------------------------------------------------------------ HTML
def html_block(scenes):
    o = []
    o.append('<!-- ===== CROSSOVER v3 START：3領域の相関図を、画像からHTML+SVGの\n'
             '     インタラクティブ図解に置き換える =====\n'
             '  【廃止】XNET v2 の1枚画像（assets/images/home-crossover-bpo*.webp）。\n'
             '     画像内に文字が入っていたため、文字をHTMLに出し直した。\n'
             '     画像ファイルは消していないが、どこからも参照していない。\n'
             '  【文言】3領域の名称・英字・一行説明は about.html#people と同じ。\n'
             '     説明文と「関わる相手」は work.html の #role-bpo / #role-fde /\n'
             '     #role-system と同じ文字列をそのまま使っている。新しい文は足していない。\n'
             '  【描画】tools/build_crossover.py が正本。SVGを手で直さないこと。\n'
             '  【安全側】JavaScript が動かなくても、3領域の名称・説明・リンクは表示される。\n'
             '     出現演出は .is-js が付いたときだけ有効にし、2.5秒の保険で必ず解除する。\n'
             '  【復元】git show <rev>:site/redesign/newtop-c-v2.html の XNET v2 ブロック。\n'
             '     ===== -->')
    o.append('<section class="secC sec--soft" id="crossover">')
    o.append('<div class="wrap">')
    # 共通の .reveal は使わない。あれは opacity:0 が既定で、
    # JavaScript が動かないと内容が読めないため（このセクションは自前で出し分ける）。
    o.append('<div class="xv3" data-sel="bpo">')

    # 見出し
    o.append('<div class="xv3__head">')
    o.append('<p class="kicker2"><span class="kicker2__en en">Crossover</span></p>')
    o.append('<h2 class="stitle xv3__title" data-cms="home.sec2">専門性が交わることで、仕事が動き出す。</h2>')
    o.append('<p class="xv3__lead" data-cms="home.sec2lead">現場で課題を見つけ、技術でつなぎ、'
             '仕組みとして実装する。つくった仕組みは、また現場で使われて改善されます。'
             'PALの3つの専門領域は、この循環の中でつながっています。</p>')
    o.append('</div>')

    # ステージ
    o.append('<div class="xv3__stage">')
    o.append(xv_wires.wires_svg())

    order = ['bpo', 'fde', 'sys']
    for i, k in enumerate(order):
        f = next(x for x in FIELDS if x['k'] == k)
        sel = 'true' if k == 'bpo' else 'false'
        o.append(f'<button type="button" class="xv3__node xv3__node--{k}" data-k="{k}" '
                 f'aria-pressed="{sel}" aria-controls="xv3-panel">')
        o.append(f'<span class="xv3__art">{scenes[k]}</span>')
        o.append('<span class="xv3__txt">')
        o.append(f'<span class="xv3__no en">{f["no"]}</span>')
        o.append(f'<span class="xv3__en en">{f["en"]}</span>')
        o.append(f'<b class="xv3__ja">{f["ja"]}</b>')
        o.append(f'<span class="xv3__one">{f["one"]}</span>')
        o.append('</span></button>')

        e = EDGES[i]
        last = ' xv3__edge--loop' if e['k'] == 'sys-bpo' else ''
        o.append(f'<div class="xv3__edge xv3__edge--{e["k"]}{last}">')
        o.append(f'<span class="xv3__stepwrap">{xv_wires.step_svg(last=bool(last))}</span>')
        o.append(f'<span class="xv3__edgetxt"><b class="xv3__edgelabel">{e["label"]}</b>'
                 f'<span class="xv3__edgenote">{e["note"]}</span></span>')
        o.append('</div>')

    o.append('<div class="xv3__hub">'
             '<span class="xv3__hubmark en">CROSSOVER</span>'
             '<span class="xv3__hubnote">3つの専門性が交わる点</span>'
             '</div>')
    o.append('</div>')  # /stage

    # 説明パネル（JSが無いときは3つとも並ぶ）
    o.append('<div class="xv3__panel" id="xv3-panel">')
    for f in FIELDS:
        on = ' is-on' if f['k'] == 'bpo' else ''
        o.append(f'<div class="xv3__desc{on}" data-k="{f["k"]}">')
        o.append(f'<b class="xv3__descttl"><span class="xv3__descno en">{f["no"]}</span>{f["ja"]}</b>')
        o.append(f'<p class="xv3__desctxt">{f["desc"]}</p>')
        o.append(f'<p class="xv3__with"><span class="xv3__withlabel">関わる相手</span>{f["with_"]}</p>')
        o.append(f'<p class="xv3__go"><a class="textlink textlink--sm" href="{f["href"]}">'
                 f'{f["cta"]}</a></p>')
        o.append('</div>')
    o.append('</div>')

    o.append('<p class="xv3__link"><a class="textlink textlink--sm" href="about.html#people">'
             '相関図の詳細をABOUTで見る</a></p>')
    o.append('<p class="xv3__ctl"><button type="button" class="xv3__toggle" aria-pressed="false">'
             '<span class="xv3__toggleicon" aria-hidden="true">Ⅱ</span>'
             '<span class="xv3__togglelabel">アニメーションを停止</span></button></p>')

    o.append('</div></div></section>')
    o.append(END)
    return '\n'.join(o)


# ------------------------------------------------------------------ CSS
def css(map_css, ratios):
    r = {k: f'{v:.4f}' for k, v in ratios.items()}
    return f"""/* ============================================================
   ===== PAL CROSSOVER v3 =====
   HOME の相関図セクション（#crossover）専用。
   セレクタはすべて .xv3 から始める。他セクション・FV（.palfv）には触れない。

   安全側の作り
     ・初期状態＝完成状態。CSSだけで読める図解になっている。
     ・出現演出は .xv3.is-js.is-pre が付いているときだけ。
       IntersectionObserver が動かなくても .is-pre は 2.5 秒で外れる。
     ・動くものは .xv3.is-run のときだけ動く。停止すると .is-static になり、
       止めた位置ではなく「完成した状態」で静止する。
     ・prefers-reduced-motion では最初から .is-run 相当の動きを出さない。
   ============================================================ */
.xv3{{--xv-ink:#111111;--xv-sub:#555555;--xv-line:#D1D5DB;--xv-edge:#A8B1BA;
  --xv-red:{RED};max-width:1120px;margin:0 auto}}
.xv3__head{{max-width:760px}}
.xv3__title{{margin:0}}
.xv3__lead{{margin:16px 0 0;max-width:640px;color:var(--xv-sub);
  font-size:clamp(13.5px,1.15vw,15px);line-height:2}}

/* ---------- ステージ（PC） ---------- */
.xv3__stage{{position:relative;margin:clamp(26px,3.4vw,44px) auto 0;
  width:100%;aspect-ratio:1200/900}}
.xv3__wires{{position:absolute;inset:0;width:100%;height:100%;overflow:visible}}

.xv3__node{{position:absolute;display:block;margin:0;padding:0;border:0;background:none;
  text-align:left;cursor:pointer;color:inherit;font:inherit;
  -webkit-appearance:none;appearance:none}}
.xv3__node--bpo{{left:{NODE_POS['bpo']['left']}%;top:{NODE_POS['bpo']['top']}%;width:{NODE_POS['bpo']['width']}%;
  display:flex;flex-direction:row-reverse;align-items:flex-end;gap:2%}}
.xv3__node--bpo .xv3__art{{flex:1 1 62%;min-width:0}}
.xv3__node--bpo .xv3__txt{{flex:0 0 32%;margin-top:0;margin-bottom:7%}}
.xv3__node--fde{{left:{NODE_POS['fde']['left']}%;top:{NODE_POS['fde']['top']}%;width:{NODE_POS['fde']['width']}%}}
.xv3__node--sys{{left:{NODE_POS['sys']['left']}%;top:{NODE_POS['sys']['top']}%;width:{NODE_POS['sys']['width']}%}}

.xv3__art{{display:block;position:relative}}
.xv3__scene{{display:block;width:100%;height:auto;overflow:visible;
  transition:opacity .34s ease}}
.xv3__scene--bpo{{aspect-ratio:{r['bpo']}}}
.xv3__scene--fde{{aspect-ratio:{r['fde']}}}
.xv3__scene--sys{{aspect-ratio:{r['sys']}}}

.xv3__txt{{display:block;margin-top:10px;padding-left:2px;
  border-left:2px solid transparent;transition:border-color .24s ease,padding .24s ease}}
.xv3__no{{display:block;font-size:11px;letter-spacing:.14em;color:var(--xv-red);font-weight:700}}
.xv3__en{{display:block;margin-top:5px;font-size:11px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--xv-sub)}}
.xv3__ja{{display:block;margin-top:6px;font-size:clamp(16px,1.5vw,20px);
  font-weight:800;line-height:1.4;color:var(--xv-ink)}}
.xv3__one{{display:block;margin-top:5px;font-size:clamp(12.5px,1.05vw,13.5px);
  line-height:1.8;color:var(--xv-sub)}}

/* 中央（統合領域） */
.xv3__hub{{position:absolute;left:50%;top:58%;transform:translate(-50%,-50%);
  width:17%;text-align:center;pointer-events:none}}
.xv3__hubmark{{display:block;font-size:clamp(11px,1.18vw,15px);font-weight:900;
  letter-spacing:.13em;color:var(--xv-ink);white-space:nowrap}}
.xv3__hubnote{{display:block;margin-top:6px;font-size:10px;letter-spacing:.04em;
  color:var(--xv-sub)}}

/* 関係のラベル（PCでは線のそば、SPでは領域の間） */
.xv3__edge{{position:absolute;width:19%;transform:translate(-50%,-50%);
  text-align:center;pointer-events:none}}
.xv3__edge--bpo-fde{{left:{EDGE_POS['bpo-fde']['left']}%;top:{EDGE_POS['bpo-fde']['top']}%}}
.xv3__edge--fde-sys{{left:{EDGE_POS['fde-sys']['left']}%;top:{EDGE_POS['fde-sys']['top']}%}}
.xv3__edge--sys-bpo{{left:{EDGE_POS['sys-bpo']['left']}%;top:{EDGE_POS['sys-bpo']['top']}%}}
.xv3__stepwrap{{display:none}}
.xv3__edgetxt{{display:block}}
.xv3__edgelabel{{display:block;font-size:clamp(11.5px,1vw,13px);font-weight:700;
  color:var(--xv-ink);letter-spacing:.02em}}
.xv3__edgenote{{display:block;margin-top:4px;font-size:10.5px;line-height:1.6;
  color:var(--xv-sub)}}

/* ---------- 線と信号 ---------- */
.xv3 .xv-line{{transition:stroke .26s ease,stroke-width .26s ease}}
.xv3 .xv-sig{{opacity:0}}
.xv3 .xv-port{{transition:r .26s ease}}
.xv3 .xv-pulse{{opacity:0}}

/* ---------- 説明パネル ---------- */
.xv3__panel{{margin:clamp(22px,2.6vw,34px) 0 0;
  border-top:1px solid var(--xv-line);padding-top:clamp(18px,2vw,24px);
  display:grid;gap:18px}}
.xv3.is-js .xv3__panel{{display:block;min-height:132px}}
.xv3.is-js .xv3__desc{{display:none}}
.xv3.is-js .xv3__desc.is-on{{display:block;animation:xv-fade .3s ease both}}
.xv3__descttl{{display:block;font-size:clamp(15px,1.3vw,17px);font-weight:800;color:var(--xv-ink)}}
.xv3__descno{{display:inline-block;margin-right:9px;font-size:11px;letter-spacing:.14em;
  color:var(--xv-red);font-weight:700;vertical-align:1px}}
.xv3__desctxt{{margin:9px 0 0;max-width:720px;font-size:clamp(13.5px,1.15vw,15px);
  line-height:2;color:var(--xv-ink)}}
.xv3__with{{margin:9px 0 0;font-size:12.5px;line-height:1.9;color:var(--xv-sub)}}
.xv3__withlabel{{display:inline-block;margin-right:10px;padding:1px 8px;
  border:1px solid var(--xv-line);border-radius:2px;font-size:10.5px;letter-spacing:.06em}}
.xv3__go{{margin:12px 0 0}}
.xv3__link{{margin:clamp(14px,1.8vw,20px) 0 0}}

/* ---------- 停止ボタン ---------- */
.xv3__ctl{{margin:16px 0 0}}
.xv3__toggle{{display:none;align-items:center;gap:8px;padding:7px 14px;
  border:1px solid var(--xv-line);border-radius:999px;background:#fff;cursor:pointer;
  font-size:11.5px;letter-spacing:.04em;color:var(--xv-sub)}}
.xv3.is-js .xv3__toggle{{display:inline-flex}}
.xv3__toggle:hover{{border-color:var(--xv-edge);color:var(--xv-ink)}}
.xv3__toggleicon{{font-size:10px;line-height:1}}

/* ---------- 強調（ホバー・フォーカス・選択） ---------- */
.xv3__node:focus-visible{{outline:2px solid var(--xv-red);outline-offset:6px;border-radius:3px}}
.xv3__node:hover .xv3__txt,
.xv3__node:focus-visible .xv3__txt,
.xv3[data-sel="bpo"] .xv3__node--bpo .xv3__txt,
.xv3[data-sel="fde"] .xv3__node--fde .xv3__txt,
.xv3[data-sel="sys"] .xv3__node--sys .xv3__txt{{border-left-color:var(--xv-red);padding-left:12px}}

{_hot_css()}

/* ---------- 出現演出（JSがあるときだけ） ---------- */
.xv3.is-js.is-pre .xv3__head,
.xv3.is-js.is-pre .xv3__node,
.xv3.is-js.is-pre .xv3__hub,
.xv3.is-js.is-pre .xv3__edge,
.xv3.is-js.is-pre .xv3__panel{{opacity:0}}
.xv3.is-js.is-pre .xv-line{{stroke-dasharray:1 1;stroke-dashoffset:1}}
.xv3.is-in .xv3__head{{animation:xv-up .5s ease .00s both}}
.xv3.is-in .xv3__node--bpo{{animation:xv-up .5s ease .14s both}}
.xv3.is-in .xv3__node--fde{{animation:xv-up .5s ease .24s both}}
.xv3.is-in .xv3__node--sys{{animation:xv-up .5s ease .32s both}}
.xv3.is-in .xv3__hub{{animation:xv-pop .5s ease .62s both}}
.xv3.is-in .xv3__edge--bpo-fde{{animation:xv-fade .4s ease .80s both}}
.xv3.is-in .xv3__edge--fde-sys{{animation:xv-fade .4s ease .88s both}}
.xv3.is-in .xv3__edge--sys-bpo{{animation:xv-fade .4s ease .96s both}}
.xv3.is-in .xv3__panel{{animation:xv-fade .4s ease 1.00s both}}
.xv3.is-in .xv-line{{stroke-dasharray:1 1;animation:xv-draw .66s ease both}}
.xv3.is-in .xv-line--bpo-hub{{animation-delay:.40s}}
.xv3.is-in .xv-line--fde-hub{{animation-delay:.48s}}
.xv3.is-in .xv-line--sys-hub{{animation-delay:.56s}}
.xv3.is-in .xv-line--bpo-fde{{animation-delay:.62s}}
.xv3.is-in .xv-line--fde-sys{{animation-delay:.70s}}
.xv3.is-in .xv-line--sys-bpo{{animation-delay:.78s}}

/* ---------- 動き（.is-run のときだけ） ---------- */
.xv3.is-run .xv-sig{{opacity:1;animation:xv-run 4.2s linear infinite}}
.xv3.is-run .xv-sig--rev{{animation-name:xv-run-rev}}
.xv3.is-run .xv-sig--bpo-hub{{animation-duration:3.6s;animation-delay:.0s}}
.xv3.is-run .xv-sig--fde-hub{{animation-duration:4.4s;animation-delay:1.1s}}
.xv3.is-run .xv-sig--sys-hub{{animation-duration:3.9s;animation-delay:2.0s}}
.xv3.is-run .xv-sig--bpo-fde{{animation-duration:5.4s;animation-delay:.4s}}
.xv3.is-run .xv-sig--fde-sys{{animation-duration:5.4s;animation-delay:2.2s}}
.xv3.is-run .xv-sig--sys-bpo{{animation-duration:5.4s;animation-delay:4.0s}}
.xv3.is-run .xv-pulse-0{{animation:xv-ripple 3.6s ease-out .9s infinite}}
.xv3.is-run .xv-pulse-1{{animation:xv-ripple 3.6s ease-out 2.7s infinite}}

/* 図解の中の動き */
.xv3.is-run .xv-pkg{{animation:xv-pkg 8.4s linear infinite}}
.xv3.is-run .xv-pkg-1{{animation-delay:-1.7s}}
.xv3.is-run .xv-pkg-2{{animation-delay:-3.4s}}
.xv3.is-run .xv-pkg-3{{animation-delay:-5.1s}}
.xv3.is-run .xv-pkg-4{{animation-delay:-6.8s}}
.xv3.is-run .xv3__scene--fde .xv-pkg{{animation-name:xv-pkg-fde;animation-duration:6.4s}}
.xv3.is-run .xv3__scene--bpo .xv-agv-0{{animation:xv-agv-bpo0 9.5s linear infinite}}
.xv3.is-run .xv3__scene--bpo .xv-agv-1{{animation:xv-agv-bpo1 11s linear 2.4s infinite}}
.xv3.is-run .xv3__scene--fde .xv-agv-0{{animation:xv-agv-fde 10s linear infinite}}
.xv3.is-run .xv-bpo-sort{{animation:xv-blink 3.2s ease-in-out infinite}}
.xv3.is-run .xv-bpo-sort-1{{animation-delay:1.6s}}
.xv3.is-run .xv-led{{animation:xv-blink 2.6s ease-in-out infinite}}
.xv3.is-run .xv-led-3{{animation-delay:1.3s}}
.xv3.is-run .xv-tablet{{animation:xv-tablet 3.4s steps(1,end) infinite}}
.xv3.is-run .xv-wire-in{{stroke-dasharray:.14 .86;animation:xv-flow 2.8s linear infinite}}
.xv3.is-run .xv-wire-out{{stroke-dasharray:.14 .86;animation:xv-flow 2.8s linear 1.4s infinite}}
.xv3.is-run .xv-wire-node{{animation:xv-blink 2.8s ease-in-out 1.2s infinite}}
.xv3.is-run .xv-bar{{animation:xv-bar 4.6s ease-in-out infinite}}
.xv3.is-run .xv-bar-1{{animation-delay:.9s}}
.xv3.is-run .xv-bar-2{{animation-delay:1.8s}}
.xv3.is-run .xv-bar-3{{animation-delay:2.7s}}
.xv3.is-run .xv-trend{{stroke-dasharray:1 1;animation:xv-draw 2.6s ease-in-out infinite alternate}}
{map_css}

/* 出現が終わったら animation を外す。
   fill-mode に頼ったままだと、再描画のたびに遅延中の状態（非表示）へ戻ることがある。 */
.xv3.is-done .xv3__head,.xv3.is-done .xv3__node,.xv3.is-done .xv3__edge,
.xv3.is-done .xv3__panel{{animation:none;opacity:1}}
.xv3.is-done .xv3__hub{{animation:none;opacity:1;transform:translate(-50%,-50%)}}
.xv3.is-done .xv-line{{animation:none;stroke-dasharray:none;stroke-dashoffset:0}}

/* 完成状態（静止しても設計図として成立させる） */
.xv3 .xv-bar{{transform-box:fill-box;transform-origin:left center}}
.xv3 .xv-wire-in,.xv3 .xv-wire-out,.xv3 .xv-trend{{stroke-dashoffset:0}}
.xv3 .xv-tablet{{opacity:.5}}

/* ---------- 停止・reduced motion ---------- */
.xv3.is-static *,.xv3.is-static *::before,.xv3.is-static *::after{{
  animation:none!important;transition:none!important}}
.xv3.is-static .xv-line{{stroke-dasharray:none;stroke-dashoffset:0}}
.xv3.is-static .xv-sig{{opacity:0}}
.xv3.is-static .xv-pkg,.xv3.is-static .xv-agv{{transform:none}}
.xv3.is-static .xv-wire-in,.xv3.is-static .xv-wire-out{{stroke-dasharray:none;stroke-dashoffset:0}}
.xv3.is-static .xv-trend{{stroke-dasharray:none;stroke-dashoffset:0}}
.xv3.is-static .xv-bar{{transform:scaleX(.72)}}
.xv3.is-static .xv3__head,.xv3.is-static .xv3__node,.xv3.is-static .xv3__hub,
.xv3.is-static .xv3__edge,.xv3.is-static .xv3__panel{{opacity:1}}

@media (prefers-reduced-motion:reduce){{
  .xv3 *,.xv3 *::before,.xv3 *::after{{animation:none!important;transition:none!important}}
  .xv3 .xv-line{{stroke-dasharray:none;stroke-dashoffset:0}}
  .xv3 .xv-sig{{opacity:0}}
  .xv3 .xv-bar{{transform:scaleX(.72)}}
  .xv3__head,.xv3__node,.xv3__hub,.xv3__edge,.xv3__panel{{opacity:1!important}}
}}

/* ---------- keyframes ---------- */
@keyframes xv-up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes xv-pop{{from{{opacity:0;transform:translate(-50%,-50%) scale(.9)}}
  to{{opacity:1;transform:translate(-50%,-50%) scale(1)}}}}
@keyframes xv-fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes xv-draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes xv-run{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}
@keyframes xv-run-rev{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:100}}}}
@keyframes xv-ripple{{0%{{opacity:.55;transform:scale(1)}}
  70%{{opacity:0;transform:scale(2.05)}}100%{{opacity:0;transform:scale(2.05)}}}}
@keyframes xv-flow{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes xv-blink{{0%,100%{{opacity:.3}}50%{{opacity:1}}}}
@keyframes xv-tablet{{0%{{opacity:.28}}33%{{opacity:.62}}66%{{opacity:.42}}100%{{opacity:.28}}}}
@keyframes xv-bar{{0%,100%{{transform:scaleX(.5)}}50%{{transform:scaleX(.95)}}}}
@keyframes xv-map{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
@keyframes xv-pkg{{from{{transform:translate(0,0)}}to{{transform:translate(90.07px,52px)}}}}
@keyframes xv-pkg-fde{{from{{transform:translate(0,0)}}to{{transform:translate(46.77px,27px)}}}}
@keyframes xv-agv-bpo0{{from{{transform:translate(0,0)}}to{{transform:translate(-72.75px,42px)}}}}
@keyframes xv-agv-bpo1{{from{{transform:translate(0,0)}}to{{transform:translate(-79.67px,-46px)}}}}
@keyframes xv-agv-fde{{from{{transform:translate(0,0)}}to{{transform:translate(76.21px,44px)}}}}

/* ============================================================
   スマートフォン：PCの図を縮めず、縦の流れに組み直す
   BPO → 現場課題・知見 → FDE → 技術要件へ → システム → 現場で使い、改善する
   ============================================================ */
@media (max-width:860px){{
  .xv3__lead{{font-size:13.5px;line-height:1.95}}
  .xv3__stage{{aspect-ratio:auto;margin-top:22px;display:block}}
  .xv3__wires{{display:none}}
  .xv3__node{{position:static;width:100%;display:block;
    border:1px solid var(--xv-line);border-radius:3px;padding:14px 14px 16px;
    background:#fff;transition:border-color .22s ease}}
  .xv3__node+.xv3__node{{margin-top:0}}
  .xv3__scene{{width:100%;max-width:none}}
  .xv3__txt{{margin-top:8px;border-left:0;padding-left:0}}
  .xv3__node:hover .xv3__txt,.xv3__node:focus-visible .xv3__txt,
  .xv3[data-sel="bpo"] .xv3__node--bpo .xv3__txt,
  .xv3[data-sel="fde"] .xv3__node--fde .xv3__txt,
  .xv3[data-sel="sys"] .xv3__node--sys .xv3__txt{{padding-left:0}}
  .xv3[data-sel="bpo"] .xv3__node--bpo,
  .xv3[data-sel="fde"] .xv3__node--fde,
  .xv3[data-sel="sys"] .xv3__node--sys{{border-color:var(--xv-red)}}
  .xv3__ja{{font-size:17px}}
  .xv3__one{{font-size:12.5px}}

  .xv3__edge{{position:static;width:auto;transform:none;display:flex;align-items:center;
    gap:12px;padding:10px 2px;text-align:left}}
  .xv3__stepwrap{{display:block;flex:0 0 auto}}
  .xv3__stepart{{display:block;width:24px;height:56px}}
  .xv3__stepart--loop{{width:68px;height:46px}}
  .xv3__edgelabel{{font-size:12.5px}}
  .xv3__edgenote{{font-size:11px}}

  .xv3__hub,.xv3.is-done .xv3__hub{{position:static;transform:none;width:auto;margin:4px 0 0;
    padding:16px 14px;border:1px dashed var(--xv-line);border-radius:3px;text-align:center}}
  .xv3__edge--loop{{padding-bottom:0}}
  .xv3__edge--loop .xv3__stepwrap{{margin-left:auto;order:2}}
  .xv3__edge--loop .xv3__edgetxt{{order:1}}
  .xv3__hubmark{{font-size:14px}}
  .xv3.is-in .xv3__hub{{animation-name:xv-fade}}
  .xv3.is-js.is-pre .xv3__hub{{opacity:0}}
  .xv3__panel{{margin-top:22px}}
  .xv3.is-js .xv3__panel{{min-height:170px}}
}}
"""


def _hot_css():
    """選択中・ホバー中の領域を強調する。
       他の領域は図版だけトーンを落とし、見出しは読める濃さのまま残す。"""
    rel = {'bpo': ['bpo-hub', 'bpo-fde', 'sys-bpo'],
           'fde': ['fde-hub', 'bpo-fde', 'fde-sys'],
           'sys': ['sys-hub', 'fde-sys', 'sys-bpo']}
    out = []
    for k, links in rel.items():
        # 強調はホバー／フォーカスのときだけ。選択中かどうかで常時赤くはしない。
        # 何も操作していない状態でも3領域が同じ濃さで読めるようにするため。
        hot = (f'.xv3__stage:has(.xv3__node--{k}:hover),'
               f'.xv3__stage:has(.xv3__node--{k}:focus-visible)')
        out.append(','.join(f'{h} .xv-line--{l}'
                            for h in hot.split(',') for l in links)
                   + '{stroke:var(--xv-red);stroke-width:1.8}')
        out.append(','.join(f'{h} .xv-sig--{l}'
                            for h in hot.split(',') for l in links)
                   + '{stroke-width:3.4;stroke-dasharray:9 91}')
        others = [o for o in ('bpo', 'fde', 'sys') if o != k]
        out.append(','.join(f'{h} .xv3__node--{o} .xv3__scene'
                            for h in hot.split(',') for o in others)
                   + '{opacity:.42}')
        out.append(','.join(f'{h} .xv3__node--{o} .xv3__txt'
                            for h in hot.split(',') for o in others)
                   + '{opacity:.78}')
        out.append(','.join(f'{h} .xv-port--{k}' for h in hot.split(','))
                   + '{r:7}')
    return '\n'.join(out)


# ------------------------------------------------------------------ JS
JS = """/* ============================================================
   ===== PAL CROSSOVER v3 =====
   #crossover の図解を操作できるようにする。
   JavaScript が無い／失敗しても、CSSだけで完成した図解と3領域の説明が読める。
   ここで足すのは「出現演出・動き・選択の切り替え・停止」だけ。
   ============================================================ */
(function () {
  'use strict';
  var root = document.querySelector('.xv3');
  if (!root) return;

  var KEYS = ['bpo', 'fde', 'sys'];
  var nodes = [].slice.call(root.querySelectorAll('.xv3__node'));
  var descs = [].slice.call(root.querySelectorAll('.xv3__desc'));
  var toggle = root.querySelector('.xv3__toggle');
  var reduce = false;
  try {
    reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  } catch (e) { reduce = false; }

  root.classList.add('is-js');

  /* ---------- 選択（クリック・タップ・キーボード） ---------- */
  function select(k) {
    if (KEYS.indexOf(k) < 0) return;
    root.setAttribute('data-sel', k);
    nodes.forEach(function (n) {
      n.setAttribute('aria-pressed', String(n.getAttribute('data-k') === k));
    });
    descs.forEach(function (d) {
      d.classList.toggle('is-on', d.getAttribute('data-k') === k);
    });
  }
  nodes.forEach(function (n) {
    n.addEventListener('click', function () { select(n.getAttribute('data-k')); });
  });
  select(root.getAttribute('data-sel') || 'bpo');

  /* ---------- 出現演出 ---------- */
  //  ・既定は「見える」。ここで隠すのは is-pre が付いている間だけ。
  //  ・IntersectionObserver が使えない／callback が来ない環境でも、
  //    スクロール監視と 2.5 秒の保険で必ず表示する。
  var shown = false, started = false, io = null;

  function show(run) {
    shown = true;
    root.classList.remove('is-pre');
    root.classList.add('is-in');
    if (run && !reduce && !started) {
      started = true;
      root.classList.add('is-run');   // 画面に入ってから動かす
    }
    setTimeout(function () { root.classList.add('is-done'); }, 1700);
  }
  function near() {
    var b = root.getBoundingClientRect();
    return b.top < window.innerHeight * 0.88 && b.bottom > 0;
  }
  function off() {
    window.removeEventListener('scroll', check);
    window.removeEventListener('resize', check);
    if (io) { try { io.disconnect(); } catch (e) {} io = null; }
  }
  function check() { if (near()) { show(true); off(); } }

  if (!reduce) {
    root.classList.add('is-pre');
    try {
      io = new IntersectionObserver(function (es) {
        for (var i2 = 0; i2 < es.length; i2++) {
          if (es[i2].isIntersecting) { show(true); off(); return; }
        }
      }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
      io.observe(root);
    } catch (e) { io = null; }
    window.addEventListener('scroll', check, { passive: true });
    window.addEventListener('resize', check, { passive: true });
    check();
    setTimeout(function () { if (!shown) show(false); }, 2500);
  } else {
    show(false);
  }

  /* ---------- 停止・再生 ---------- */
  if (toggle) {
    var label = toggle.querySelector('.xv3__togglelabel');
    var icon = toggle.querySelector('.xv3__toggleicon');
    var setLabel = function (stopped) {
      if (label) label.textContent = stopped ? 'アニメーションを再生' : 'アニメーションを停止';
      if (icon) icon.textContent = stopped ? '\\u25B6' : '\\u2161';
      toggle.setAttribute('aria-pressed', String(stopped));
    };
    setLabel(reduce);
    if (reduce) root.classList.add('is-static');
    toggle.addEventListener('click', function () {
      var stopped = root.classList.toggle('is-static');
      if (!stopped) { root.classList.add('is-in'); root.classList.add('is-run'); }
      setLabel(stopped);
    });
  }
})();
"""


# ------------------------------------------------------------------ 組み立て
def build():
    scenes, ratios, maps = {}, {}, []
    for k in ('bpo', 'fde', 'sys'):
        svg, extra, ratio = scene(k)
        scenes[k] = svg
        ratios[k] = ratio
        maps += extra
    return html_block(scenes), css(_map_css(maps), ratios), JS


def splice(html, block):
    """旧 XNET v2 ブロック（または既存の CROSSOVER v3 ブロック）を差し替える。"""
    if START in html:
        i = html.index(START)
        j = html.index(END) + len(END)
        return html[:i] + block + html[j:]
    i = html.index(OLD_START)
    j = html.index(OLD_END) + len(OLD_END)
    return html[:i] + block + html[j:]


def ensure_assets(html):
    """CSS / JS の読み込みを1回だけ入れる。"""
    css_tag = f'<link rel="stylesheet" href="assets/css/pal-crossover.css?v={VER}">'
    js_tag = f'<script src="assets/js/pal-crossover.js?v={VER}" defer></script>'
    # 改行ごと取り除く。残すと --apply のたびに空行が1行ずつ増えていく。
    html = re.sub(r'<link rel="stylesheet" href="assets/css/pal-crossover\.css[^>]*>\n?', '', html)
    html = re.sub(r'<script src="assets/js/pal-crossover\.js[^>]*></script>\n?', '', html)
    html = re.sub(r'(href="assets/css/pal-home-fv\.css[^>]*>)\n+', r'\1\n', html)
    anchor = re.search(r'<link rel="stylesheet" href="assets/css/pal-home-fv\.css[^>]*>', html)
    html = html[:anchor.end()] + '\n' + css_tag + html[anchor.end():]
    anchor = re.search(r'<script src="assets/js/pal-home-fv\.js[^>]*></script>', html)
    html = html[:anchor.end()] + '\n' + js_tag + html[anchor.end():]
    return html


def main():
    block, css_text, js_text = build()
    # ===== XV-SVG-MIN v1 START =====
    # バイト数の整理のみ。構成・図の中身・動きは変えない。
    # クラス名は残す（CSSアニメーションが xv3-* を指している）。
    # fill="none" の root 集約はしない：このセクションは <svg> が複数あり、
    # 1つの root にまとめられないため。
    block = svg_min.minify(block, keep_class=True, hoist_fill_none=False)
    # ===== XV-SVG-MIN v1 END =====
    html = open(SRC_HTML, encoding='utf-8').read()
    new = ensure_assets(splice(html, block))

    cur_css = open(CSS_PATH, encoding='utf-8').read() if os.path.exists(CSS_PATH) else ''
    cur_js = open(JS_PATH, encoding='utf-8').read() if os.path.exists(JS_PATH) else ''
    same = (new == html and css_text == cur_css and js_text == cur_js)

    print(f'  HTML : {len(block):,} bytes（セクション）')
    print(f'  CSS  : {len(css_text):,} bytes')
    print(f'  JS   : {len(js_text):,} bytes')

    if '--apply' in sys.argv:
        open(SRC_HTML, 'w', encoding='utf-8').write(new)
        open(CSS_PATH, 'w', encoding='utf-8').write(css_text)
        open(JS_PATH, 'w', encoding='utf-8').write(js_text)
        print('  → 反映しました。tools/build_home.py で home.html を作り直してください。')
        return 0
    print('  現在の正本と ' + ('一致' if same else '不一致'))
    return 0 if same else 1


if __name__ == '__main__':
    sys.exit(main())
