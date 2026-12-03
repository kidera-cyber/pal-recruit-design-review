# -*- coding: utf-8 -*-
"""===== PAL FV 背景：物流設備の部品 =====
各部品は実物の構造（柱・梁・フレーム・ローラー・車輪・センサー）まで描く。
四角形を並べただけにならないよう、内部構造線を必ず入れる。
世界座標 1 単位 = 0.1 m。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fv_iso import *


# ------------------------------------------------------------------ 建屋
def warehouse_frame(x, y, W, D, H, *, bay=40, cutaway=True, tone='normal'):
    """物流センターの鉄骨。屋根の一部を取り払ったカットアウェイ表現。
       柱・梁・ブレース・屋根トラス・折板屋根の一部を描く。

       ===== FRAME-TONE v1 =====
       tone='quiet' のとき、線を1段ずつ細く／薄くする。
       要素は1つも減らさない（骨組みの本数・形はそのまま）。
       屋根トラスと妻梁が床の設備より強い線で描かれていたため、
       手前で動いている AGV・ソーター・人が構造材に埋もれていた。
       主役は床の上の現場なので、構造は背景側へ1段下げる。
       柱と床スラブは建屋の輪郭を決めるので強いまま残す。
    """
    q = (tone == 'quiet')
    o = ['<g>']
    # --- 床スラブ ---
    o.append(plate(x, y, 0, W, D, fill='#FDFDFE', stroke=C_STRUCT, w=W_STRUCT))
    o.append(grid_floor(x, y, W, D, step=bay / 2))

    # --- 柱（通り芯ごと）---
    cols = []
    gx = x
    while gx <= x + W + .01:
        for gy in (y, y + D):
            cols.append((gx, gy))
        gx += bay
    for (cx, cy) in cols:
        o.append(hbeam(cx, cy, 0, H, 'z', flange=4.5))

    # --- 桁行方向の梁（両側の通り）---
    for gy in (y, y + D):
        o.append(hbeam(x, gy, H, W, 'x', h=7, flange=5,
                       stroke=C_EDGE if q else C_STRUCT, w=W_EDGE if q else W_STRUCT))
        # 中間の繋ぎ梁
        o.append(hbeam(x, gy, H * 0.62, W, 'x', h=4, flange=3.4,
                       stroke=C_INNER if q else C_STRUCT, w=W_INNER if q else W_STRUCT))

    # --- 妻側の梁とブレース ---
    gx = x
    while gx <= x + W + .01:
        o.append(hbeam(gx, y, H, D, 'y', h=6, flange=4.4,
                       stroke=C_INNER if q else C_STRUCT, w=W_INNER if q else W_STRUCT))
        gx += bay
    # 鉛直ブレース（×）：構造物らしさの要
    gx = x
    while gx + bay <= x + W + .01:
        for gy in (y, y + D):
            o.append(line((gx, gy, 0), (gx + bay, gy, H),
                          C_HELP if q else C_INNER, W_HAIR if q else W_INNER))
            o.append(line((gx + bay, gy, 0), (gx, gy, H),
                          C_HELP if q else C_INNER, W_HAIR if q else W_INNER))
        gx += bay

    # --- 屋根トラス（カットアウェイ：手前2スパンは骨組みだけ）---
    gx = x
    span = 0
    while gx <= x + W + .01:
        apex = H + D * 0.10
        _tc, _tw = (C_INNER, W_HAIR) if q else (C_STRUCT, W_EDGE)
        o.append(line((gx, y, H), (gx, y + D / 2, apex), _tc, _tw))
        o.append(line((gx, y + D / 2, apex), (gx, y + D, H), _tc, _tw))
        # ウェブ材（ジグザグ）
        n = 5
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            yy0 = y + D * t0 / 2 * 2 * .5
            yy1 = y + D * t1 / 2 * 2 * .5
            z0 = H + (apex - H) * (t0)
            z1 = H + (apex - H) * (t1)
            o.append(line((gx, yy0, H), (gx, yy1, z1), C_HELP, W_HAIR))
            o.append(line((gx, y + D - (yy0 - y), H), (gx, y + D - (yy1 - y), z1), C_HELP, W_HAIR))
        gx += bay
        span += 1

    # --- 母屋（屋根面の線）と折板屋根（奥側だけ張る＝カットアウェイ）---
    if cutaway:
        # 手前（x が大きい側＝視点に近い）の屋根を取り払い、内部を見せる。
        keep = x + W * 0.44          # ここより奥だけ屋根あり
        apex = H + D * 0.10
        _rc, _rw = (C_EDGE, W_HAIR) if q else (C_STRUCT, W_EDGE)
        o.append(poly([(x, y, H), (keep, y, H), (keep, y + D / 2, apex), (x, y + D / 2, apex)],
                      fill='none', stroke=_rc, w=_rw))
        o.append(poly([(x, y + D, H), (keep, y + D, H), (keep, y + D / 2, apex), (x, y + D / 2, apex)],
                      fill='none', stroke=_rc, w=_rw))
        # 折板のリブ
        t = 0.0
        while t <= 1.001:
            yy = y + D / 2 * t
            zz = H + (apex - H) * t
            o.append(line((x, yy, zz), (keep, yy, zz), C_HELP if q else C_INNER, W_HAIR))
            o.append(line((x, y + D - (yy - y), zz), (keep, y + D - (yy - y), zz),
                          C_HELP if q else C_INNER, W_HAIR))
            t += 1 / 7
        # 切断線（ジグザグの破断線＝図面の作法）
        o.append(path3([(keep, y, H), (keep, y + D / 2, apex), (keep, y + D, H)],
                       C_EDGE if q else C_STRUCT, W_INNER if q else W_EDGE, dash='7 3 2 3'))
        # 外壁（奥側だけ張る）
        o.append(poly([(x, y, 0), (keep, y, 0), (keep, y, H), (x, y, H)],
                      fill='none', stroke=C_EDGE if q else C_STRUCT, w=W_INNER if q else W_EDGE))
        for i in range(1, 6):
            px = x + (keep - x) * i / 6
            o.append(line((px, y, 0), (px, y, H), C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)


# ------------------------------------------------------------------ ラック
def rack(x, y, *, bays=3, levels=4, bw=26, depth=11, lh=16, pallets=True, cls=''):
    """パレットラック。支柱・水平ビーム・筋かい・パレット・ケースまで描く。"""
    o = ['<g>']
    H = levels * lh
    # 支柱（前後2列）
    for i in range(bays + 1):
        px = x + i * bw
        for py in (y, y + depth):
            o.append(box(px - 1, py - 1, 0, 2, 2, H, stroke=C_EDGE, w=W_EDGE,
                         top=C_FILL, left=C_FILL2, inner=False))
        # 筋かい（側面の×）
        for lv in range(levels):
            z0, z1 = lv * lh, (lv + 1) * lh
            o.append(line((px, y, z0), (px, y + depth, z1), C_INNER, W_HAIR))
            o.append(line((px, y + depth, z0), (px, y, z1), C_INNER, W_HAIR))
    # 水平ビーム
    for lv in range(1, levels + 1):
        z = lv * lh
        for py in (y, y + depth):
            o.append(box(x, py - 1, z - 2, bays * bw, 2, 2.6, stroke=C_EDGE, w=W_EDGE,
                         top=C_FILL, left=C_FILL2, inner=False))
    # パレットと荷物
    if pallets:
        for i in range(bays):
            for lv in range(levels):
                if (i + lv) % 3 == 2:      # 全部は埋めない
                    continue
                px = x + i * bw + 3
                z = lv * lh + 0.6
                o.append(box(px, y + 1, z, bw - 6, depth - 2, 2,
                             stroke=C_EDGE, w=W_HAIR, top=C_FILL, left=C_FILL2, inner=False))
                for k in range(2):
                    o.append(box(px + 1 + k * (bw - 8) / 2, y + 1.6, z + 2,
                                 (bw - 9) / 2, depth - 3.2, lh - 7,
                                 stroke=C_EDGE, w=W_HAIR, top=C_FILL2, left=C_FILL))
    o.append('</g>')
    return ''.join(o)


# ------------------------------------------------------------------ コンベヤ
def conveyor(x, y, length, *, axis='x', w=14, z=11, rollers=True, legs=True, cls=''):
    """ローラーコンベヤ。側フレーム・脚・ローラー1本ずつを描く。"""
    o = ['<g>']
    if axis == 'x':
        dx, dy = length, w
    else:
        dx, dy = w, length
    # 側フレーム（2枚）
    o.append(box(x, y, z - 3, dx if axis == 'x' else 2, 2 if axis == 'x' else dy, 3,
                 stroke=C_EDGE, w=W_EDGE, top=C_FILL, left=C_FILL2, inner=False))
    if axis == 'x':
        o.append(box(x, y + w - 2, z - 3, dx, 2, 3, stroke=C_EDGE, w=W_EDGE,
                     top=C_FILL, left=C_FILL2, inner=False))
    else:
        o.append(box(x + w - 2, y, z - 3, 2, dy, 3, stroke=C_EDGE, w=W_EDGE,
                     top=C_FILL, left=C_FILL2, inner=False))
    # 搬送面
    o.append(plate(x + (0 if axis == 'y' else 0), y, z, dx, dy,
                   fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    # ローラー
    if rollers:
        n = int(length / 4.5)
        for i in range(n + 1):
            t = i * 4.5
            if axis == 'x':
                o.append(line((x + t, y + 1, z), (x + t, y + w - 1, z), C_INNER, W_INNER))
            else:
                o.append(line((x + 1, y + t, z), (x + w - 1, y + t, z), C_INNER, W_INNER))
    # 脚（接地板つき）
    if legs:
        n = max(2, int(length / 28))
        for i in range(n + 1):
            t = length * i / n
            if axis == 'x':
                pts = [(x + t, y + 1), (x + t, y + w - 1)]
            else:
                pts = [(x + 1, y + t), (x + w - 1, y + t)]
            for (lx, ly) in pts:
                o.append(line((lx, ly, 0), (lx, ly, z - 3), C_EDGE, W_INNER))
                o.append(line((lx - 1.6, ly, 0), (lx + 1.6, ly, 0), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def diverter(x, y, *, w=14, z=11):
    """仕分けの分岐ユニット（ダイバータ）。アームと分岐シュートを描く。"""
    o = ['<g>']
    o.append(plate(x, y, z, 16, w, fill=C_FILL, stroke=C_EDGE, w=W_EDGE))
    # ダイバータアーム（斜め）
    o.append(path3([(x + 2, y + w - 2, z + .6), (x + 14, y + 2, z + .6)],
                   RED, W_EDGE))
    o.append(line((x + 2, y + w - 2, z + .6), (x + 2, y + w - 2, z + 3), C_EDGE, W_HAIR))
    # 制御盤
    o.append(box(x + 17, y + w - 1, 0, 5, 4, 16, stroke=C_EDGE, w=W_INNER,
                 top=C_FILL, left=C_FILL2))
    o.append(line((x + 19.5, y + w - 1, 10), (x + 19.5, y + w - 1, 14), RED, W_INNER))
    o.append('</g>')
    return ''.join(o)


def chute(x, y, length, *, w=12, z=11, drop=5):
    """仕分け後のシュート（下り傾斜）"""
    o = ['<g>']
    o.append(poly([(x, y, z), (x, y + length, z - drop), (x + w, y + length, z - drop), (x + w, y, z)],
                  fill=C_FILL2, stroke=C_EDGE, w=W_EDGE))
    for i in range(1, 5):
        t = length * i / 5
        o.append(line((x, y + t, z - drop * i / 5), (x + w, y + t, z - drop * i / 5), C_HELP, W_HAIR))
    o.append(line((x, y + length, z - drop), (x, y + length, 0), C_EDGE, W_HAIR))
    o.append(line((x + w, y + length, z - drop), (x + w, y + length, 0), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


# ------------------------------------------------------------------ 搬送ロボット
def agv(x, y, z=0, *, axis='x', load=True, cls='', ident=''):
    """低床AGV。筐体・駆動輪・キャスタ・LiDAR・積載デッキを描く。
       axis は走行方向（車体の向きもこれに合わせる）。"""
    L, W, Hh = 20, 13, 5          # 2.0m × 1.3m × 0.5m
    if axis == 'y':
        L, W = W, L
    g = f'<g class="{cls}"' + (f' data-agv="{ident}"' if ident else '') + '>'
    o = [g]
    # 筐体
    o.append(box(x, y, z + 1.6, L, W, Hh, stroke=C_STRUCT, w=W_EDGE,
                 top=C_FILL, left=C_FILL2))
    # 筐体の分割線（パネル）
    if axis == 'x':
        o.append(line((x + L * .35, y, z + 1.6 + Hh), (x + L * .35, y + W, z + 1.6 + Hh), C_INNER, W_HAIR))
        o.append(line((x + L * .7, y, z + 1.6 + Hh), (x + L * .7, y + W, z + 1.6 + Hh), C_INNER, W_HAIR))
    else:
        o.append(line((x, y + L * .35, z + 1.6 + Hh), (x + W, y + L * .35, z + 1.6 + Hh), C_INNER, W_HAIR))
        o.append(line((x, y + L * .7, z + 1.6 + Hh), (x + W, y + L * .7, z + 1.6 + Hh), C_INNER, W_HAIR))
    # 駆動輪（中央2輪）＋ キャスタ（四隅）
    wheel = [(x + L / 2, y - .3), (x + L / 2, y + W + .3)] if axis == 'x' else \
            [(x - .3, y + L / 2), (x + W + .3, y + L / 2)]
    for (wx, wy) in wheel:
        o.append(box(wx - 2.2, wy - .7, z, 4.4, 1.4, 3.4, stroke=C_EDGE, w=W_HAIR,
                     top=C_FILL2, left=C_FILL, inner=False))
    for (cx2, cy2) in ((x + 2, y + 2), (x + L - 2, y + 2), (x + 2, y + W - 2), (x + L - 2, y + W - 2)):
        o.append(line((cx2, cy2, z), (cx2, cy2, z + 1.6), C_EDGE, W_HAIR))
    # LiDAR（進行方向の角）
    hx, hy = (x + L - 2.5, y + W / 2) if axis == 'x' else (x + W / 2, y + L - 2.5)
    o.append(box(hx - 1.6, hy - 1.6, z + 1.6 + Hh, 3.2, 3.2, 2.4,
                 stroke=C_EDGE, w=W_HAIR, top=C_FILL, left=C_FILL2, inner=False))
    o.append(f'<circle cx="{iso(hx, hy, z + 1.6 + Hh + 2.4)[0]:.2f}" '
             f'cy="{iso(hx, hy, z + 1.6 + Hh + 2.4)[1]:.2f}" r="1" fill="{RED}" '
             f'class="palfv-agvsig"/>')
    # 積載（ロールボックスパレット）
    if load:
        o.append(rollcage(x + (L - 12) / 2, y + (W - 9) / 2, z + 1.6 + Hh, small=True))
    o.append('</g>')
    return ''.join(o)


def rollcage(x, y, z=0, *, small=False):
    """カゴ車。枠組み・メッシュ・キャスタまで。"""
    L, W, H = (12, 9, 14) if small else (16, 11, 19)
    o = ['<g>']
    o.append(wirebox(x, y, z + 1.2, L, W, H, stroke=C_EDGE, w=W_INNER))
    # メッシュ（縦桟）
    for i in range(1, 4):
        o.append(line((x + L * i / 4, y + W, z + 1.2), (x + L * i / 4, y + W, z + 1.2 + H), C_HELP, W_HAIR))
        o.append(line((x + L, y + W * i / 4, z + 1.2), (x + L, y + W * i / 4, z + 1.2 + H), C_HELP, W_HAIR))
    # 底板
    o.append(plate(x, y, z + 1.2, L, W, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    # キャスタ
    for (cx2, cy2) in ((x + 1.5, y + 1.5), (x + L - 1.5, y + 1.5),
                       (x + 1.5, y + W - 1.5), (x + L - 1.5, y + W - 1.5)):
        o.append(line((cx2, cy2, z), (cx2, cy2, z + 1.2), C_EDGE, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def case_box(x, y, z, *, s=7, cls='', h=5):
    """商品ケース（折りコン）。天面の仕切り線まで入れる。"""
    o = [f'<g class="{cls}">' if cls else '<g>']
    o.append(box(x, y, z, s, s * .78, h, stroke=C_EDGE, w=W_HAIR, top=C_FILL, left=C_FILL2))
    o.append(line((x, y + s * .39, z + h), (x + s, y + s * .39, z + h), C_HELP, W_HAIR))
    o.append('</g>')
    return ''.join(o)
