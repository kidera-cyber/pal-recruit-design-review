# -*- coding: utf-8 -*-
"""
===== PAL FV 背景：アイソメトリック作図エンジン =====
物流エコシステムを「精密な工業設計図」として描くための最小限の3D→2D投影と、
技術図面らしい線の階層をつくる道具。

・投影は真アイソメトリック（30度）。全要素で同じ角度・同じ縮尺を使う。
・世界座標は 1 単位 = 0.1 m。x=東、y=南、z=上。
・線は太さではなく「役割」で分ける（STRUCT / EDGE / INNER / HELP / HAIR）。
"""
import math

COS30 = math.cos(math.radians(30))   # 0.8660254
SIN30 = 0.5

# ---- 線の階層（白地にグレーの線画。参考仕様 §08 のパレット） ----
C_STRUCT = '#5F6873'   # 建物・主要設備の外形線
C_EDGE   = '#848D97'   # 設備の輪郭線
C_INNER  = '#A8B1BA'   # 内部構造線
C_HELP   = '#C7CDD4'   # 補助線・床の走行ルート
C_FILL   = '#F4F5F6'   # ごく薄い面
C_FILL2  = '#FAFBFB'   # さらに薄い面
RED      = '#E60012'   # アクセント（全体の1〜2%以内）

W_STRUCT = 1.3
W_EDGE   = 0.95
W_INNER  = 0.62
W_HELP   = 0.4
W_HAIR   = 0.3


def iso(x, y, z=0.0):
    """世界座標 → 画面座標（真アイソメトリック 30度）"""
    return ((x - y) * COS30, (x + y) * SIN30 - z)


def P(pts):
    """座標列 → SVG のパス点列"""
    return ' '.join(f'{px:.2f},{py:.2f}' for px, py in pts)


def poly(pts3, fill='none', stroke=C_EDGE, w=W_EDGE, cls='', extra=''):
    pts = [iso(*p) for p in pts3]
    c = f' class="{cls}"' if cls else ''
    return (f'<polygon points="{P(pts)}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{w}"{c}{extra}/>')


def line(a, b, stroke=C_INNER, w=W_INNER, cls='', dash='', extra=''):
    (x1, y1), (x2, y2) = iso(*a), iso(*b)
    c = f' class="{cls}"' if cls else ''
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" stroke="{stroke}" '
            f'stroke-width="{w}" fill="none"{d}{c}{extra}/>')


def path3(pts3, stroke=C_INNER, w=W_INNER, close=False, fill='none', cls='', dash='', extra=''):
    pts = [iso(*p) for p in pts3]
    d = 'M' + 'L'.join(f'{px:.2f} {py:.2f}' for px, py in pts) + ('Z' if close else '')
    # 描画演出をかける線には pathLength を付ける（dasharray で引けるようにする）
    c = f' class="{cls}" pathLength="1"' if cls else ''
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"{da}{c}{extra}/>')


# ------------------------------------------------------------------ 立体の基本
def box(x, y, z, dx, dy, dz, *, top=C_FILL, left=C_FILL2, right='none',
        stroke=C_EDGE, w=W_EDGE, inner=True, cls='', hidden=False):
    """直方体。見える3面（上・左・右）を描く。
       inner=True で手前の縦稜線を内部構造線として足す。
       hidden=True で見えない3稜線を細い破線にする（技術図面の表現）。"""
    o = []
    x2, y2, z2 = x + dx, y + dy, z + dz
    # 上面
    o.append(poly([(x, y, z2), (x2, y, z2), (x2, y2, z2), (x, y2, z2)],
                  fill=top, stroke=stroke, w=w, cls=cls))
    # 左面（y が大きい側＝画面左下）
    o.append(poly([(x, y2, z2), (x2, y2, z2), (x2, y2, z), (x, y2, z)],
                  fill=left, stroke=stroke, w=w, cls=cls))
    # 右面（x が大きい側＝画面右下）
    o.append(poly([(x2, y, z2), (x2, y2, z2), (x2, y2, z), (x2, y, z)],
                  fill=right if right != 'none' else C_FILL2, stroke=stroke, w=w, cls=cls))
    if inner:
        o.append(line((x2, y2, z), (x2, y2, z2), stroke, w))
    if hidden:
        for a, b in (((x, y, z), (x2, y, z)), ((x, y, z), (x, y2, z)), ((x, y, z), (x, y, z2))):
            o.append(line(a, b, C_HELP, W_HAIR, dash='2 2'))
    return ''.join(o)


def wirebox(x, y, z, dx, dy, dz, stroke=C_INNER, w=W_INNER, cls=''):
    """面を塗らない枠だけの直方体（内部構造を見せたいとき）"""
    o = []
    x2, y2, z2 = x + dx, y + dy, z + dz
    for zz in (z, z2):
        o.append(path3([(x, y, zz), (x2, y, zz), (x2, y2, zz), (x, y2, zz)],
                       stroke, w, close=True, cls=cls))
    for (xx, yy) in ((x, y), (x2, y), (x2, y2), (x, y2)):
        o.append(line((xx, yy, z), (xx, yy, z2), stroke, w, cls=cls))
    return ''.join(o)


def plate(x, y, z, dx, dy, *, fill=C_FILL, stroke=C_EDGE, w=W_EDGE, cls='', extra=''):
    """水平な板（床・天板・デッキ）"""
    return poly([(x, y, z), (x + dx, y, z), (x + dx, y + dy, z), (x, y + dy, z)],
                fill=fill, stroke=stroke, w=w, cls=cls, extra=extra)


def hbeam(x, y, z, length, axis, *, h=6, flange=4, stroke=C_STRUCT, w=W_STRUCT):
    """H形鋼の柱・梁。フランジ2枚とウェブを描いて断面が分かるようにする。
       axis: 'x' | 'y' | 'z'"""
    o = []
    if axis == 'z':
        o.append(box(x - flange / 2, y - flange / 2, z, flange, flange, length,
                     stroke=stroke, w=w, top=C_FILL, left=C_FILL2))
        # ウェブ（正面の縦線）
        o.append(line((x, y - flange / 2, z), (x, y - flange / 2, z + length), C_INNER, W_INNER))
        o.append(line((x - flange / 2, y, z), (x - flange / 2, y, z + length), C_INNER, W_INNER))
        # ベースプレート
        o.append(plate(x - flange, y - flange, z, flange * 2, flange * 2,
                       fill=C_FILL, stroke=stroke, w=W_EDGE))
    elif axis == 'x':
        o.append(box(x, y - flange / 2, z - h / 2, length, flange, h, stroke=stroke, w=w))
        o.append(line((x, y - flange / 2, z), (x + length, y - flange / 2, z), C_INNER, W_INNER))
    else:
        o.append(box(x - flange / 2, y, z - h / 2, flange, length, h, stroke=stroke, w=w))
        o.append(line((x - flange / 2, y, z), (x - flange / 2, y + length, z), C_INNER, W_INNER))
    return ''.join(o)


def grid_floor(x, y, dx, dy, step=10, *, stroke=C_HELP, w=W_HAIR, cls=''):
    """床の通り芯グリッド"""
    o = []
    gx = x
    while gx <= x + dx + 0.01:
        o.append(line((gx, y, 0), (gx, y + dy, 0), stroke, w, cls=cls))
        gx += step
    gy = y
    while gy <= y + dy + 0.01:
        o.append(line((x, gy, 0), (x + dx, gy, 0), stroke, w, cls=cls))
        gy += step
    return ''.join(o)


def dim(a, b, *, off=4, stroke=C_HELP, w=W_HAIR):
    """寸法線（端部の短い直交線つき）。技術図面らしさを出すための補助。"""
    (x1, y1), (x2, y2) = iso(*a), iso(*b)
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * off, dx / L * off
    o = [f'<path d="M{x1+nx:.2f} {y1+ny:.2f}L{x2+nx:.2f} {y2+ny:.2f}" stroke="{stroke}" '
         f'stroke-width="{w}" fill="none" stroke-dasharray="4 3"/>']
    for (px, py) in ((x1, y1), (x2, y2)):
        o.append(f'<path d="M{px:.2f} {py:.2f}L{px+nx*1.5:.2f} {py+ny*1.5:.2f}" '
                 f'stroke="{stroke}" stroke-width="{w}" fill="none"/>')
    return ''.join(o)
