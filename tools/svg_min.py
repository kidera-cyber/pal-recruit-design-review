# -*- coding: utf-8 -*-
"""
生成したSVGをバイト単位で整理する。絵そのものは一切簡略化しない。

やること（見た目が変わらない範囲だけ）
  ・属性を持たない <g> とその </g> を外す … 入れ子の目印にすぎないため
  ・座標の桁を小数第1位まで …………………… 1単位≒3pxなので 0.05単位＝0.16px
  ・タグ間の余分な空白を詰める
  ・いちばん多い fill="none" を root にまとめる（塗りのある要素は自分で持っている）

やらないこと
  ・形・線・階層・色・線の太さの変更
  ・要素の削除や統合（＝図版の簡略化）

keep_class=True のときは class 属性を残す。
FV の設計図はCSSアニメーションが palfv-* のクラス名を指しているため、
クラスを落とすと動きが止まる。CAREER INDEX の図版は外部ファイルの <img> で
読むのでページのCSSが届かず、クラスは落としてよい。

<animate*> を直接ぶら下げている属性なしの <g> は外さない。
<animateMotion> は「親要素」を動かすため、親を外すと動く対象が変わってしまう。
"""
import re

__all__ = ['minify', 'strip_class', 'round1']

_ANIM = re.compile(r'<animate')


def strip_class(svg):
    return re.sub(r'\s*class="[^"]*"', '', svg)


def round1(m):
    v = round(float(m.group()), 1)
    t = f'{v:.1f}'.rstrip('0').rstrip('.')
    return t if t not in ('', '-', '-0') else '0'


# 座標以外の数値は丸めない。ここを丸めると絵が壊れる：
#   stroke-width …… 太さの階層（.3/.4/.62/.95/1.3）が潰れる
#   stroke-dasharray / stroke-dashoffset / pathLength
#              …… pathLength="1" を基準にした比率。0.04 を 0 にすると線が消える
#   opacity 系 … 0.04 のような薄さが 0 になる
#   SMIL の時間・比率（dur / begin / values / keyTimes / keyPoints / rotate）
_KEEP = re.compile(
    r'((?:stroke-width|stroke-dasharray|stroke-dashoffset|pathLength|opacity'
    r'|fill-opacity|stroke-opacity|stroke-miterlimit|dur|begin|end|values'
    r'|keyTimes|keyPoints|rotate|offset)="[^"]*")')


def _round_coords(svg):
    parts = _KEEP.split(svg)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r'-?\d+\.\d+', round1, parts[i])
    return ''.join(parts)


def _drop_plain_g(svg):
    """属性のない <g>…</g> を外す。ただし <animate*> を含むものは残す。"""
    out = []            # 出力先のスタック。先頭が現在の書き込み先
    frames = []         # 属性なし <g> の枠（バッファと「animateを含むか」）
    depth = []          # 開いている <g> の種類（True=属性あり）
    buf = out

    for tok in re.split(r'(<[^>]*>)', svg):
        if not tok:
            continue
        if tok.startswith('<g>'):
            depth.append(False)
            f = {'buf': [], 'anim': False}
            frames.append(f)
            buf = f['buf']
            continue
        if tok.startswith('<g '):
            depth.append(True)
            buf.append(tok)
            continue
        if tok.startswith('</g>'):
            if depth and not depth.pop():
                f = frames.pop()
                buf = frames[-1]['buf'] if frames else out
                if f['anim']:
                    buf.append('<g>')
                    buf.extend(f['buf'])
                    buf.append('</g>')
                else:
                    buf.extend(f['buf'])
                continue
            buf.append(tok)
            continue
        if _ANIM.match(tok):
            for f in frames:
                f['anim'] = True
        buf.append(tok)

    while frames:                      # 閉じ忘れがあっても中身は落とさない
        f = frames.pop()
        (frames[-1]['buf'] if frames else out).extend(f['buf'])
    return ''.join(out)


def minify(svg, *, keep_class=False, hoist_fill_none=True):
    if not keep_class:
        svg = strip_class(svg)
    svg = _drop_plain_g(svg)
    svg = _round_coords(svg)
    svg = re.sub(r'>\s+<', '><', svg)
    if hoist_fill_none and ' fill="none"' in svg:
        svg = svg.replace(' fill="none"', '')
        svg = re.sub(r'<svg\b', '<svg fill="none"', svg, count=1)
    return svg
