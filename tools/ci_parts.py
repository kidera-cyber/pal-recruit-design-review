# -*- coding: utf-8 -*-
"""
===== CAREER INDEX：9職種の図版で使う部品 v2 =====

FV／CROSSOVER と同じ 30 度アイソメトリック投影・同じ線の階層で描く。
物流設備は fv_parts / fv_people をそのまま使い、ここには
「9職種を描き分けるために足りないもの」だけを置く。

  ・什器（机・棚・間仕切り・カウンター・据置端末）
  ・ボードと画面、そして その中身（平面図・工程表・ワイヤー・組織図・配置表…）
  ・衛生現場の機材（食品製造ライン・排水溝・高圧洗浄機・用具掛け）
  ・設計図の作法（注目円と引出線、関係をあらわす線）

画面の中身は必ず「その職種が実際に見ているもの」にする。
9職種で同じグラフを出さないこと。
"""
from fv_iso import (iso, poly, line, path3, box, wirebox, plate, grid_floor, hbeam,
                    C_STRUCT, C_EDGE, C_INNER, C_HELP, C_FILL, C_FILL2, RED,
                    W_STRUCT, W_EDGE, W_INNER, W_HELP, W_HAIR)


# ============================================================ 建屋・区画
def backwall(x, y, W, H, *, kind='office', ribs=7):
    """奥の壁。職種ごとに表情を変える。
       plant … 柱型とブレース（倉庫・工場）／ clean … 目地パネルと上部のガラス
       office … 幅木と見切り、天井の見切り縁
       壁に情報面を貼れるので、どの職種も「掲示板が林立する絵」にならずに済む。"""
    o = ['<g>']
    o.append(poly([(x, y, 0), (x + W, y, 0), (x + W, y, H), (x, y, H)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
    o.append(line((x, y, 2.4), (x + W, y, 2.4), C_INNER, W_HAIR))
    if kind == 'plant':
        n = max(2, int(round(W / 42)))
        for i in range(n + 1):
            px = min(max(x + W * i / n, x + 2.2), x + W - 2.2)
            o.append(box(px - 2.2, y, 0, 4.4, 3.4, H, stroke=C_STRUCT, w=W_EDGE,
                         top=C_FILL, left=C_FILL2))
        o.append(box(x, y, H, W, 3.4, 3.0, stroke=C_STRUCT, w=W_EDGE,
                     top=C_FILL, left=C_FILL2))
        for i in range(n):
            a2 = x + W * i / n + 3.0
            b2 = x + W * (i + 1) / n - 3.0
            o.append(line((a2, y, H - 3.4), (b2, y, H * .46), C_HELP, W_HAIR))
            o.append(line((b2, y, H - 3.4), (a2, y, H * .46), C_HELP, W_HAIR))
    elif kind == 'clean':
        for i in range(1, ribs + 1):
            px = x + W * i / (ribs + 1)
            o.append(line((px, y, 2.4), (px, y, H * .62), C_HELP, W_HAIR))
        o.append(line((x, y, H * .62), (x + W, y, H * .62), C_EDGE, W_INNER))
        o.append(line((x, y, H * .88), (x + W, y, H * .88), C_EDGE, W_INNER))
        for i in range(1, 7):
            px = x + W * i / 7
            o.append(line((px, y, H * .62), (px, y, H * .88), C_INNER, W_HAIR))
        o.append(box(x, y, H, W, 2.6, 2.4, stroke=C_STRUCT, w=W_EDGE,
                     top=C_FILL, left=C_FILL2))
    else:
        for i in range(1, ribs + 1):
            px = x + W * i / (ribs + 1)
            o.append(line((px, y, 2.4), (px, y, H - 2.6), C_HELP, W_HAIR))
        o.append(line((x, y, H - 2.6), (x + W, y, H - 2.6), C_INNER, W_HAIR))
        o.append(box(x, y, H, W, 2.2, 2.0, stroke=C_EDGE, w=W_INNER,
                     top=C_FILL, left=C_FILL2))
    o.append('</g>')
    return ''.join(o)


def sidewall(x, y, L, H, *, kind='office', ribs=5):
    """左手の壁（y 方向）。奥の壁と組んで部屋の入隅をつくり、絵の左上を埋める。"""
    o = ['<g>']
    o.append(poly([(x, y, 0), (x, y + L, 0), (x, y + L, H), (x, y, H)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
    o.append(line((x, y, 2.4), (x, y + L, 2.4), C_INNER, W_HAIR))
    if kind == 'plant':
        n = max(1, int(round(L / 42)))
        for i in range(n + 1):
            py = min(max(y + L * i / n, y + 2.2), y + L - 2.2)
            o.append(box(x, py - 2.2, 0, 3.4, 4.4, H, stroke=C_STRUCT, w=W_EDGE,
                         top=C_FILL, left=C_FILL2))
        o.append(box(x, y, H, 3.4, L, 3.0, stroke=C_STRUCT, w=W_EDGE,
                     top=C_FILL, left=C_FILL2))
        for i in range(n):
            a2 = y + L * i / n + 3.0
            b2 = y + L * (i + 1) / n - 3.0
            o.append(line((x, a2, H - 3.4), (x, b2, H * .46), C_HELP, W_HAIR))
            o.append(line((x, b2, H - 3.4), (x, a2, H * .46), C_HELP, W_HAIR))
    elif kind == 'clean':
        for i in range(1, ribs + 1):
            py = y + L * i / (ribs + 1)
            o.append(line((x, py, 2.4), (x, py, H * .62), C_HELP, W_HAIR))
        o.append(line((x, y, H * .62), (x, y + L, H * .62), C_EDGE, W_INNER))
        o.append(line((x, y, H * .88), (x, y + L, H * .88), C_EDGE, W_INNER))
        for i in range(1, 5):
            py = y + L * i / 5
            o.append(line((x, py, H * .62), (x, py, H * .88), C_INNER, W_HAIR))
        o.append(box(x, y, H, 2.6, L, 2.4, stroke=C_STRUCT, w=W_EDGE,
                     top=C_FILL, left=C_FILL2))
    else:
        for i in range(1, ribs + 1):
            py = y + L * i / (ribs + 1)
            o.append(line((x, py, 2.4), (x, py, H - 2.6), C_HELP, W_HAIR))
        o.append(line((x, y, H - 2.6), (x, y + L, H - 2.6), C_INNER, W_HAIR))
        o.append(box(x, y, H, 2.2, L, 2.0, stroke=C_EDGE, w=W_INNER,
                     top=C_FILL, left=C_FILL2))
    o.append('</g>')
    return ''.join(o)


def window(x, y, L, *, z=12, h=14, panes=3):
    """左手の壁にあける窓（y 方向）。外光が入る面として、壁の単調さを切る。"""
    o = ['<g>']
    o.append(poly([(x, y, z), (x, y + L, z), (x, y + L, z + h), (x, y, z + h)],
                  fill=C_FILL2, stroke=C_STRUCT, w=W_INNER))
    for i in range(1, panes):
        py = y + L * i / panes
        o.append(line((x, py, z), (x, py, z + h), C_EDGE, W_HAIR))
    o.append(line((x, y, z + h * .5), (x, y + L, z + h * .5), C_HELP, W_HAIR))
    o.append(line((x, y, z - 1.0), (x, y + L, z - 1.0), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def wall_panel(x, y, z, w, h, content=None, *, head=True):
    """壁に貼った情報面（掲示・ディスプレイ）。支柱を立てない。"""
    yy = y + .8
    return panel(x, yy, z, w, h, head=head,
                 inner=content(x, yy, z, w, h) if content else '')


def board(x, y, z, w, h, content=None, *, span=None, sh=None):
    """自立のボード（現場に置く運用ボード）。支柱つき。"""
    sh = z if sh is None else sh
    return (panel(x, y, z, w, h, inner=content(x, y, z, w, h) if content else '')
            + stand(x + w / 2, y, sh, span=span or max(10, w * .64)))


def partition(x, y, length, *, axis='x', h=16, t=1.6, glass=False):
    """間仕切り（衛生区画の壁・面談ブースのパネル）。"""
    dx, dy = (length, t) if axis == 'x' else (t, length)
    o = ['<g>']
    o.append(box(x, y, 0, dx, dy, h, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    n = max(2, int(length / 18))
    for i in range(1, n):
        u = length * i / n
        a = (x + u, y + dy, 0) if axis == 'x' else (x + dx, y + u, 0)
        b = (x + u, y + dy, h) if axis == 'x' else (x + dx, y + u, h)
        o.append(line(a, b, C_INNER, W_HAIR))
    if glass:                                 # 上半分をガラスにする
        a = (x, y + dy, h * .55) if axis == 'x' else (x + dx, y, h * .55)
        b = (x + length, y + dy, h * .55) if axis == 'x' else (x + dx, y + length, h * .55)
        o.append(line(a, b, C_EDGE, W_INNER))
    o.append('</g>')
    return ''.join(o)


def strip_curtain(x, y, w, *, z=26, strips=9):
    """ストリップカーテン（衛生区画の出入口）。"""
    o = ['<g>']
    o.append(line((x, y, z), (x + w, y, z), C_STRUCT, W_EDGE))
    for i in range(strips + 1):
        u = x + w * i / strips
        o.append(line((u, y, z), (u, y, 2.0), C_INNER, W_HAIR))
    o.append(line((x, y, 2.0), (x + w, y, 2.0), C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def drain(x, y, length, *, axis='x', w=4.0):
    """床の排水溝（グレーチング）。食品の衛生現場であることを示す。"""
    dx, dy = (length, w) if axis == 'x' else (w, length)
    o = ['<g>']
    o.append(plate(x, y, .15, dx, dy, fill=C_FILL2, stroke=C_EDGE, w=W_INNER))
    n = int(length / 3.2)
    for i in range(1, n):
        u = length * i / n
        a = (x + u, y, .2) if axis == 'x' else (x, y + u, .2)
        b = (x + u, y + dy, .2) if axis == 'x' else (x + dx, y + u, .2)
        o.append(line(a, b, C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


# ============================================================ 什器
def table(x, y, w=34, d=18, h=12, *, legs=True, skirt=False):
    """打ち合わせ・作業用のテーブル。"""
    o = ['<g>']
    o.append(plate(x, y, h, w, d, fill=C_FILL, stroke=C_STRUCT, w=W_EDGE))
    o.append(line((x, y + d, h - .8), (x + w, y + d, h - .8), C_INNER, W_HAIR))
    if skirt:
        o.append(poly([(x + 2, y + d, h - 1.2), (x + w - 2, y + d, h - 1.2),
                       (x + w - 2, y + d, h - 5.4), (x + 2, y + d, h - 5.4)],
                      fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    if legs:
        for (lx, ly) in ((x + 1.8, y + 1.8), (x + w - 1.8, y + 1.8),
                         (x + 1.8, y + d - 1.8), (x + w - 1.8, y + d - 1.8)):
            o.append(line((lx, ly, 0), (lx, ly, h), C_EDGE, W_INNER))
            o.append(line((lx - 1.4, ly, 0), (lx + 1.4, ly, 0), C_EDGE, W_HAIR))
        o.append(line((x + 1.8, y + d - 1.8, 3.2), (x + w - 1.8, y + d - 1.8, 3.2), C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def desk(x, y, *, w=38, d=18, h=12, screens=(), kb=True, pen=False, mh=13):
    """作業デスク。奥側にモニタを並べ、画面の中身まで描く。
       screens は「中身を描く関数」の並び（c_* を渡す）。空なら素の画面。"""
    o = ['<g>']
    o.append(table(x, y, w, d, h, legs=True))
    n = max(1, len(screens)) if screens else 1
    mw = (w - 6) / n
    for i in range(n):
        mx = x + 3 + i * mw
        o.append(line((mx + mw / 2 - 1, y + 2.4, h), (mx + mw / 2 - 1, y + 2.4, h + 2), C_EDGE, W_HAIR))
        o.append(plate(mx + mw / 2 - 3.4, y + 1.4, h + .1, 6.8, 3.4,
                       fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
        o.append(screen(mx, y + 2.4, h + 2, mw - 2.6, mh,
                        inner=screens[i](mx, y + 2.4, h + 2, mw - 2.6, mh) if screens else ''))
    if kb:
        o.append(plate(x + w * .28, y + d - 7.2, h + .4, w * .40, 4.6,
                       fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
        for k in range(1, 4):
            o.append(line((x + w * .28, y + d - 7.2 + 4.6 * k / 4, h + .5),
                          (x + w * .28 + w * .40, y + d - 7.2 + 4.6 * k / 4, h + .5), C_HELP, W_HAIR))
        p = iso(x + w * .76, y + d - 5.0, h + .6)
        o.append(f'<ellipse cx="{p[0]:.2f}" cy="{p[1]:.2f}" rx="1.9" ry="1.2" '
                 f'fill="{C_FILL}" stroke="{C_EDGE}" stroke-width="{W_HAIR}"/>')
    if pen:                                   # ペンタブレット
        o.append(plate(x + w * .06, y + d - 8.0, h + .4, 10, 7,
                       fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
        o.append(line((x + w * .06 + 1.4, y + d - 7.0, h + .5),
                      (x + w * .06 + 8.6, y + d - 2.4, h + .5), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def cabinet(x, y, *, w=14, d=9, h=22, shelves=3, doors=False):
    """書類棚・資材棚。"""
    o = ['<g>']
    o.append(box(x, y, 1.2, w, d, h, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    for s in (x + 1.0, x + w - 1.0):
        o.append(line((s, y + d - .6, 0), (s, y + d - .6, 1.2), C_EDGE, W_HAIR))
    for k in range(1, shelves + 1):
        zz = 1.2 + h * k / (shelves + 1)
        o.append(line((x, y + d, zz), (x + w, y + d, zz), C_INNER, W_HAIR))
    if doors:
        o.append(line((x + w / 2, y + d, 1.2), (x + w / 2, y + d, 1.2 + h), C_INNER, W_HAIR))
        for s in (x + w / 2 - 1.6, x + w / 2 + 1.6):
            o.append(line((s, y + d, 1.2 + h * .52), (s, y + d, 1.2 + h * .62), C_EDGE, W_HAIR))
    else:                                     # ファイルの背
        for k in range(shelves):
            z0 = 1.2 + h * (k + .12) / (shelves + 1)
            for i in range(6):
                u = x + 1.6 + i * (w - 3.2) / 6
                o.append(line((u, y + d, z0), (u, y + d, z0 + h / (shelves + 1) * .74),
                              C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def counter(x, y, *, w=28, d=10, h=14):
    """受付・社内対応のカウンター。"""
    o = ['<g>']
    o.append(box(x, y, 0, w, d, h - 1.4, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    o.append(plate(x - 1.4, y - 1.4, h - 1.4, w + 2.8, d + 2.8,
                   fill=C_FILL, stroke=C_STRUCT, w=W_EDGE))
    for i in range(1, 4):
        o.append(line((x + w * i / 4, y + d, 0), (x + w * i / 4, y + d, h - 1.4), C_INNER, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def kiosk(x, y, *, h=17, w=9, inner=None, label=True):
    """据置の端末（現場モニタ・打刻機）。支柱と、傾けた画面。"""
    o = ['<g>']
    o.append(plate(x - 3.0, y - 2.4, 0, w + 6.0, 6.0, fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
    o.append(box(x + w / 2 - 1.3, y - .6, 0, 2.6, 2.6, h, stroke=C_EDGE, w=W_INNER,
                 top=C_FILL, left=C_FILL2, inner=False))
    sh = 10.0
    o.append(screen(x, y, h, w, sh, inner=inner(x, y, h, w, sh) if inner else ''))
    if label:
        p = iso(x + w / 2, y, h - 1.6)
        o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.0" fill="none" '
                 f'stroke="{C_EDGE}" stroke-width="{W_HAIR}"/>')
    o.append('</g>')
    return ''.join(o)


def stand(x, y, h=16, *, w=3.0, span=9.0):
    """ボードの支柱。2本脚と斜めの控えで自立させる。"""
    o = ['<g>']
    for s in (-1, 1):
        px = x + s * span / 2
        o.append(box(px - w / 2, y - w / 2, 0, w, w, h, stroke=C_EDGE, w=W_INNER,
                     top=C_FILL, left=C_FILL2, inner=False))
        o.append(line((px - 3.4, y + w, 0), (px + 3.4, y + w, 0), C_EDGE, W_INNER))
        o.append(line((px, y + w / 2, h * .45), (px + s * 4.4, y + w / 2, 0), C_HELP, W_HAIR))
    o.append(line((x - span / 2, y, h), (x + span / 2, y, h), C_EDGE, W_INNER))
    o.append('</g>')
    return ''.join(o)


def laptop(x, y, z, *, w=11, d=8, open_=True):
    """ノートPC。"""
    o = ['<g>']
    o.append(plate(x, y, z, w, d, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    o.append(plate(x + 1.6, y + d * .42, z + .1, w - 3.2, d * .36,
                   fill=C_FILL, stroke=C_HELP, w=W_HAIR))
    if open_:
        o.append(poly([(x, y, z), (x + w, y, z), (x + w, y - 1.3, z + 7.6), (x, y - 1.3, z + 7.6)],
                      fill='#FFFFFF', stroke=C_EDGE, w=W_INNER))
        for k in range(3):
            zz = z + 2.1 + k * 1.8
            o.append(line((x + 1.4, y - .65, zz), (x + w - 1.4 - k * 1.7, y - .65, zz),
                          C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def worktable(x, y, *, w=26, d=14, h=12):
    """検品・梱包の作業台。天板・下段棚・端末アーム・資材受け。"""
    o = ['<g>']
    o.append(plate(x, y, h, w, d, fill=C_FILL, stroke=C_STRUCT, w=W_EDGE))
    o.append(plate(x + 1, y + 1, 4.6, w - 2, d - 2, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    for (lx, ly) in ((x + 1.6, y + 1.6), (x + w - 1.6, y + 1.6),
                     (x + 1.6, y + d - 1.6), (x + w - 1.6, y + d - 1.6)):
        o.append(line((lx, ly, 0), (lx, ly, h), C_EDGE, W_INNER))
    # 端末アーム
    o.append(line((x + w - 4, y + 2.4, h), (x + w - 4, y + 2.4, h + 9), C_EDGE, W_INNER))
    o.append(screen(x + w - 11, y + 2.4, h + 9, 9, 6.5, inner=''))
    # 上段の資材棚
    o.append(line((x + 2.4, y + 2.0, h), (x + 2.4, y + 2.0, h + 11), C_EDGE, W_INNER))
    o.append(line((x + w * .52, y + 2.0, h), (x + w * .52, y + 2.0, h + 11), C_EDGE, W_INNER))
    o.append(plate(x + 2.4, y + 1.4, h + 11, w * .52 - 2.4, 4.2,
                   fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    o.append('</g>')
    return ''.join(o)


def pallet_stack(x, y, *, n=3, w=18, d=13):
    """出荷待ちのパレット積み。パレットの桁まで描く。"""
    o = ['<g>']
    z = 0.0
    for i in range(n):
        o.append(box(x, y, z, w, d, 2.2, stroke=C_EDGE, w=W_HAIR,
                     top=C_FILL, left=C_FILL2, inner=False))
        for k in range(1, 3):
            o.append(line((x + w * k / 3, y + d, z), (x + w * k / 3, y + d, z + 2.2),
                          C_HELP, W_HAIR))
        o.append(box(x + .8, y + .8, z + 2.2, w - 1.6, d - 1.6, 8.0,
                     stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
        o.append(line((x + .8, y + d - .8, z + 2.2 + 4.0), (x + w - .8, y + d - .8, z + 2.2 + 4.0),
                      C_HELP, W_HAIR))
        z += 10.2
    o.append('</g>')
    return ''.join(o)


def crate_stack(x, y, z, *, n=3, s=7.4, h=5.0):
    """折りコンの段積み。"""
    o = ['<g>']
    for i in range(n):
        o.append(box(x, y, z + i * h, s, s * .78, h, stroke=C_EDGE, w=W_HAIR,
                     top=C_FILL, left=C_FILL2))
        o.append(line((x, y + s * .39, z + (i + 1) * h), (x + s, y + s * .39, z + (i + 1) * h),
                      C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


# ============================================================ 衛生現場
def cleancart(x, y):
    """清掃カート（バケツ・モップ・用具差し・袋）。"""
    o = ['<g>']
    o.append(wirebox(x, y, 1.4, 13, 8, 9, stroke=C_EDGE, w=W_INNER))
    o.append(plate(x, y, 10.4, 13, 8, fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
    for s in ((x + 12.4, y + 1.0), (x + 12.4, y + 7.0)):
        o.append(line((s[0], s[1], 10.4), (s[0], s[1], 18.0), C_EDGE, W_INNER))
    o.append(line((x + 12.4, y + 1.0, 18.0), (x + 12.4, y + 7.0, 18.0), C_EDGE, W_INNER))
    o.append(line((x + 2.0, y + 2.0, 10.4), (x + 6.2, y + 1.2, 24.0), C_EDGE, W_INNER))
    o.append(poly([(x + 5.4, y + .6, 24.0), (x + 7.0, y + .6, 24.0),
                   (x + 7.0, y + 1.8, 26.6), (x + 5.4, y + 1.8, 26.6)],
                  fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    o.append(box(x + 1.4, y + 4.4, 1.4, 5.0, 3.4, 4.8, stroke=C_EDGE, w=W_HAIR,
                 top=C_FILL2, left=C_FILL2, inner=False))
    o.append(box(x + 7.6, y + 4.2, 10.4, 4.6, 3.4, 5.4, stroke=C_EDGE, w=W_HAIR,
                 top=C_FILL2, left=C_FILL, inner=False))
    for (cx, cy) in ((x + 1.4, y + 1.4), (x + 11.6, y + 1.4),
                     (x + 1.4, y + 6.6), (x + 11.6, y + 6.6)):
        o.append(line((cx, cy, 0), (cx, cy, 1.4), C_EDGE, W_HAIR))
    for (cx, cy) in ((x + 1.4, y + 7.0), (x + 11.6, y + 7.0)):
        c = iso(cx, cy, 1.0)
        o.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="1.0" fill="{C_FILL2}" '
                 f'stroke="{C_EDGE}" stroke-width="{W_HAIR}"/>')
    o.append('</g>')
    return ''.join(o)


def tool_rack(x, y, *, w=30, h=22):
    """清掃用具掛け。モップ・ブラシ・スクイジーを区分して掛ける（交差汚染を避ける運用）。"""
    o = ['<g>']
    o.append(box(x, y, h - 2.6, w, 2.6, 2.6, stroke=C_STRUCT, w=W_EDGE,
                 top=C_FILL, left=C_FILL2))
    o.append(line((x, y + 2.6, 3.0), (x + w, y + 2.6, 3.0), C_HELP, W_HAIR))
    kinds = ('mop', 'brush', 'squeegee', 'mop', 'brush')
    for i, kind in enumerate(kinds):
        u = x + w * (i + .5) / len(kinds)
        o.append(line((u, y + 2.6, h - 3.0), (u, y + 2.6, 4.4), C_EDGE, W_INNER))
        if kind == 'mop':
            o.append(poly([(u - 2.0, y + 2.6, 4.4), (u + 2.0, y + 2.6, 4.4),
                           (u + 1.4, y + 2.6, .6), (u - 1.4, y + 2.6, .6)],
                          fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
            for k in range(3):
                o.append(line((u - 1.6 + k * 1.6, y + 2.6, 4.0),
                              (u - 1.3 + k * 1.3, y + 2.6, 1.0), C_HELP, W_HAIR))
        elif kind == 'brush':
            o.append(box(u - 2.2, y + 1.0, 2.2, 4.4, 2.2, 2.4, stroke=C_EDGE, w=W_HAIR,
                         top=C_FILL, left=C_FILL2, inner=False))
            for k in range(4):
                o.append(line((u - 1.8 + k * 1.2, y + 3.2, 2.2),
                              (u - 1.8 + k * 1.2, y + 3.2, .4), C_HELP, W_HAIR))
        else:
            o.append(poly([(u - 3.0, y + 2.6, 4.4), (u + 3.0, y + 2.6, 4.4),
                           (u + 3.0, y + 2.6, 2.4), (u - 3.0, y + 2.6, 2.4)],
                          fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
        p = iso(u, y + 2.6, h - 4.4)
        o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.0" fill="none" '
                 f'stroke="{C_HELP}" stroke-width="{W_HAIR}"/>')
    o.append('</g>')
    return ''.join(o)


def wash_station(x, y, *, w=20):
    """洗浄シンクとホースリール。"""
    o = ['<g>']
    for u in (x + 1.4, x + w - 1.4):
        for v in (y + 1.2, y + 8.8):
            o.append(line((u, v, 0), (u, v, 8.0), C_EDGE, W_INNER))
    o.append(box(x, y, 8.0, w, 10, 4, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    o.append(plate(x + 1.6, y + 1.6, 12.1, w - 3.2, 6.8, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    for k in range(2):
        o.append(line((x + 1.6 + (w - 3.2) * (k + 1) / 3, y + 1.6, 12.1),
                      (x + 1.6 + (w - 3.2) * (k + 1) / 3, y + 8.4, 12.1), C_HELP, W_HAIR))
    o.append(line((x + 1.6, y + 3.0, 12.1), (x + w - 1.6, y + 3.0, 12.1), C_HELP, W_HAIR))
    # 混合栓
    o.append(line((x + w * .5, y + 2.0, 12), (x + w * .5, y + 2.0, 19), C_EDGE, W_INNER))
    o.append(line((x + w * .5, y + 2.0, 19), (x + w * .5, y + 5.0, 18.2), C_EDGE, W_INNER))
    # ホースリール
    c = iso(x + w + 5.0, y + 2.0, 20)
    o.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="4.0" fill="{C_FILL}" '
             f'stroke="{C_EDGE}" stroke-width="{W_INNER}"/>')
    o.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="1.6" fill="none" '
             f'stroke="{C_HELP}" stroke-width="{W_HAIR}"/>')
    o.append(line((x + w + 5.0, y + 2.0, 20), (x + w + 5.0, y + 2.0, 26), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def pressure_washer(x, y):
    """高圧洗浄機の本体（台車型）。"""
    o = ['<g>']
    o.append(box(x, y, 1.6, 11, 7, 9, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    o.append(line((x, y + 7, 1.6 + 5.4), (x + 11, y + 7, 1.6 + 5.4), C_INNER, W_HAIR))
    p = iso(x + 2.6, y + 7, 1.6 + 7.2)
    o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.3" fill="none" '
             f'stroke="{C_EDGE}" stroke-width="{W_HAIR}"/>')
    q = iso(x + 5.8, y + 7, 1.6 + 7.2)
    o.append(f'<circle cx="{q[0]:.2f}" cy="{q[1]:.2f}" r=".7" fill="{RED}"/>')
    # 前面のパネル（操作部）
    o.append(poly([(x + 1.4, y + 7, 1.6 + 1.2), (x + 9.6, y + 7, 1.6 + 1.2),
                   (x + 9.6, y + 7, 1.6 + 4.6), (x + 1.4, y + 7, 1.6 + 4.6)],
                  fill='#FFFFFF', stroke=C_EDGE, w=W_HAIR))
    for k in range(2):
        o.append(line((x + 2.4, y + 7, 1.6 + 2.0 + k * 1.4), (x + 7.2, y + 7, 1.6 + 2.0 + k * 1.4),
                      C_HELP, W_HAIR))
    # 押し手
    for s in (x + 1.4, x + 9.6):
        o.append(line((s, y + 1.0, 1.6), (s, y + 1.0, 14.0), C_EDGE, W_INNER))
    o.append(line((x + 1.4, y + 1.0, 14.0), (x + 9.6, y + 1.0, 14.0), C_EDGE, W_INNER))
    # 車輪
    for (cx, cy) in ((x + 1.6, y + 6.4), (x + 9.4, y + 6.4)):
        c = iso(cx, cy, 1.6)
        o.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="1.6" fill="{C_FILL2}" '
                 f'stroke="{C_EDGE}" stroke-width="{W_HAIR}"/>')
    for (cx, cy) in ((x + 1.4, y + 1.2), (x + 9.6, y + 1.2)):
        o.append(line((cx, cy, 0), (cx, cy, 1.6), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def foodline(x, y, length, *, w=14, z=13, hood=True, machine=None):
    """食品製造ライン。ステンレスの搬送面・脚・上部フード、必要なら充填／包装機。"""
    o = ['<g>']
    o.append(box(x, y, z - 4, length, 2, 4, stroke=C_EDGE, w=W_EDGE,
                 top=C_FILL, left=C_FILL2, inner=False))
    o.append(box(x, y + w - 2, z - 4, length, 2, 4, stroke=C_EDGE, w=W_EDGE,
                 top=C_FILL, left=C_FILL2, inner=False))
    o.append(plate(x, y, z, length, w, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    n = int(length / 5)
    for i in range(n + 1):
        o.append(line((x + i * 5, y + 1, z), (x + i * 5, y + w - 1, z), C_INNER, W_HAIR))
    m = max(2, int(length / 24))
    for i in range(m + 1):
        t = length * i / m
        for ly in (y + 1.4, y + w - 1.4):
            o.append(line((x + t, ly, 0), (x + t, ly, z - 4), C_EDGE, W_INNER))
            o.append(line((x + t - 1.4, ly, 0), (x + t + 1.4, ly, 0), C_EDGE, W_HAIR))
        if i < m:
            o.append(line((x + t, y + 1.4, z - 6), (x + length * (i + 1) / m, y + w - 1.4, z - 6),
                          C_HELP, W_HAIR))
    for i in range(int(length / 13)):
        tx = x + 4 + i * 13
        if machine is not None and machine - 4 < tx - x < machine + 22:
            continue
        o.append(box(tx, y + 3.0, z, 8.0, w - 6.0, 2.6, stroke=C_EDGE, w=W_HAIR,
                     top=C_FILL, left=C_FILL2, inner=False))
        o.append(line((tx, y + w / 2, z + 2.6), (tx + 8.0, y + w / 2, z + 2.6), C_HELP, W_HAIR))
    if machine is not None:
        mx = x + machine
        o.append(box(mx, y - 2, z - 4, 20, w + 4, 13, stroke=C_STRUCT, w=W_EDGE,
                     top=C_FILL, left=C_FILL2))
        o.append(poly([(mx + 3, y + w + 2, z + 1.4), (mx + 17, y + w + 2, z + 1.4),
                       (mx + 17, y + w + 2, z + 7.6), (mx + 3, y + w + 2, z + 7.6)],
                      fill='#FFFFFF', stroke=C_EDGE, w=W_INNER))
        for k in range(3):
            o.append(line((mx + 4.4, y + w + 2, z + 2.8 + k * 1.8),
                          (mx + 13 - k * 2, y + w + 2, z + 2.8 + k * 1.8), C_HELP, W_HAIR))
        p = iso(mx + 10, y + w + 2, z + 8.8)
        o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r=".75" fill="{RED}"/>')
    if hood:
        hz = z + 16
        ins = 5.0
        x0, x1 = x - 1.0, x + length + 1.0
        y0, y1 = y - 1.0, y + w + 1.0
        for i in (0, 1):
            px = x + (length - 4) * i
            for ly in (y + 1.5, y + w - 1.5):
                o.append(line((px + 2, ly, z + 2), (px + 2, ly, hz + 8), C_STRUCT, W_INNER))
        # すそ（手前側の斜面）＝フードであることが一目で分かる面
        o.append(poly([(x0, y1, hz), (x1, y1, hz),
                       (x1 - ins, y1 - ins, hz + 8), (x0 + ins, y1 - ins, hz + 8)],
                      fill=C_FILL, stroke=C_STRUCT, w=W_EDGE))
        o.append(poly([(x1, y0, hz), (x1, y1, hz),
                       (x1 - ins, y1 - ins, hz + 8), (x1 - ins, y0 + ins, hz + 8)],
                      fill=C_FILL2, stroke=C_STRUCT, w=W_EDGE))
        o.append(poly([(x0, y0, hz), (x1, y0, hz), (x1, y1, hz), (x0, y1, hz)],
                      fill='none', stroke=C_EDGE, w=W_INNER))
        o.append(poly([(x0 + ins, y0 + ins, hz + 8), (x1 - ins, y0 + ins, hz + 8),
                       (x1 - ins, y1 - ins, hz + 8), (x0 + ins, y1 - ins, hz + 8)],
                      fill='none', stroke=C_EDGE, w=W_INNER))
        for i in range(1, 5):
            u0 = x0 + (x1 - x0) * i / 5
            u1 = x0 + ins + (x1 - x0 - ins * 2) * i / 5
            o.append(line((u0, y1, hz), (u1, y1 - ins, hz + 8), C_HELP, W_HAIR))
        o.append(box(x + length * .5 - 4.5, y + w * .5 - 4.5, hz + 8, 9, 9, 8,
                     stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
        for k in range(3):
            o.append(line((x + length * .5 - 4.5, y + w * .5 + 4.5, hz + 9.4 + k * 2.0),
                          (x + length * .5 + 4.5, y + w * .5 + 4.5, hz + 9.4 + k * 2.0),
                          C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def hose(a, b, *, sag=5.0):
    """高圧洗浄のホース。たわみを持たせた曲線。"""
    pa, pb = iso(*a), iso(*b)
    mx, my = (pa[0] + pb[0]) / 2, max(pa[1], pb[1]) + sag
    return (f'<path d="M{pa[0]:.2f} {pa[1]:.2f}Q{mx:.2f} {my:.2f} {pb[0]:.2f} {pb[1]:.2f}" '
            f'fill="none" stroke="{C_EDGE}" stroke-width="{W_INNER}"/>')


def spray(a, b):
    """洗浄の噴射（短い直線を扇状に）。"""
    pa, pb = iso(*a), iso(*b)
    o = []
    for k in (-1, 0, 1):
        o.append(f'<path d="M{pa[0]:.2f} {pa[1]:.2f}L{pb[0]+k*2.6:.2f} {pb[1]+k*1.1:.2f}" '
                 f'stroke="{C_HELP}" stroke-width="{W_HAIR}" fill="none" stroke-dasharray="2 2"/>')
    return ''.join(o)


# ============================================================ 設備の制御まわり
def sorter(x, y, *, w=13, z=11):
    """仕分けの分岐ユニット。振り分けアーム・分岐ローラー・操作盤。
       赤は操作盤の表示灯だけに使う（アクセントを広げない）。"""
    o = ['<g>']
    # 機械の本体（搬送面と同じ高さに据える）
    o.append(box(x, y, z - 4, 17, 2, 4, stroke=C_EDGE, w=W_EDGE,
                 top=C_FILL, left=C_FILL2, inner=False))
    o.append(box(x, y + w - 2, z - 4, 17, 2, 4, stroke=C_EDGE, w=W_EDGE,
                 top=C_FILL, left=C_FILL2, inner=False))
    for u in (x + 1.4, x + 15.0):
        for v in (y + 1.0, y + w - 1.0):
            o.append(line((u, v, 0), (u, v, z - 3.4), C_EDGE, W_INNER))
    o.append(plate(x, y, z, 17, w, fill=C_FILL, stroke=C_EDGE, w=W_EDGE))
    for i in range(4):
        o.append(line((x + 1.5 + i * 4.4, y + 1, z), (x + 1.5 + i * 4.4, y + w - 1, z),
                      C_INNER, W_HAIR))
    o.append(path3([(x + 2.4, y + w - 2.2, z + .8), (x + 14.6, y + 2.2, z + .8)],
                   C_STRUCT, W_EDGE))
    o.append(line((x + 2.4, y + w - 2.2, z + .8), (x + 2.4, y + w - 2.2, z + 3.4),
                  C_EDGE, W_INNER))
    o.append(line((x + 14.6, y + 2.2, z + .8), (x + 14.6, y + 2.2, z + 2.6), C_EDGE, W_HAIR))
    o.append(box(x + 18.4, y + w - 5, 0, 5.4, 4.4, 17, stroke=C_EDGE, w=W_INNER,
                 top=C_FILL, left=C_FILL2))
    o.append(poly([(x + 19.2, y + w - .6, 11.4), (x + 23.0, y + w - .6, 11.4),
                   (x + 23.0, y + w - .6, 15.0), (x + 19.2, y + w - .6, 15.0)],
                  fill='#FFFFFF', stroke=C_EDGE, w=W_HAIR))
    p = iso(x + 21.1, y + w - .6, 9.4)
    o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r=".8" fill="{RED}"/>')
    o.append('</g>')
    return ''.join(o)


def control_panel(x, y, *, w=11, d=6, h=24):
    """制御盤。扉・操作画面（HMI）・表示灯・配線ダクトまで。"""
    o = ['<g>']
    o.append(box(x, y, 1.4, w, d, h, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    o.append(plate(x - .6, y - .6, 0, w + 1.2, d + 1.2, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    o.append(poly([(x + 1.6, y + d, 1.4 + h * .50), (x + w - 1.6, y + d, 1.4 + h * .50),
                   (x + w - 1.6, y + d, 1.4 + h * .82), (x + 1.6, y + d, 1.4 + h * .82)],
                  fill='#FFFFFF', stroke=C_EDGE, w=W_INNER))
    for k in range(3):
        o.append(line((x + 2.6, y + d, 1.4 + h * .56 + k * 1.8),
                      (x + w - 3.2 - k * 1.4, y + d, 1.4 + h * .56 + k * 1.8), C_HELP, W_HAIR))
    for k, col in enumerate((RED, C_EDGE, C_HELP)):
        p = iso(x + 2.4 + k * 2.6, y + d, 1.4 + h * .36)
        o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r=".85" fill="{col}"/>')
    o.append(line((x + 1.6, y + d, 1.4 + h * .18), (x + w - 1.6, y + d, 1.4 + h * .18),
                  C_INNER, W_HAIR))
    # 積層表示灯
    o.append(line((x + w * .5, y + d * .5, 1.4 + h), (x + w * .5, y + d * .5, 1.4 + h + 3.4),
                  C_EDGE, W_HAIR))
    p = iso(x + w * .5, y + d * .5, 1.4 + h + 4.4)
    o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.3" fill="{C_FILL}" '
             f'stroke="{C_EDGE}" stroke-width="{W_HAIR}"/>')
    o.append('</g>')
    return ''.join(o)


def sensor_gate(x, y, *, w=14, z=22, cam=True):
    """搬送ラインをまたぐセンサーゲート（読取り・検査）。"""
    o = ['<g>']
    for ly in (y, y + w):
        o.append(box(x - 1.2, ly - 1.2, 0, 2.4, 2.4, z, stroke=C_EDGE, w=W_INNER,
                     top=C_FILL, left=C_FILL2, inner=False))
        o.append(line((x - 3.0, ly, 0), (x + 3.0, ly, 0), C_EDGE, W_HAIR))
    o.append(box(x - 1.6, y - 1.2, z, 3.2, w + 2.4, 3.0, stroke=C_STRUCT, w=W_EDGE,
                 top=C_FILL, left=C_FILL2))
    if cam:
        o.append(box(x - 2.4, y + w * .5 - 2.0, z - 4.2, 4.8, 4.0, 4.2,
                     stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2, inner=False))
        p = iso(x - 2.4, y + w * .5, z - 2.2)
        o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.1" fill="none" '
                 f'stroke="{C_EDGE}" stroke-width="{W_HAIR}"/>')
    o.append(line((x, y + 1.0, z - 1.0), (x, y + w - 1.0, z - 1.0), RED, W_HAIR))
    o.append('</g>')
    return ''.join(o)


# ============================================================ 画面・ボード
def screen(x, y, z, w, h, *, inner='', tilt=0.0):
    """x–z 平面の画面（モニタ・端末）。枠と、渡された中身。"""
    o = ['<g>']
    o.append(poly([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_INNER))
    o.append(poly([(x + .9, y, z + .9), (x + w - .9, y, z + .9),
                   (x + w - .9, y, z + h - .9), (x + .9, y, z + h - .9)],
                  fill='none', stroke=C_HELP, w=W_HAIR))
    o.append(inner)
    o.append('</g>')
    return ''.join(o)


def panel(x, y, z, w=26, h=18, *, inner='', head=True):
    """x–z 平面の大きな板（掲示板・壁面ディスプレイ・ホワイトボード）。"""
    o = ['<g>']
    o.append(poly([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
    o.append(line((x + 1.2, y, z + 1.2), (x + w - 1.2, y, z + 1.2), C_HELP, W_HAIR))
    if head:
        o.append(line((x, y, z + h - 3.4), (x + w, y, z + h - 3.4), C_EDGE, W_INNER))
        o.append(line((x + 1.8, y, z + h - 1.8), (x + w * .42, y, z + h - 1.8), C_INNER, W_HAIR))
    o.append(inner)
    o.append('</g>')
    return ''.join(o)


# ---------------------------------------------------------- 画面の中身
def _box(x, y, z, u0, v0, u1, v1, *, fill='none', stroke=C_HELP, w=W_HAIR):
    return poly([(x + u0, y, z + v0), (x + u1, y, z + v0),
                 (x + u1, y, z + v1), (x + u0, y, z + v1)],
                fill=fill, stroke=stroke, w=w)


def _seg(x, y, z, u0, v0, u1, v1, *, stroke=C_HELP, w=W_HAIR, dash=''):
    return line((x + u0, y, z + v0), (x + u1, y, z + v1), stroke, w, dash=dash)


def _dot(x, y, z, u, v, r=.9, fill=C_EDGE):
    p = iso(x + u, y, z + v)
    return f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" fill="{fill}"/>'


def c_rows(n=5, *, head=True):
    """文章・手順書の行。"""
    def f(x, y, z, w, h):
        o = []
        top = h - (4.6 if head else 2.6)
        for k in range(n):
            v = top - k * (top - 2.2) / max(1, n)
            if v < 1.8:
                break
            o.append(_seg(x, y, z, 2.2, v, w - 2.2 - (k % 3) * (w * .14), v))
        return ''.join(o)
    return f


def c_bars(n=4, *, vals=(.52, .74, .38, .88, .62)):
    """縦棒グラフ（軸つき）。"""
    def f(x, y, z, w, h):
        o = [_seg(x, y, z, 2.6, 2.4, w - 2.4, 2.4, stroke=C_INNER, w=W_HAIR),
             _seg(x, y, z, 2.6, 2.4, 2.6, h - 4.6, stroke=C_INNER, w=W_HAIR)]
        bw = (w - 6.4) / n
        for k in range(n):
            u = 3.6 + k * bw
            v = 2.6 + (h - 8.2) * vals[k % len(vals)]
            o.append(_box(x, y, z, u, 2.5, u + bw * .62, v,
                          fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
        return ''.join(o)
    return f


def c_line(*, pts=(.10, .34, .26, .58, .48, .78, .70)):
    """折れ線（推移）。軸・目盛・点。"""
    def f(x, y, z, w, h):
        o = [_seg(x, y, z, 2.6, 2.4, w - 2.4, 2.4, stroke=C_INNER, w=W_HAIR),
             _seg(x, y, z, 2.6, 2.4, 2.6, h - 4.6, stroke=C_INNER, w=W_HAIR)]
        for k in range(1, 3):
            o.append(_seg(x, y, z, 2.6, 2.4 + (h - 8.0) * k / 3, w - 2.4, 2.4 + (h - 8.0) * k / 3,
                          dash='2 2'))
        n = len(pts)
        pp = []
        for k, t in enumerate(pts):
            u = 3.4 + (w - 7.0) * k / (n - 1)
            v = 3.0 + (h - 8.6) * t
            pp.append((x + u, y, z + v))
        o.append(path3(pp, RED, W_HAIR))
        o.append(_dot(x, y, z, 3.4 + (w - 7.0), 3.0 + (h - 8.6) * pts[-1], .9, RED))
        return ''.join(o)
    return f


def c_funnel(*, n=4):
    """ファネル（接点から商談までの絞り込み）。"""
    def f(x, y, z, w, h):
        o = []
        for k in range(n):
            t0 = 1.0 - k * .20
            t1 = 1.0 - (k + 1) * .20
            v1 = h - 4.4 - k * (h - 8.0) / n
            v0 = v1 - (h - 8.0) / n * .74
            o.append(poly([(x + w / 2 - w * .40 * t0, y, z + v1),
                           (x + w / 2 + w * .40 * t0, y, z + v1),
                           (x + w / 2 + w * .40 * t1, y, z + v0),
                           (x + w / 2 - w * .40 * t1, y, z + v0)],
                          fill=C_FILL2 if k else C_FILL, stroke=C_EDGE, w=W_HAIR))
        return ''.join(o)
    return f


def c_wire(*, cards=3):
    """Webページのワイヤーフレーム（ヘッダ・主役・カード・文章・フッタ）。"""
    def f(x, y, z, w, h):
        o = []
        o.append(_box(x, y, z, 2.4, h - 7.4, w - 2.4, h - 4.6, fill=C_FILL2, stroke=C_HELP))
        for k in range(3):
            o.append(_seg(x, y, z, w - 5.0 - k * 3.4, h - 6.0, w - 3.2 - k * 3.4, h - 6.0,
                          stroke=C_INNER))
        o.append(_box(x, y, z, 2.4, h - 17.0, w * .56, h - 8.4, fill=C_FILL, stroke=C_EDGE))
        o.append(_seg(x, y, z, 3.6, h - 11.0, w * .42, h - 11.0, stroke=C_INNER, w=W_INNER))
        o.append(_seg(x, y, z, 3.6, h - 13.2, w * .34, h - 13.2))
        o.append(_box(x, y, z, w * .60, h - 14.4, w - 2.4, h - 8.4, fill=C_FILL2, stroke=C_HELP))
        cw = (w - 5.6) / cards
        for k in range(cards):
            u = 2.4 + k * cw
            o.append(_box(x, y, z, u, 5.8, u + cw - 1.6, h - 18.4, fill=C_FILL2, stroke=C_EDGE))
            o.append(_seg(x, y, z, u + 1.2, h - 21.0, u + cw - 3.0, h - 21.0))
            o.append(_seg(x, y, z, u + 1.2, h - 23.0, u + cw - 4.6, h - 23.0))
        o.append(_box(x, y, z, 2.4, 2.2, w - 2.4, 4.6, fill=C_FILL, stroke=C_HELP))
        return ''.join(o)
    return f


def c_plan(*, route=True, dock=True):
    """物流センターの平面図（真上から）。ラック・通路・搬送経路・バース。"""
    def f(x, y, z, w, h):
        o = [_box(x, y, z, 2.6, 2.6, w - 2.6, h - 4.8, stroke=C_EDGE, w=W_HAIR)]
        rows, cols = 3, 4
        bw = (w - 9.0) / cols
        bh = (h - 15.0) / rows
        for r in range(rows):
            for c in range(cols):
                u = 4.0 + c * bw
                v = 6.2 + r * bh
                o.append(_box(x, y, z, u, v, u + bw * .78, v + bh * .58,
                              fill=C_FILL2, stroke=C_HELP))
                o.append(_seg(x, y, z, u, v + bh * .29, u + bw * .78, v + bh * .29))
        if route:
            pts = [(4.0, 4.4), (w - 4.6, 4.4), (w - 4.6, h - 7.0), (4.0, h - 7.0)]
            o.append(path3([(x + u, y, z + v) for (u, v) in pts], RED, W_HAIR, dash='2.4 1.8'))
        if dock:
            for k in range(3):
                u = 4.0 + k * (w - 9.0) / 3
                o.append(_box(x, y, z, u, 2.8, u + (w - 9.0) / 3 * .6, 4.0,
                              fill=C_FILL, stroke=C_EDGE))
        o.append(_dot(x, y, z, w - 5.6, h - 8.2, .9, RED))
        return ''.join(o)
    return f


def c_matrix(rows=5, cols=6, *, marks=((0, 1), (1, 3), (2, 0), (3, 4), (4, 2))):
    """配置表・シフト表。行＝現場、列＝枠。埋まっているマスを塗る。"""
    def f(x, y, z, w, h):
        o = []
        u0, v0 = 2.6, 2.6
        u1, v1 = w - 2.6, h - 4.8
        cw = (u1 - u0) / cols
        rh = (v1 - v0) / rows
        o.append(_box(x, y, z, u0, v0, u1, v1, stroke=C_EDGE, w=W_HAIR))
        for c in range(1, cols):
            o.append(_seg(x, y, z, u0 + c * cw, v0, u0 + c * cw, v1))
        for r in range(1, rows):
            o.append(_seg(x, y, z, u0, v0 + r * rh, u1, v0 + r * rh))
        o.append(_seg(x, y, z, u0, v1 - rh * .0 - rh, u1, v1 - rh, stroke=C_INNER, w=W_HAIR))
        for i, (r, c) in enumerate(marks):
            u = u0 + c * cw + cw * .14
            v = v0 + r * rh + rh * .2
            o.append(_box(x, y, z, u, v, u + cw * .72, v + rh * .58,
                          fill=C_FILL if i % 2 else C_FILL2,
                          stroke=RED if i == 1 else C_EDGE, w=W_HAIR))
        return ''.join(o)
    return f


def c_sched(rows=4):
    """運行・配車の予定表（時間軸に並んだ帯）。"""
    def f(x, y, z, w, h):
        o = []
        u0, u1 = 2.8, w - 2.8
        o.append(_seg(x, y, z, u0, h - 5.4, u1, h - 5.4, stroke=C_INNER, w=W_HAIR))
        for k in range(1, 5):
            o.append(_seg(x, y, z, u0 + (u1 - u0) * k / 5, 2.6, u0 + (u1 - u0) * k / 5, h - 5.4,
                          dash='1.8 1.8'))
        spans = ((.00, .46), (.22, .74), (.08, .34), (.52, .96))
        for r in range(rows):
            v = h - 8.0 - r * (h - 11.0) / rows
            a, b = spans[r % len(spans)]
            o.append(_seg(x, y, z, u0, v, u0 + 2.0, v, stroke=C_INNER, w=W_HAIR))
            o.append(_box(x, y, z, u0 + 2.6 + (u1 - u0 - 2.6) * a, v - .9,
                          u0 + 2.6 + (u1 - u0 - 2.6) * b, v + .9,
                          fill=C_FILL2, stroke=RED if r == 1 else C_EDGE, w=W_HAIR))
        return ''.join(o)
    return f


def c_tree():
    """組織図。会社の構造そのものを示す。"""
    def f(x, y, z, w, h):
        o = []
        cw, ch = w * .22, 2.8
        top = h - 7.0
        mid = top - 6.2
        low = mid - 6.2
        o.append(_box(x, y, z, w / 2 - cw / 2, top, w / 2 + cw / 2, top + ch,
                      fill=C_FILL, stroke=C_EDGE))
        o.append(_seg(x, y, z, w / 2, top, w / 2, mid + ch + 1.6, stroke=C_INNER))
        us = (w * .20, w * .50, w * .80)
        o.append(_seg(x, y, z, us[0], mid + ch + 1.6, us[2], mid + ch + 1.6, stroke=C_INNER))
        for i, u in enumerate(us):
            o.append(_seg(x, y, z, u, mid + ch, u, mid + ch + 1.6, stroke=C_INNER))
            o.append(_box(x, y, z, u - cw / 2, mid, u + cw / 2, mid + ch,
                          fill=C_FILL2, stroke=RED if i == 1 else C_EDGE))
        for u in (us[0], us[2]):
            o.append(_seg(x, y, z, u, low + ch, u, mid, stroke=C_HELP))
            o.append(_box(x, y, z, u - cw * .4, low, u + cw * .4, low + ch,
                          fill='none', stroke=C_HELP))
        return ''.join(o)
    return f


def c_notes(n=6):
    """付箋のボード（課題の洗い出し）。"""
    def f(x, y, z, w, h):
        o = []
        cols = 3
        cw = (w - 6.0) / cols
        rh = (h - 10.0) / 2
        for k in range(n):
            r, c = divmod(k, cols)
            u = 3.0 + c * cw
            v = h - 7.4 - (r + 1) * rh
            o.append(_box(x, y, z, u, v, u + cw * .80, v + rh * .70,
                          fill=C_FILL if k % 2 else C_FILL2,
                          stroke=RED if k == 2 else C_EDGE, w=W_HAIR))
            o.append(_seg(x, y, z, u + 1.0, v + rh * .46, u + cw * .64, v + rh * .46))
            o.append(_seg(x, y, z, u + 1.0, v + rh * .26, u + cw * .50, v + rh * .26))
        return ''.join(o)
    return f


def c_code():
    """開発中の画面（行番号の桁と、字下げされたコード）。"""
    def f(x, y, z, w, h):
        o = [_seg(x, y, z, 4.4, 2.6, 4.4, h - 4.8, stroke=C_HELP)]
        ind = (0, 1, 2, 2, 1, 2, 3, 1, 0)
        for k in range(min(len(ind), int((h - 8.0) / 1.9))):
            v = h - 6.4 - k * 1.9
            u0 = 5.4 + ind[k] * 1.8
            o.append(_seg(x, y, z, 2.6, v, 3.6, v))
            o.append(_seg(x, y, z, u0, v, u0 + (w - 9.0) * (.34 + .17 * ((k * 5) % 4)), v,
                          stroke=C_INNER if k % 3 else C_EDGE))
        return ''.join(o)
    return f


def c_flow(*, n=4):
    """画面遷移・処理の流れ（箱と矢印）。"""
    def f(x, y, z, w, h):
        o = []
        bw = (w - 7.0) / n
        v = h * .46
        for k in range(n):
            u = 3.4 + k * bw
            o.append(_box(x, y, z, u, v, u + bw * .66, v + 4.2,
                          fill=C_FILL2, stroke=RED if k == n - 1 else C_EDGE, w=W_HAIR))
            o.append(_seg(x, y, z, u + .9, v + 2.9, u + bw * .50, v + 2.9))
            if k:
                o.append(_seg(x, y, z, u - bw * .34, v + 2.1, u, v + 2.1, stroke=C_INNER))
        o.append(_seg(x, y, z, 3.4, h - 5.4, w * .52, h - 5.4, stroke=C_INNER, w=W_INNER))
        o.append(_seg(x, y, z, 3.4, v - 3.0, w * .70, v - 3.0))
        o.append(_seg(x, y, z, 3.4, v - 5.4, w * .46, v - 5.4))
        return ''.join(o)
    return f


# ============================================================ 図面の作法
def callout(x, y, z, *, r=7.0, to=(16, -14), lead=True):
    """注目点を丸で囲み、引出線を伸ばす。現場を観察して課題を拾う工程をあらわす。"""
    p = iso(x, y, z)
    o = [f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" fill="none" '
         f'stroke="{RED}" stroke-width="{W_HAIR}" stroke-dasharray="3 2.4"/>']
    if lead:
        import math as _m
        L = _m.hypot(*to) or 1
        sx, sy = p[0] + to[0] / L * r, p[1] + to[1] / L * r
        ex, ey = p[0] + to[0], p[1] + to[1]
        o.append(f'<path d="M{sx:.2f} {sy:.2f}L{ex:.2f} {ey:.2f}" stroke="{C_EDGE}" '
                 f'stroke-width="{W_HAIR}" fill="none"/>')
        o.append(f'<path d="M{ex:.2f} {ey:.2f}h{6 if to[0] > 0 else -6:.0f}" '
                 f'stroke="{C_EDGE}" stroke-width="{W_HAIR}" fill="none"/>')
    return ''.join(o)


def link(a, b, *, lift=10, color=C_HELP, w=.55, dash=''):
    """離れた2つのものの関係をあらわす線（設備→端末→画面 など）。"""
    pa, pb = iso(*a), iso(*b)
    mx, my = (pa[0] + pb[0]) / 2, min(pa[1], pb[1]) - lift
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="M{pa[0]:.2f} {pa[1]:.2f}Q{mx:.2f} {my:.2f} {pb[0]:.2f} {pb[1]:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}"{d}/>')


def route(pts, *, dash='6 5', color=None, z=.3):
    """床の搬送・走行ルート。"""
    return path3([(p[0], p[1], z) for p in pts], color or C_INNER, W_HELP, dash=dash)


def floor_mark(x, y, w, d):
    """床の区画表示（置場・作業エリア）。"""
    return poly([(x, y, .2), (x + w, y, .2), (x + w, y + d, .2), (x, y + d, .2)],
                fill='none', stroke=C_HELP, w=W_HELP, extra=' stroke-dasharray="5 4"')
