# -*- coding: utf-8 -*-
"""
===== CROSSOVER v3：接続ラインと中央の統合領域 =====

PC用：3領域のアンカーを結ぶ接続ライン（スポーク3本＋外周3本）と、中央のリング。
      viewBox は 1200x900、preserveAspectRatio="none"。
      ステージ側で aspect-ratio:1200/900 を固定しているため歪まず、
      viewBox 座標 = ステージの % になる（HTMLテキストの配置と一致させるため）。

SP用：縦につながる小さなコネクタ（矢印＋走る信号）と、最後の戻り（フィードバック）。
      PCの図をそのまま縮めず、縦の流れとして組み直す。

線は2重に引く。
  ・下の線（xv-line）   … 設計図としての線。初回に描かれ、以後は消えない。
  ::・上の線（xv-sig）  … 短い赤の破線が走るだけの線。止めると見えなくなる。
"""
import math

VB_W, VB_H = 1200, 900
HUB = (600.0, 522.0)
HUB_R = (46, 78, 106)

C_LINE = '#B5BCC4'
C_LINE_STRONG = '#7C858F'
RED = '#E60012'

# 各領域のアンカー（viewBox 座標）
A = {
    # 図版の実測位置（ステージ 1200x900 換算）に合わせた接続点
    'bpo': {'spoke': (520.0, 346.0), 'left': (360.0, 330.0), 'right': (862.0, 262.0)},
    'fde': {'spoke': (290.0, 566.0), 'top': (150.0, 496.0), 'right': (300.0, 742.0)},
    'sys': {'spoke': (892.0, 560.0), 'top': (900.0, 462.0), 'left': (880.0, 716.0)},
}


def _trim(p, q, r):
    """p から q へ向かう線分を、q を中心とする半径 r の円で止める。"""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy) or 1.0
    return (q[0] - dx / d * r, q[1] - dy / d * r)


def _spoke(src):
    """領域 → 中央。わずかに反らせて、ただの三角形に見えないようにする。"""
    p = A[src]['spoke']
    q = _trim(p, HUB, HUB_R[2])
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    nx, ny = -(q[1] - p[1]), (q[0] - p[0])
    d = math.hypot(nx, ny) or 1.0
    bow = 26.0
    return f'M{p[0]:.1f} {p[1]:.1f}Q{mx+nx/d*bow:.1f} {my+ny/d*bow:.1f} {q[0]:.1f} {q[1]:.1f}'


RIM = {
    'bpo-fde': 'M360 330C272 356 170 402 150 496',
    'fde-sys': 'M300 742C420 856 760 862 880 716',
    'sys-bpo': 'M900 462C1016 418 1026 292 862 262',
}

LINKS = [
    # id,                path,                 信号の向き（1=順方向 / -1=逆方向）
    ('bpo-hub', _spoke('bpo'), 1),
    ('fde-hub', _spoke('fde'), -1),
    ('sys-hub', _spoke('sys'), 1),
    ('bpo-fde', RIM['bpo-fde'], 1),
    ('fde-sys', RIM['fde-sys'], 1),
    ('sys-bpo', RIM['sys-bpo'], 1),
]


def wires_svg():
    o = [f'<svg class="xv3__wires" viewBox="0 0 {VB_W} {VB_H}" preserveAspectRatio="none" '
         f'aria-hidden="true" focusable="false">']
    o.append('<g class="xv3-wires__base">')
    for lid, d, _ in LINKS:
        strong = lid.endswith('hub')
        o.append(f'<path class="xv-line xv-line--{lid}" d="{d}" fill="none" '
                 f'stroke="{C_LINE_STRONG if strong else C_LINE}" '
                 f'stroke-width="{1.9 if strong else 1.5}" stroke-linecap="round" pathLength="1"/>')
    o.append('</g>')

    # 接続ポイント（領域側の端点）
    for lid, d, _ in LINKS:
        if not lid.endswith('hub'):
            continue
        p = A[lid.split('-')[0]]['spoke']
        o.append(f'<circle class="xv-port xv-port--{lid.split("-")[0]}" '
                 f'cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="4.6" fill="#FFFFFF" '
                 f'stroke="{RED}" stroke-width="1.6"/>')

    # 中央：同心リング（波紋は control 側で opacity/scale のみ動かす）
    cx, cy = HUB
    o.append(f'<g class="xv3-hubart" transform="translate({cx} {cy})">')
    for i, r in enumerate(HUB_R):
        o.append(f'<circle class="xv-ring xv-ring-{i}" r="{r}" fill="none" '
                 f'stroke="{C_LINE if i else C_LINE_STRONG}" stroke-width="{1.2 if i==0 else .8}"/>')
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        r0, r1 = HUB_R[2] - 6, HUB_R[2] + 7
        o.append(f'<path d="M{math.cos(a)*r0:.1f} {math.sin(a)*r0:.1f}'
                 f'L{math.cos(a)*r1:.1f} {math.sin(a)*r1:.1f}" stroke="{C_LINE_STRONG}" '
                 f'stroke-width="1.3" fill="none"/>')
    o.append(f'<circle r="2.4" fill="{RED}" class="xv-hubdot"/>')
    o.append(f'<circle class="xv-pulse xv-pulse-0" r="{HUB_R[0]}" fill="none" '
             f'stroke="{RED}" stroke-width=".9" opacity="0"/>')
    o.append(f'<circle class="xv-pulse xv-pulse-1" r="{HUB_R[0]}" fill="none" '
             f'stroke="{RED}" stroke-width=".7" opacity="0"/>')
    o.append('</g>')

    # 信号（赤の短い破線が線の上を走る）
    o.append('<g class="xv3-wires__sig">')
    for lid, d, way in LINKS:
        o.append(f'<path class="xv-sig xv-sig--{lid} xv-sig--{"fwd" if way>0 else "rev"}" '
                 f'd="{d}" fill="none" stroke="{RED}" stroke-width="2.2" stroke-linecap="round" '
                 f'pathLength="100" stroke-dasharray="5 95"/>')
    o.append('</g>')
    o.append('</svg>')
    return ''.join(o)


# ------------------------------------------------------------------ SP
def step_svg(last=False):
    """SPで領域と領域の間に入る縦のコネクタ。最後の1本は現場へ戻る流れ。"""
    if not last:
        return ('<svg class="xv3__stepart" viewBox="0 0 24 56" aria-hidden="true" focusable="false">'
                '<path class="xv-line xv-line--sp" d="M12 2V46" fill="none" stroke="#D1D5DB" '
                'stroke-width="1.4" pathLength="1"/>'
                '<path class="xv-sig xv-sig--sp xv-sig--fwd" d="M12 2V46" fill="none" '
                f'stroke="{RED}" stroke-width="2.6" stroke-linecap="round" pathLength="100" '
                'stroke-dasharray="12 88"/>'
                '<path d="M7.5 41.5 12 47l4.5-5.5" fill="none" stroke="#A8B1BA" stroke-width="1.3" '
                'stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return ('<svg class="xv3__stepart xv3__stepart--loop" viewBox="0 0 96 64" '
            'aria-hidden="true" focusable="false">'
            '<path class="xv-line xv-line--sp" d="M84 2v24a14 14 0 0 1-14 14H26A14 14 0 0 0 12 54v6" '
            'fill="none" stroke="#D1D5DB" stroke-width="1.4" pathLength="1"/>'
            '<path class="xv-sig xv-sig--sp xv-sig--fwd" '
            'd="M84 2v24a14 14 0 0 1-14 14H26A14 14 0 0 0 12 54v6" fill="none" '
            f'stroke="{RED}" stroke-width="2.6" stroke-linecap="round" pathLength="100" '
            'stroke-dasharray="10 90"/>'
            '<path d="M7.5 55 12 61l4.5-6" fill="none" stroke="#A8B1BA" stroke-width="1.3" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>')
