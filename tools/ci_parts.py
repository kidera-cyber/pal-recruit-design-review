# -*- coding: utf-8 -*-
"""
===== CAREER INDEX：9職種の図版で使う追加部品 =====

FV／CROSSOVER と同じ投影・同じ線の階層で描く。
fv_parts / fv_people に無いもの（机・ボード・清掃機材・什器）だけをここに足す。
"""
from fv_iso import (iso, poly, line, path3, box, wirebox, plate, grid_floor,
                    C_STRUCT, C_EDGE, C_INNER, C_HELP, C_FILL, C_FILL2, RED,
                    W_STRUCT, W_EDGE, W_INNER, W_HELP, W_HAIR)


def table(x, y, w=34, d=18, h=12, *, legs=True):
    """打ち合わせ・作業用のテーブル。"""
    o = ['<g>']
    o.append(plate(x, y, h, w, d, fill=C_FILL, stroke=C_STRUCT, w=W_EDGE))
    if legs:
        for (lx, ly) in ((x + 1.6, y + 1.6), (x + w - 1.6, y + 1.6),
                         (x + 1.6, y + d - 1.6), (x + w - 1.6, y + d - 1.6)):
            o.append(line((lx, ly, 0), (lx, ly, h), C_EDGE, W_INNER))
    o.append('</g>')
    return ''.join(o)


def panel(x, y, z, w=26, h=18, *, rows=0, bars=0, trend=False, wire=False, cls=''):
    """x–z 平面の板（ボード・大型モニタ・掲示板）。中身も世界座標で描く。"""
    o = [f'<g class="{cls}">' if cls else '<g>']
    o.append(poly([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
    o.append(line((x + 1.4, y, z + h - 2.6), (x + w - 1.4, y, z + h - 2.6), C_INNER, W_HAIR))
    for k in range(rows):                       # 文字行の見立て
        zz = z + h - 5.0 - k * 2.4
        if zz < z + 1.5:
            break
        o.append(line((x + 2.2, y, zz), (x + w - 2.2 - (k % 3) * 3.0, y, zz), C_HELP, W_HAIR))
    for k in range(bars):                       # 稼働バー
        zz = z + h - 5.0 - k * 3.0
        if zz < z + 2.0:
            break
        o.append(line((x + 2.4, y, zz), (x + w - 2.4, y, zz), C_HELP, W_INNER))
        o.append(line((x + 2.4, y, zz), (x + 2.4 + (w - 4.8) * (0.42 + .14 * k), y, zz),
                      C_EDGE, W_INNER))
    if trend:
        o.append(path3([(x + 2.6, y, z + 3.0), (x + w * .3, y, z + 5.4),
                        (x + w * .52, y, z + 4.2), (x + w * .74, y, z + 7.0),
                        (x + w - 2.6, y, z + 6.2)], RED, W_HAIR))
    if wire:                                    # Webページのワイヤーフレーム
        o.append(line((x + 2.2, y, z + h - 5.4), (x + w - 2.2, y, z + h - 5.4), C_INNER, W_HAIR))
        for k in range(3):
            bx = x + 2.6 + k * (w - 5.2) / 3
            o.append(poly([(bx, y, z + 3.2), (bx + (w - 7.0) / 3, y, z + 3.2),
                           (bx + (w - 7.0) / 3, y, z + h - 7.4), (bx, y, z + h - 7.4)],
                          fill=C_FILL2, stroke=C_HELP, w=W_HAIR))
    o.append('</g>')
    return ''.join(o)


def stand(x, y, h=14, *, w=3.2):
    """ボードの支柱と台座。"""
    o = ['<g>']
    o.append(box(x, y, 0, w, w, h, stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
    o.append(line((x - 3.4, y + w / 2, 0), (x + w + 3.4, y + w / 2, 0), C_EDGE, W_INNER))
    o.append('</g>')
    return ''.join(o)


def laptop(x, y, z, *, w=11, d=8, cls=''):
    """ノートPC（天板を起こした状態）。"""
    o = [f'<g class="{cls}">' if cls else '<g>']
    o.append(plate(x, y, z, w, d, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    o.append(poly([(x, y, z), (x + w, y, z), (x + w, y - 1.2, z + 7.4), (x, y - 1.2, z + 7.4)],
                  fill='#FFFFFF', stroke=C_EDGE, w=W_INNER))
    for k in range(3):
        zz = z + 2.0 + k * 1.7
        o.append(line((x + 1.4, y - .6, zz), (x + w - 1.4 - k * 1.6, y - .6, zz), C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def cabinet(x, y, *, w=14, d=9, h=22, shelves=3):
    """書類棚・資材棚。"""
    o = ['<g>']
    o.append(box(x, y, 0, w, d, h, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    for k in range(1, shelves + 1):
        zz = h * k / (shelves + 1)
        o.append(line((x, y + d, zz), (x + w, y + d, zz), C_INNER, W_HAIR))
    for k in range(shelves):
        zz = h * (k + .5) / (shelves + 1)
        o.append(line((x + 1.6, y + d, zz), (x + w * .6, y + d, zz), C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def cleancart(x, y, *, cls=''):
    """清掃カート（バケツ・モップ・用具差し）。"""
    o = [f'<g class="{cls}">' if cls else '<g>']
    o.append(wirebox(x, y, 1.4, 13, 8, 9, stroke=C_EDGE, w=W_INNER))
    o.append(plate(x, y, 10.4, 13, 8, fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
    # ハンドル
    o.append(line((x + 12.4, y + 1.0, 10.4), (x + 12.4, y + 1.0, 18.0), C_EDGE, W_INNER))
    o.append(line((x + 12.4, y + 7.0, 10.4), (x + 12.4, y + 7.0, 18.0), C_EDGE, W_INNER))
    o.append(line((x + 12.4, y + 1.0, 18.0), (x + 12.4, y + 7.0, 18.0), C_EDGE, W_INNER))
    # モップ（斜めに立てかける）
    o.append(line((x + 2.0, y + 2.0, 10.4), (x + 6.2, y + 1.2, 24.0), C_EDGE, W_INNER))
    o.append(poly([(x + 5.4, y + .6, 24.0), (x + 7.0, y + .6, 24.0),
                   (x + 7.0, y + 1.8, 26.4), (x + 5.4, y + 1.8, 26.4)],
                  fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    # バケツ
    o.append(box(x + 1.4, y + 4.4, 1.4, 5.0, 3.4, 4.6, stroke=C_EDGE, w=W_HAIR,
                 top=C_FILL2, left=C_FILL2))
    # キャスタ
    for (cx, cy) in ((x + 1.4, y + 1.4), (x + 11.6, y + 1.4), (x + 1.4, y + 6.6), (x + 11.6, y + 6.6)):
        o.append(line((cx, cy, 0), (cx, cy, 1.4), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def foodline(x, y, length, *, w=14, z=13, hood=True):
    """食品製造ライン。ステンレスの搬送面と、上部のフード（衛生区画）。"""
    o = ['<g>']
    o.append(box(x, y, z - 4, length, 2, 4, stroke=C_EDGE, w=W_EDGE,
                 top=C_FILL, left=C_FILL2, inner=False))
    o.append(box(x, y + w - 2, z - 4, length, 2, 4, stroke=C_EDGE, w=W_EDGE,
                 top=C_FILL, left=C_FILL2, inner=False))
    o.append(plate(x, y, z, length, w, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    n = int(length / 5)
    for i in range(n + 1):
        o.append(line((x + i * 5, y + 1, z), (x + i * 5, y + w - 1, z), C_INNER, W_HAIR))
    for i in range(max(2, int(length / 26)) + 1):
        t = length * i / max(2, int(length / 26))
        for ly in (y + 1.4, y + w - 1.4):
            o.append(line((x + t, ly, 0), (x + t, ly, z - 4), C_EDGE, W_INNER))
    if hood:
        hz = z + 20
        for i in (0, 1):
            px = x + (length - 4) * i
            o.append(line((px + 2, y + 1.5, z + 2), (px + 2, y + 1.5, hz), C_STRUCT, W_INNER))
            o.append(line((px + 2, y + w - 1.5, z + 2), (px + 2, y + w - 1.5, hz), C_STRUCT, W_INNER))
        o.append(poly([(x, y, hz), (x + length, y, hz), (x + length, y + w, hz), (x, y + w, hz)],
                      fill='none', stroke=C_STRUCT, w=W_EDGE))
        for i in range(1, 4):
            o.append(line((x + length * i / 4, y, hz), (x + length * i / 4, y + w, hz),
                          C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def hose(a, b, *, sag=5.0, cls=''):
    """高圧洗浄のホース。たわみを持たせた曲線で描く。"""
    pa, pb = iso(*a), iso(*b)
    mx, my = (pa[0] + pb[0]) / 2, max(pa[1], pb[1]) + sag
    c = f' class="{cls}"' if cls else ''
    return (f'<path d="M{pa[0]:.2f} {pa[1]:.2f}Q{mx:.2f} {my:.2f} {pb[0]:.2f} {pb[1]:.2f}" '
            f'fill="none" stroke="{C_EDGE}" stroke-width="{W_INNER}"{c}/>')


def route(pts, *, dash='6 5', cls='', color=None):
    """床の搬送・走行ルート。"""
    return path3([(p[0], p[1], .3) for p in pts], color or C_INNER, W_HELP, dash=dash, cls=cls)
