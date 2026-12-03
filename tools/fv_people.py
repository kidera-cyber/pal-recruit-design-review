# -*- coding: utf-8 -*-
"""===== PAL FV 背景：人物・車両・システム =====
人物は棒人間にせず、頭・胴・腕・脚の体積を持つ線画として描く。
身長 17 単位（1.7m）を基準に、設備・建物と同じ縮尺で揃える。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fv_iso import *
import math

# 人体の比率（身長を1とした割合）
HEAD = 0.13
SHOULDER = 0.82      # 肩の高さ
HIP = 0.52
KNEE = 0.27


def _limb(a, b, r, stroke=C_EDGE, w=W_INNER):
    """腕・脚。細い角柱で体積を持たせる。"""
    return box(min(a[0], b[0]) - r, min(a[1], b[1]) - r, min(a[2], b[2]),
               abs(b[0] - a[0]) + r * 2, abs(b[1] - a[1]) + r * 2, abs(b[2] - a[2]),
               stroke=stroke, w=w, top=C_FILL2, left=C_FILL2, inner=False)


def person(x, y, z=0, *, h=17, facing='x', pose='stand', cls='', flip=False):
    """作業者。pose で姿勢を変える。
       stand / scan（端末を見る）/ tablet（タブレット操作）/ sit（着席）/ point（指差し）
       flip=True で向きを反転する（相手と向き合う・机に正対させるときに使う）。
       flip を渡さなければ従来と同じ出力になる。"""
    o = [f'<g class="{cls}">' if cls else '<g>']
    dr = -1 if flip else 1
    bw, bd = 5.0, 3.2                      # 肩幅・奥行き
    sh = h * SHOULDER
    hip = h * HIP
    kn = h * KNEE
    fx = 1 if facing == 'x' else 0
    fy = 1 - fx
    gx, gy = fx * dr, fy * dr          # 向きつきの単位ベクトル

    if pose == 'sit':
        # 着席：腰を下げ、腿を前へ、脛を下ろす。椅子も描く。
        sh, hip = h * 0.62, h * 0.30
        for sgn in (-1, 1):
            ox = sgn * 1.5 * fy
            oy = sgn * 1.5 * fx
            o.append(_limb((x + ox - 1.3, y + oy - 1.3, hip - 1.3),
                           (x + ox + 1.3 + 5.5 * gx, y + oy + 1.3 + 5.5 * gy, hip + 1.3), .0))
            kx, ky = x + ox + 5.0 * gx, y + oy + 5.0 * gy
            o.append(_limb((kx - 1.2, ky - 1.2, 0), (kx + 1.2, ky + 1.2, hip - 1.3), .0))
            o.append(plate(kx - 1.5 + .8 * gx, ky - 1.5 + .8 * gy, 0, 3.2, 3.2,
                           fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
        # 椅子（座面・背もたれ・脚）
        o.append(plate(x - 3.4, y - 3.4, hip - 1.6, 6.8, 6.8, fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
        o.append(poly([(x - 3.4 - 2.4 * gx, y - 3.4 - 2.4 * gy, hip - 1.6),
                       (x + 3.4 - 2.4 * gx, y + 3.4 - 2.4 * gy, hip - 1.6),
                       (x + 3.4 - 2.4 * gx, y + 3.4 - 2.4 * gy, sh - 1.0),
                       (x - 3.4 - 2.4 * gx, y - 3.4 - 2.4 * gy, sh - 1.0)],
                      fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
        o.append(line((x, y, 0), (x, y, hip - 1.6), C_EDGE, W_HAIR))
        for sgn in (-1, 1):
            o.append(line((x, y, 1.2), (x + sgn * 3.0, y - sgn * 3.0, 0), C_EDGE, W_HAIR))
    else:
      # --- 脚 ---
      for s in (-1, 1):
        ox = s * 1.5 * fy
        oy = s * 1.5 * fx
        # すね（足先の板つき）
        o.append(_limb((x + ox - 1.1, y + oy - 1.1, 0), (x + ox + 1.1, y + oy + 1.1, kn), .0))
        o.append(plate(x + ox - 1.4 + .8 * gx, y + oy - 1.4 + .8 * gy, 0, 3.2, 3.2,
                       fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
        # 腿
        o.append(_limb((x + ox - 1.3, y + oy - 1.3, kn), (x + ox + 1.3, y + oy + 1.3, hip), .0))
    # --- 胴（やや厚みを持たせる）---
    o.append(box(x - bw / 2 * fy - bd / 2 * fx, y - bw / 2 * fx - bd / 2 * fy, hip,
                 bw * fy + bd * fx, bw * fx + bd * fy, sh - hip,
                 stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
    # 作業着の合わせとベルト
    o.append(line((x, y, hip), (x, y, sh), C_HELP, W_HAIR))
    o.append(line((x - bw / 2 * fy - bd / 2 * fx, y - bw / 2 * fx - bd / 2 * fy, hip + 2),
                  (x + bw / 2 * fy + bd / 2 * fx, y + bw / 2 * fx + bd / 2 * fy, hip + 2),
                  C_INNER, W_HAIR))
    # --- 頭と首 ---
    hz = sh + h * HEAD / 2 + .6
    o.append(line((x, y, sh), (x, y, sh + .8), C_EDGE, W_HAIR))
    hp = iso(x, y, hz)
    o.append(f'<ellipse cx="{hp[0]:.2f}" cy="{hp[1]:.2f}" rx="{h*HEAD*0.46:.2f}" '
             f'ry="{h*HEAD*0.56:.2f}" fill="{C_FILL}" stroke="{C_EDGE}" stroke-width="{W_INNER}"/>')
    # 帽子・ヘルメットのつば
    o.append(line((x - h * HEAD * .5 * fy - h * HEAD * .5 * fx, y - h * HEAD * .5 * fx - h * HEAD * .5 * fy, hz + h * HEAD * .25),
                  (x + h * HEAD * .5 * fy + h * HEAD * .5 * fx, y + h * HEAD * .5 * fx + h * HEAD * .5 * fy, hz + h * HEAD * .25),
                  C_EDGE, W_HAIR))

    # --- 腕と持ち物 ---
    ax_ = x + (2.3 * fx)
    ay_ = y + (2.3 * fy)
    if pose in ('scan', 'tablet', 'point'):
        # 前方へ出した腕
        el = (x + 2.4 * gx + 1.6 * fy, y + 2.4 * gy + 1.6 * fx, sh - 2.4)
        hd = (x + 5.2 * gx + 1.4 * fy, y + 5.2 * gy + 1.4 * fx, sh - 3.2)
        o.append(_limb((x + bw / 2 * fy * .9, y + bw / 2 * fx * .9, sh - .5), el, .75))
        o.append(_limb(el, hd, .7))
        if pose == 'scan':
            o.append(box(hd[0] - 1.1, hd[1] - 1.1, hd[2] - 1, 2.2, 2.2, 3.2,
                         stroke=C_EDGE, w=W_HAIR, top=C_FILL, left=C_FILL2, inner=False))
            o.append(line((hd[0], hd[1], hd[2] + 2.2), (hd[0] + 4 * gx, hd[1] + 4 * gy, hd[2] + 3.4),
                          RED, W_HAIR, cls='palfv-scanbeam'))
        elif pose == 'tablet':
            o.append(poly([(hd[0] - 1.4 * fy, hd[1] - 1.4 * fx, hd[2]),
                           (hd[0] + 1.4 * fy, hd[1] + 1.4 * fx, hd[2]),
                           (hd[0] + 1.4 * fy + .6 * gx, hd[1] + 1.4 * fx + .6 * gy, hd[2] + 4.2),
                           (hd[0] - 1.4 * fy + .6 * gx, hd[1] - 1.4 * fx + .6 * gy, hd[2] + 4.2)],
                          fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
            tp = iso(hd[0] + .3 * gx, hd[1] + .3 * gy, hd[2] + 2.1)
            o.append(f'<rect x="{tp[0]-1.0:.2f}" y="{tp[1]-1.4:.2f}" width="2" height="2.6" '
                     f'fill="{RED}" opacity=".5" class="palfv-tablet"/>')
        # 反対の腕は体側
        o.append(_limb((x - bw / 2 * fy * .9, y - bw / 2 * fx * .9, sh - .5),
                       (x - 1.6 * fy, y - 1.6 * fx, hip + 1.5), .75))
    elif pose == 'sit':
        # 前へ出した両腕（机に向かう）
        el = (x + 3.4 * gx, y + 3.4 * gy, sh - 1.4)
        for sgn in (-1, 1):
            o.append(_limb((x + sgn * bw / 2 * fy * .9, y + sgn * bw / 2 * fx * .9, sh - .5),
                           (el[0] + sgn * 1.6 * fy, el[1] + sgn * 1.6 * fx, el[2]), .75))
    else:
        for s in (-1, 1):
            o.append(_limb((x + s * bw / 2 * fy * .9, y + s * bw / 2 * fx * .9, sh - .5),
                           (x + s * 1.7 * fy, y + s * 1.7 * fx, hip + 1.2), .75))
    o.append('</g>')
    return ''.join(o)


# ------------------------------------------------------------------ 車両
def truck(x, y, *, axis='x', length=78, cab=22, h=26, cls='', ident='', detail=False):
    """配送トラック。キャブ・荷箱・シャシ・車輪・ミラーまで描く。
       axis は車体の前後方向（'x' または 'y'）。向きは走行方向と一致させる。"""
    W = 22
    g = f'<g class="{cls}"' + (f' data-truck="{ident}"' if ident else '') + '>'
    o = [g]

    def L(a, b):          # 車体座標 (前後 u, 左右 v) → 世界座標
        return (x + a, y + b) if axis == 'x' else (x + b, y + a)

    def bx(u, v, z, du, dv, dz, **kw):
        if axis == 'x':
            return box(x + u, y + v, z, du, dv, dz, **kw)
        return box(x + v, y + u, z, dv, du, dz, **kw)

    # シャシ
    o.append(bx(0, 2, 5, length, W - 4, 2.5, stroke=C_EDGE, w=W_HAIR,
                top=C_FILL2, left=C_FILL2, inner=False))
    # 荷箱
    o.append(bx(0, 0, 7.5, length - cab, W, h, stroke=C_STRUCT, w=W_EDGE,
                top=C_FILL, left=C_FILL2))
    # 荷箱のリブ
    for i2 in range(1, 6):
        u = (length - cab) * i2 / 6
        a, b = L(u, W)
        a2, b2 = L(u, W)
        o.append(line((a, b, 7.5), (a2, b2, 7.5 + h), C_HELP, W_HAIR))
    # 後部扉の枠
    p0, p1 = L(0, 0), L(0, W)
    o.append(line((p0[0], p0[1], 7.5 + h * .5), (p1[0], p1[1], 7.5 + h * .5), C_INNER, W_HAIR))
    o.append(line((p0[0], p0[1], 7.5), (p0[0], p0[1], 7.5 + h), C_INNER, W_HAIR))
    # キャブ
    cu = length - cab
    o.append(bx(cu, 1, 7.5, cab, W - 2, h * .72, stroke=C_STRUCT, w=W_EDGE,
                top=C_FILL, left=C_FILL2))
    # フロントガラス
    q = [L(length, 2), L(length, W - 2), L(length - 4, W - 2), L(length - 4, 2)]
    o.append(poly([(q[0][0], q[0][1], 7.5 + h * .36), (q[1][0], q[1][1], 7.5 + h * .36),
                   (q[2][0], q[2][1], 7.5 + h * .72), (q[3][0], q[3][1], 7.5 + h * .72)],
                  fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    # ミラー
    m0, m1 = L(length - 2, W), L(length + 1, W + 2.5)
    o.append(line((m0[0], m0[1], 7.5 + h * .6), (m1[0], m1[1], 7.5 + h * .62), C_EDGE, W_HAIR))
    # 車輪（前1・後2軸）
    for u in (9, 20, length - cab + 7):
        for v in (-.5, W + .5):
            if axis == 'x':
                o.append(box(x + u - 4, y + v - 1.2, 0, 8, 2.4, 6.5, stroke=C_EDGE, w=W_HAIR,
                             top=C_FILL2, left=C_FILL, inner=False))
            else:
                o.append(box(x + v - 1.2, y + u - 4, 0, 2.4, 8, 6.5, stroke=C_EDGE, w=W_HAIR,
                             top=C_FILL2, left=C_FILL, inner=False))
    if detail:
        # 後部扉のヒンジ・ロックバー、バンパー、前照灯、側面のマーカー
        for v in (2.5, W - 2.5):
            p0 = L(0, v)
            o.append(line((p0[0], p0[1], 7.5 + h * .18), (p0[0], p0[1], 7.5 + h * .82),
                          C_EDGE, W_HAIR))
        for u in (3.0, 7.0):
            a1, b1 = L(0, u), L(0, W - u)
            o.append(line((a1[0], a1[1], 7.5 + 1.5), (a1[0], a1[1], 7.5 + h - 1.5), C_HELP, W_HAIR))
            o.append(line((b1[0], b1[1], 7.5 + 1.5), (b1[0], b1[1], 7.5 + h - 1.5), C_HELP, W_HAIR))
        o.append(bx(0, 1, 3.2, 1.6, W - 2, 2.0, stroke=C_EDGE, w=W_HAIR,
                    top=C_FILL2, left=C_FILL, inner=False))
        o.append(bx(length - 1.6, 1, 3.2, 1.6, W - 2, 2.2, stroke=C_EDGE, w=W_HAIR,
                    top=C_FILL2, left=C_FILL, inner=False))
        for v in (3.5, W - 3.5):
            q0 = L(length, v)
            o.append(box(q0[0] - .9, q0[1] - .9, 7.5 + h * .16, 1.8, 1.8, 1.8,
                         stroke=C_EDGE, w=W_HAIR, top=C_FILL, left=C_FILL2, inner=False))
        a2, b2 = L(0, W), L(length - cab, W)
        o.append(line((a2[0], a2[1], 7.5 + h * .76), (b2[0], b2[1], 7.5 + h * .76),
                      C_INNER, W_HAIR))
        for i3 in range(1, 9):                 # 屋根のリブ
            u3 = (length - cab) * i3 / 9
            c0, c1 = L(u3, 0), L(u3, W)
            o.append(line((c0[0], c0[1], 7.5 + h), (c1[0], c1[1], 7.5 + h), C_HELP, W_HAIR))
        d0, d1 = L(0, W * .5), L(length - cab, W * .5)
        o.append(line((d0[0], d0[1], 7.5 + h), (d1[0], d1[1], 7.5 + h), C_INNER, W_HAIR))
    o.append('</g>')
    return ''.join(o)


def dock(x, y, *, bays=3, bw=30, depth=16, h=12):
    """入出荷バース。プラットフォーム・レベラー・シャッター枠・庇。"""
    o = ['<g>']
    o.append(box(x, y, 0, bays * bw, depth, h, stroke=C_STRUCT, w=W_STRUCT,
                 top=C_FILL, left=C_FILL2))
    for i in range(bays):
        px = x + i * bw
        # シャッター開口
        o.append(poly([(px + 4, y, h), (px + bw - 4, y, h),
                       (px + bw - 4, y, h + 26), (px + 4, y, h + 26)],
                      fill=C_FILL2, stroke=C_STRUCT, w=W_EDGE))
        for k in range(1, 6):
            zz = h + 26 * k / 6
            o.append(line((px + 4, y, zz), (px + bw - 4, y, zz), C_HELP, W_HAIR))
        # ドックレベラー
        o.append(poly([(px + 6, y - 9, h), (px + bw - 6, y - 9, h),
                       (px + bw - 6, y, h), (px + 6, y, h)],
                      fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
        # 車止め
        for sx in (px + 5, px + bw - 5):
            o.append(box(sx - 1, y - 11, 0, 2, 2, 3, stroke=C_EDGE, w=W_HAIR,
                         top=C_FILL, left=C_FILL2, inner=False))
    # 庇
    o.append(poly([(x, y - 10, h + 28), (x + bays * bw, y - 10, h + 28),
                   (x + bays * bw, y, h + 30), (x, y, h + 30)],
                  fill=C_FILL2, stroke=C_STRUCT, w=W_EDGE))
    o.append('</g>')
    return ''.join(o)


# ------------------------------------------------------------------ 管制・開発
def workstation(x, y, *, mon=3, cls=''):
    """物流管制・システム開発のデスク。モニタ内に倉庫マップとAGV位置を描く。"""
    o = ['<g>']
    DW, DD, DH = 40, 18, 13
    # 天板と脚
    o.append(plate(x, y, DH, DW, DD, fill=C_FILL, stroke=C_STRUCT, w=W_EDGE))
    for (lx, ly) in ((x + 1.5, y + 1.5), (x + DW - 1.5, y + 1.5),
                     (x + 1.5, y + DD - 1.5), (x + DW - 1.5, y + DD - 1.5)):
        o.append(line((lx, ly, 0), (lx, ly, DH), C_EDGE, W_INNER))
    # モニタ（奥側に並べる）
    mw = (DW - 6) / mon
    for i in range(mon):
        mx = x + 3 + i * mw
        o.append(poly([(mx, y + 2, DH + 2), (mx + mw - 2, y + 2, DH + 2),
                       (mx + mw - 2, y + 2, DH + 2 + 13), (mx, y + 2, DH + 2 + 13)],
                      fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
        o.append(line((mx + mw / 2 - 1, y + 2, DH), (mx + mw / 2 - 1, y + 2, DH + 2), C_EDGE, W_HAIR))
        # 画面の中身
        a = iso(mx + 1.2, y + 1.9, DH + 3.2)
        b = iso(mx + mw - 3.2, y + 1.9, DH + 13.2)
        gx, gy = a[0], b[1]
        gw, gh = (b[0] - a[0]), (a[1] - b[1])
        if i == 0:   # 倉庫マップ＋AGV位置
            o.append(f'<g class="palfv-screen"><rect x="{gx:.2f}" y="{gy:.2f}" '
                     f'width="{gw:.2f}" height="{gh:.2f}" fill="{C_FILL2}" stroke="none"/>')
            for k in range(1, 4):
                o.append(f'<path d="M{gx:.2f} {gy+gh*k/4:.2f}h{gw:.2f}" stroke="{C_HELP}" stroke-width=".3"/>')
            for k in range(1, 3):
                o.append(f'<path d="M{gx+gw*k/3:.2f} {gy:.2f}v{gh:.2f}" stroke="{C_HELP}" stroke-width=".3"/>')
            o.append(f'<path d="M{gx+gw*.12:.2f} {gy+gh*.78:.2f}H{gx+gw*.86:.2f}V{gy+gh*.24:.2f}" '
                     f'stroke="{C_EDGE}" stroke-width=".45" fill="none" stroke-dasharray="2 1.6"/>')
            o.append(f'<circle r="1.1" fill="{RED}" class="palfv-mapdot palfv-mapdot-0">'
                     f'<animateMotion dur="7s" repeatCount="indefinite" '
                     f'path="M{gx+gw*.12:.2f} {gy+gh*.78:.2f}H{gx+gw*.86:.2f}V{gy+gh*.24:.2f}"/></circle>')
            o.append(f'<circle r=".9" fill="{C_EDGE}" class="palfv-mapdot palfv-mapdot-1">'
                     f'<animateMotion dur="9s" begin="-3s" repeatCount="indefinite" '
                     f'path="M{gx+gw*.12:.2f} {gy+gh*.78:.2f}H{gx+gw*.86:.2f}V{gy+gh*.24:.2f}"/></circle>')
            o.append('</g>')
        elif i == 1:  # 稼働バー
            for k in range(4):
                yy = gy + gh * (.2 + k * .2)
                o.append(f'<path d="M{gx+gw*.1:.2f} {yy:.2f}h{gw*.7:.2f}" stroke="{C_HELP}" stroke-width="1.1"/>')
                o.append(f'<path d="M{gx+gw*.1:.2f} {yy:.2f}h{gw*.4:.2f}" stroke="{C_EDGE}" '
                         f'stroke-width="1.1" class="palfv-bar palfv-bar-{k}"/>')
        else:         # 進捗と件数
            o.append(f'<rect x="{gx:.2f}" y="{gy:.2f}" width="{gw:.2f}" height="{gh:.2f}" '
                     f'fill="{C_FILL2}" stroke="none"/>')
            o.append(f'<path d="M{gx+gw*.1:.2f} {gy+gh*.62:.2f}l{gw*.2:.2f} {-gh*.22:.2f}'
                     f'l{gw*.2:.2f} {gh*.12:.2f}l{gw*.2:.2f} {-gh*.3:.2f}l{gw*.2:.2f} {-gh*.08:.2f}" '
                     f'stroke="{C_EDGE}" stroke-width=".5" fill="none" pathLength="1" class="palfv-trend"/>')
    # キーボード
    o.append(plate(x + DW * .3, y + DD - 7, DH + .4, DW * .36, 4.5,
                   fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    o.append('</g>')
    return ''.join(o)


def server_rack(x, y, *, w=11, d=14, h=34):
    """エッジサーバのラック。前面のユニットと通気口まで。"""
    o = ['<g>']
    o.append(box(x, y, 0, w, d, h, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    for i in range(7):
        zz = h - 3 - i * 4
        o.append(line((x, y + d, zz), (x + w, y + d, zz), C_INNER, W_HAIR))
        if i in (1, 3):
            p = iso(x + w * .18, y + d, zz + 1.6)
            o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r=".85" fill="{RED}" '
                     f'class="palfv-led palfv-led-{i}"/>')
    o.append('</g>')
    return ''.join(o)
