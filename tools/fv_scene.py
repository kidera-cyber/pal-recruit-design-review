# -*- coding: utf-8 -*-
"""===== PAL FV 背景：物流エコシステムの構図 =====
左右に別々の絵を置くのではなく、ひとつの大きな設計図が画面の左右に
広がっている構図にする。床面・搬送経路・視点を共通にし、
中央はタイポグラフィのために密度を落とす。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fv_iso import *
from fv_parts import *
from fv_people import *

VB_W, VB_H = 1200, 680


import re as _re


def mark_draw(svg, tag='polygon', every=3):
    """初回の描画演出をかける要素に印をつける。
       全部に付けると重いので、主要な面（polygon）だけを間引いて対象にする。"""
    n = [0]

    def rep(m):
        n[0] += 1
        if n[0] % every:
            return m.group(0)
        return m.group(0).replace('<' + tag, '<' + tag + ' class="palfv-draw" pathLength="1"', 1)

    return _re.sub(r'<' + tag + r'\b[^>]*?/>', rep, svg)


def g(cls, body, extra=''):
    return f'<g class="{cls}"{extra}>{body}</g>'


def at(sx, sy, s, body):
    return f'<g transform="translate({sx} {sy}) scale({s})">{body}</g>'


# ============================================================
# 左：物流センター（カットアウェイ）
#   建屋 → ラック → コンベヤ／仕分け → AGV → 作業者
#   すべて同じ床（z=0）の上に置き、位置関係が崩れないよう1つの群にまとめる
# ============================================================
def left_cluster():
    """物流センターのカットアウェイ。奥に屋根を残し、手前の内部を見せる。
       設備は手前（x が大きい側）に集め、ラック・コンベヤ・仕分け・AGV・作業者が
       ひとつの床の上で成立するように置く。"""
    o = []
    W, D, H = 230, 130, 46

    o.append(mark_draw(warehouse_frame(0, 0, W, D, H, bay=46), 'polygon'))

    # --- 保管ラック（奥の通り：屋根の下に一部かかる）---
    o.append(rack(58, 10, bays=3, levels=4, bw=30, depth=12, lh=11))
    o.append(rack(58, 50, bays=3, levels=4, bw=30, depth=12, lh=11))

    # --- AGV 走行ルート（床の線。閉じた回遊路）---
    route = [(50, 34), (212, 34), (212, 104), (50, 104)]
    o.append(path3([(p[0], p[1], .3) for p in route] + [(route[0][0], route[0][1], .3)],
                   C_HELP, W_HELP, dash='6 5', cls='palfv-route'))
    for (mx, my) in ((90, 34), (150, 34), (212, 70), (150, 104), (90, 104)):
        o.append(line((mx - 3, my, .3), (mx + 3, my, .3), C_HELP, W_HAIR))
        o.append(line((mx, my - 3, .3), (mx, my + 3, .3), C_HELP, W_HAIR))

    # --- 仕分けライン（手前：いちばん見える位置）---
    o.append(conveyor(96, 112, 128, axis='x', w=14, z=12))
    o.append(diverter(136, 112))
    o.append(diverter(180, 112))
    o.append(chute(138, 127, 24, w=13, z=12, drop=7))
    o.append(chute(182, 127, 24, w=13, z=12, drop=7))
    o.append(rollcage(137, 153))
    o.append(rollcage(181, 153))
    # 合流コンベヤ（ラック側から仕分けへ）
    o.append(conveyor(96, 74, 38, axis='y', w=14, z=12))

    # --- コンベヤ上の荷物 ---
    for i in range(7):
        o.append(f'<g class="palfv-pkg palfv-pkg-{i}">' +
                 case_box(99 + i * 3, 114.5, 12.4, s=8, h=6) + '</g>')

    # --- AGV（直線の通路を走る。車体の向きは進行方向と一致）---
    o.append('<g class="palfv-agv palfv-agv-0">' + agv(56, 28, axis='x', ident='a0') + '</g>')
    o.append('<g class="palfv-agv palfv-agv-1">' + agv(56, 98, axis='x', ident='a1') + '</g>')
    o.append('<g class="palfv-agv palfv-agv-2">' + agv(206, 44, axis='y', ident='a2') + '</g>')

    # --- 人物（設備と同じ床の上）---
    o.append(person(128, 96, pose='scan', facing='y'))     # 仕分けラインの検品
    o.append(person(166, 98, pose='stand', facing='y'))    # 仕分け作業
    o.append(person(74, 92, pose='point', facing='x'))     # 現場運営責任者
    o.append(person(196, 76, pose='scan', facing='x'))     # 出荷前の確認

    # --- 寸法線 ---
    o.append(dim((0, D, 0), (W, D, 0), off=11))
    o.append(dim((W, 0, 0), (W, D, 0), off=11))
    return ''.join(o)


# ============================================================
# 右：入出荷バース・輸配送・FDE・システム開発
# ============================================================
def right_cluster():
    """入出荷バース・輸配送・FDE・システム開発。
       左の建屋と同じ床・同じ視点の続きとして、画面右端へ見切れていく。"""
    o = []
    # 床は必要な範囲だけ（巨大な空白を作らない）
    o.append(plate(0, -52, 0, 236, 202, fill='#FDFDFE', stroke=C_STRUCT, w=W_STRUCT))
    o.append(grid_floor(0, -52, 236, 202, step=30))

    # --- 建屋端部とドック ---
    o.append(dock(14, 44, bays=3, bw=40, depth=22, h=13))
    for px in (14, 54, 94, 134):
        o.append(hbeam(px, 44, 0, 54, 'z', flange=5))
    # バース上屋の梁
    o.append(hbeam(14, 44, 54, 120, 'x', h=7, flange=5))

    # --- トラック（接車中と、車路を接近してくる1台）---
    # 1台はバースへ接車（y方向＝ドック面に正対）、1台は車路を走行
    o.append('<g class="palfv-truck palfv-truck-0">'
             + truck(22, -44, axis='y', length=74, cab=20, ident='t0') + '</g>')
    o.append('<g class="palfv-truck palfv-truck-1">'
             + truck(104, -44, axis='y', length=74, cab=20, ident='t1') + '</g>')

    # --- 車路（バース前の走行帯）---
    o.append(path3([(230, -26, .3), (30, -26, .3)], C_HELP, W_HELP, dash='7 6'))
    o.append(line((230, -12, .3), (30, -12, .3), C_HELP, W_HAIR, dash='4 7'))

    # --- 積み込みエリア（バースの手前）---
    o.append(rollcage(66, 38))
    o.append(rollcage(86, 38))
    o.append(person(106, 40, pose='scan', facing='x'))

    # --- FDE：現場でタブレットを見ながら作業者と話す ---
    o.append(box(142, 78, 0, 12, 9, 27, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    o.append(line((148, 78, 15), (148, 78, 23), C_INNER, W_HAIR))
    p = iso(148, 78, 21)
    o.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.4" fill="{RED}" class="palfv-ledp"/>')
    o.append(person(150, 96, pose='tablet', facing='y'))
    o.append(person(166, 98, pose='stand', facing='y'))

    # --- システム開発・物流管制 ---
    o.append(workstation(26, 96, mon=3))
    o.append(person(48, 120, pose='sit', facing='y'))
    o.append(workstation(96, 112, mon=2))
    o.append(person(112, 136, pose='sit', facing='y'))
    o.append(server_rack(186, 96))
    o.append(server_rack(202, 96))
    o.append(server_rack(218, 96))
    o.append(path3([(78, 118, .3), (182, 112, .3)], C_HELP, W_HAIR, dash='3 3'))

    o.append(dim((14, 150, 0), (134, 150, 0), off=11))
    return ''.join(o)


# ============================================================
# データの流れ（設備 → 取得 → 連携 → 統合 → 分析 → 現場改善）
#   意味のある設備同士だけを結ぶ。点と線をランダムに置かない。
# ============================================================
def data_network():
    """画面座標で直接描く（建屋の上を通る論理線）。"""
    lines = [
        # 左：仕分け設備 → 検品 → 倉庫管制へ
        ('L0', [(196, 468), (268, 430), (352, 402), (470, 362)]),
        # 左：AGV → 倉庫管制
        ('L1', [(128, 408), (232, 372), (352, 402)]),
        # 左：ラック（保管） → 倉庫管制
        ('L2', [(96, 318), (210, 330), (352, 402)]),
        # 中央：倉庫管制 → 右の統合基盤（中央は細く1本だけ）
        ('C0', [(352, 402), (560, 352), (742, 330)]),
        # 右：ドック／トラック → 統合基盤
        ('R0', [(1006, 236), (900, 272), (742, 330)]),
        # 右：FDE の端末 → 統合基盤
        ('R1', [(946, 388), (848, 356), (742, 330)]),
        # 右：統合基盤 → 管制モニタ（分析・可視化）
        ('R2', [(742, 330), (820, 392), (886, 452)]),
        # 右：管制 → 現場改善（左へ戻す）
        ('R3', [(886, 452), (980, 500), (1066, 470)]),
    ]
    o = []
    for name, pts in lines:
        d = 'M' + 'L'.join(f'{a} {b}' for a, b in pts)
        o.append(f'<path d="{d}" fill="none" stroke="{C_HELP}" stroke-width=".7" '
                 f'class="palfv-link palfv-draw" pathLength="1"/>')
        for (a, b) in pts:
            o.append(f'<circle cx="{a}" cy="{b}" r="1.6" fill="{C_EDGE}" class="palfv-node"/>')
    return ''.join(o), lines


def data_signals(lines):
    """データ信号。意味のある接続ラインの上だけを流す。赤は1本に限定。"""
    o = []
    for i, (name, pts) in enumerate(lines):
        d = 'M' + 'L'.join(f'{a} {b}' for a, b in pts)
        col = RED if name == 'C0' else '#9AA0A5'
        o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.2" '
                 f'stroke-linecap="round" pathLength="1" stroke-dasharray="0.04 0.96" '
                 f'class="palfv-sig palfv-sig-{i % 6}"/>')
    return ''.join(o)


# ============================================================
# 図面の注記（方位・縮尺・断面記号）— 技術図面としての体裁
# ============================================================
def annotations():
    o = []
    # 縮尺バー
    o.append('<g transform="translate(74 614)">'
             f'<path d="M0 0h72" stroke="{C_HELP}" stroke-width=".8"/>'
             f'<path d="M0 -4v8M24 -3v6M48 -3v6M72 -4v8" stroke="{C_HELP}" stroke-width=".7"/>'
             '</g>')
    # 断面記号（A-A）
    o.append(f'<g transform="translate(300 586)">'
             f'<path d="M0 0h46" stroke="{C_HELP}" stroke-width=".7" stroke-dasharray="9 4 2 4"/>'
             f'<path d="M0 0l0 -9l7 4z" fill="{C_HELP}"/>'
             f'<path d="M46 0l0 -9l-7 4z" fill="{C_HELP}"/></g>')
    # 方位（アイソメトリックの軸）
    o.append('<g transform="translate(1104 606)">'
             f'<path d="M0 0l26 15M0 0l-26 15M0 0v-26" stroke="{C_HELP}" stroke-width=".7" fill="none"/>'
             f'<circle r="2" fill="none" stroke="{C_HELP}" stroke-width=".7"/></g>')
    return ''.join(o)


# ============================================================
def build():
    net, lines = data_network()
    sig = data_signals(lines)

    body = []
    body.append('<defs>'
                '<linearGradient id="palfv-vfade" x1="0" y1="0" x2="0" y2="1">'
                '<stop offset="0" stop-color="#fff" stop-opacity=".55"/>'
                '<stop offset=".14" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset=".86" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity=".5"/>'
                '</linearGradient>'
                '<linearGradient id="palfv-centerfade" x1="0" x2="1">'
                '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset=".22" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset=".37" stop-color="#fff" stop-opacity=".93"/>'
                '<stop offset=".63" stop-color="#fff" stop-opacity=".93"/>'
                '<stop offset=".78" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
                '</linearGradient>'
                '</defs>')
    body.append(f'<rect width="{VB_W}" height="{VB_H}" fill="#fff"/>')

    # 遠景：図面の注記
    body.append(g('palfv-l-far', annotations(), ' opacity=".9"'))

    # 左クラスタ（ひとつの剛体としてまとめる＝床と設備と人がずれない）
    body.append(g('palfv-l-plant',
                  at(142, 128, 2.02, left_cluster()), ' opacity="1"'))

    # 右クラスタ
    body.append(g('palfv-l-panel',
                  at(1072, 214, 1.66, right_cluster()), ' opacity="1"'))

    # データの線と信号
    body.append(g('palfv-l-net', net, ' opacity=".9"'))
    body.append(g('palfv-l-sig', sig))

    # 中央を白へ抜く＋左右端のフェード
    body.append(f'<rect width="{VB_W}" height="{VB_H}" fill="url(#palfv-centerfade)" '
                f'class="palfv-centermask"/>')
    # 上下のごく淡いフェード（見切れを自然にする）
    body.append(f'<rect width="{VB_W}" height="{VB_H}" fill="url(#palfv-vfade)"/>')

    return ('<svg class="palfv__map" data-palfv-layers="1" '
            f'viewBox="0 0 {VB_W} {VB_H}" preserveAspectRatio="xMidYMid slice" '
            'aria-hidden="true" focusable="false">' + ''.join(body) + '</svg>')


if __name__ == '__main__':
    s = build()
    open('fv-map.svg', 'w', encoding='utf-8').write(s)
    print('bytes', len(s))
