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
from fv_zones import Zones

ZL = Zones()   # 左クラスタの床（独立した座標系）
ZR = Zones()   # 右クラスタの床（独立した座標系）
from fv_people import *

VB_W, VB_H = 1200, 680

# クラスタの配置（ここを正とし、データ線の座標もここから計算する）
LEFT_AT = (93, 133, 1.70)    # FIELD OPERATIONS
RIGHT_AT = (950, 110, 1.80)   # DIGITAL ENGINEERING


def LP(x, y, z=0.0):
    """左クラスタの世界座標 → SVG全体の座標"""
    a = iso(x, y, z)
    return (a[0] * LEFT_AT[2] + LEFT_AT[0], a[1] * LEFT_AT[2] + LEFT_AT[1])


def RP(x, y, z=0.0):
    """右クラスタの世界座標 → SVG全体の座標"""
    a = iso(x, y, z)
    return (a[0] * RIGHT_AT[2] + RIGHT_AT[0], a[1] * RIGHT_AT[2] + RIGHT_AT[1])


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
    """FIELD OPERATIONS：物流センターのカットアウェイ。

    床を3つの帯に分け、役割が重ならないようにする。
      帯1（y 6〜40）  保管ラックとピッキング通路
      帯2（y 44〜80） AGV・AMR の搬送通路（2レーン・一方通行）
      帯3（y 84〜130）自動仕分けライン（コンベヤ・ダイバータ・シュート・カゴ車）と出荷
    固定するのは建物・床・ラック・ソーター本体・コンベヤ本体・シュート・制御盤。
    動かすのは AGV と、コンベヤ上の荷物だけ。
    占有範囲は fv_zones に登録し、build 時に全周期で干渉を検証する。
    """
    Z = ZL
    Z.reset()
    o = []
    W, D, H = 230, 130, 46

    o.append(mark_draw(warehouse_frame(0, 0, W, D, H, bay=46), 'polygon'))

    # ---------------- 帯1：保管ラック ----------------
    o.append(rack(56, 6, bays=3, levels=4, bw=30, depth=12, lh=11))
    o.append(rack(56, 28, bays=3, levels=4, bw=30, depth=12, lh=11))
    Z.add('ラックA', 56, 6, 146, 18)
    Z.add('ラックB', 56, 28, 146, 40)
    o.append(person(104, 23, pose='scan', facing='y'))        # ピッキング通路
    Z.person('ピッキング作業者', 104, 23)

    # ---------------- 帯3：自動仕分けライン（固定） ----------------
    #   流れ：誘導コンベヤ（y方向・右端）→ 仕分けコンベヤ（-x方向）→ ダイバータ → シュート → カゴ車
    SX0, SX1, SY = 84, 210, 86           # 仕分けコンベヤ
    o.append(conveyor(196, 44, 42, axis='y', w=14, z=12))     # 誘導（帯2の右端より外）
    Z.add('誘導コンベヤ', 196, 44, 210, 86)
    o.append(conveyor(SX0, SY, SX1 - SX0, axis='x', w=14, z=12))
    Z.add('仕分けコンベヤ', SX0, SY, SX1, SY + 14)
    for dx in (150, 106):
        o.append(diverter(dx, SY))
        Z.add(f'ダイバータ{dx}', dx, SY, dx + 22, SY + 17)
        o.append(chute(dx + 2, SY + 15, 16, w=13, z=12, drop=7))
        Z.add(f'シュート{dx}', dx + 2, SY + 15, dx + 15, SY + 31)
        o.append(rollcage(dx + 1, SY + 32))
        Z.add(f'カゴ車{dx}', dx + 1, SY + 32, dx + 17, SY + 43)
    # 受け渡しコンベヤ（AGVレーンB → 仕分けの誘導側）
    o.append(conveyor(104, 78, 8, axis='y', w=12, z=12, legs=True))
    Z.add('受け渡しコンベヤ', 104, 78, 116, 86)

    # 仕分けラインの作業者（コンベヤの手前側に立つ）
    o.append(person(128, 108, pose='scan', facing='y'))
    Z.person('検品作業者', 128, 108)
    o.append(person(172, 108, pose='stand', facing='y'))
    Z.person('仕分け作業者', 172, 108)

    # ---------------- 出荷ヤード（建屋の外側：画面左下に出る帯） ----------------
    #   仕分け後のカゴ車を出荷待機させる場所。建屋の床（0〜130）の外に
    #   コンクリートのエプロンを伸ばし、そこに待機列と作業者を置く。
    o.append(plate(96, 130, 0, 150, 56, fill='#FDFDFE', stroke=C_EDGE, w=W_EDGE))
    o.append(grid_floor(96, 130, 150, 56, step=25))
    for ly in (152, 176):                      # 出荷レーンの区画線
        o.append(path3([(100, ly, .2), (242, ly, .2)], C_HELP, W_HAIR, dash='8 6'))
    for i in range(4):                         # 出荷待機のカゴ車
        o.append(rollcage(150 + i * 20, 138))
        Z.add(f'出荷待機{i}', 150 + i * 20, 138, 166 + i * 20, 149)
    for i in range(4):                         # 搬送用コンテナの段積み
        o.append(case_box(156 + i * 10, 160, 0, s=9, h=7))
        o.append(case_box(156 + i * 10, 160, 7, s=9, h=7))
    Z.add('出荷コンテナ', 156, 160, 195, 167)
    o.append(person(238, 146, pose='scan', facing='y'))     # 出荷検品
    Z.person('出荷検品', 238, 146)
    o.append(person(134, 162, pose='point', facing='x'))    # 現場運営責任者
    Z.person('現場運営責任者', 134, 162)
    o.append(dim((96, 190, 0), (246, 190, 0), off=8))

    # ---------------- 出荷エリア（帯3の左側） ----------------
    o.append(rollcage(38, 104))
    o.append(rollcage(58, 104))
    Z.add('出荷カゴ車1', 38, 104, 54, 115)
    Z.add('出荷カゴ車2', 58, 104, 74, 115)
    for i in range(3):
        o.append(case_box(40 + i * 9, 120, 0, s=8, h=6))
    Z.add('出荷ケース', 40, 120, 66, 127)
    o.append(person(76, 120, pose='stand', facing='x'))       # 出荷準備
    Z.person('出荷準備', 76, 120)

    # ---------------- コンベヤ上の荷物（-x へ流れる） ----------------
    #   7個とも同じ地点から流し、時間差（CSSのdelay）だけで間隔をつくる。
    #   位置と時間の両方をずらすと、端で搬送面からはみ出すため。
    for i in range(7):
        o.append(f'<g class="palfv-pkg palfv-pkg-{i}">' +
                 case_box(200, SY + 4, 12.4, s=8, h=6) + '</g>')
    Z.carry('仕分けライン上の荷物', 200, SY + 4, 208, SY + 4 + 8 * .78, dx=-112,
            inside=(SX0, SY, SX1, SY + 14))

    # ---------------- 帯2：AGV 搬送通路 ----------------
    LA_Y, LB_Y = 46, 64                       # レーンA（+x・積載）／レーンB（+x・受け渡し）
    for ly, lab in ((LA_Y + 6.5, 'A'), (LB_Y + 6.5, 'B')):
        o.append(path3([(6, ly, .3), (188, ly, .3)], C_INNER, W_HELP, dash='7 5',
                       cls='palfv-route'))
        # レーンの縁（走行帯が床の上で認識できるようにする）
        for e in (-6.5, 6.5):
            o.append(line((6, ly + e, .3), (188, ly + e, .3), C_HELP, W_HAIR, dash='3 6'))
        for mx in (40, 80, 120, 160):
            o.append(line((mx - 3.5, ly, .3), (mx + 3.5, ly, .3), C_INNER, W_HAIR))
    AGV_X0, AGV_DX = 8, 164
    o.append('<g class="palfv-agv palfv-agv-0">' + agv(AGV_X0, LA_Y, axis='x', ident='a0') + '</g>')
    o.append('<g class="palfv-agv palfv-agv-1">' + agv(AGV_X0, LA_Y, axis='x', ident='a1') + '</g>')
    o.append('<g class="palfv-agv palfv-agv-2">' + agv(AGV_X0, LB_Y, axis='x', load=False, ident='a2') + '</g>')
    Z.move('AGV-0', AGV_X0, LA_Y, AGV_X0 + 20, LA_Y + 13, dx=AGV_DX, dur=11.0, phase=0.0)
    Z.move('AGV-1', AGV_X0, LA_Y, AGV_X0 + 20, LA_Y + 13, dx=AGV_DX, dur=11.0, phase=5.5)   # 負のdelayで半周期ずらす
    # レーンBのAGVは受け渡し位置（x=170付近）でいったん停止してから抜ける
    Z.move('AGV-2', AGV_X0, LB_Y, AGV_X0 + 20, LB_Y + 13, dx=AGV_DX, dur=13.5, phase=2.0,
           hold=(0.40, 0.55, 0.45))

    # ---------------- 寸法線 ----------------
    o.append(dim((0, D, 0), (W, D, 0), off=11))
    o.append(dim((W, 0, 0), (W, D, 0), off=11))
    return ''.join(o)


# ============================================================
# 右：DIGITAL ENGINEERING
#   現場（FDE・設備）→ 開発（エンジニア・モニタ）→ データ可視化 を
#   ひとつの床の上につなげて見せる。
# ============================================================
def right_cluster():
    """DIGITAL ENGINEERING：現場に入り込むFDEと、仕組みをつくる開発。

      手前側（y 0〜80）   小規模な現場：コンベヤ・ダイバータ・AGV・センサ柱・
                          タブレットを持つFDE・現場作業者
      奥側（y 96〜190）   開発／監視エリア：倉庫レイアウトを映すモニタ、
                          稼働情報のボード、エッジサーバ、エンジニア
      両者はデータ線で結ぶ（設備 → 収集ノード → 画面）。
    """
    Z = ZR
    Z.reset()
    o = []
    o.append(plate(0, -14, 0, 236, 208, fill='#FDFDFE', stroke=C_STRUCT, w=W_STRUCT))
    o.append(grid_floor(0, -14, 236, 208, step=30))

    # ---------------- SCENE 01：FDEが現場に立つ ----------------
    o.append(conveyor(10, 14, 76, axis='x', w=13, z=12))
    Z.add('現場コンベヤ', 10, 14, 86, 27)
    o.append(diverter(52, 14, w=13))
    Z.add('現場ダイバータ', 52, 14, 74, 31)
    for i in range(4):
        o.append(f'<g class="palfv-pkg2 palfv-pkg2-{i}">' +
                 case_box(16, 17.5, 12.4, s=7, h=5) + '</g>')
    Z.carry('現場ライン上の荷物', 16, 17.5, 23, 17.5 + 7 * .78, dx=62,
            inside=(10, 14, 86, 27))

    # センサ柱（カメラ・スキャナ）
    o.append(box(96, 10, 0, 5, 5, 34, stroke=C_STRUCT, w=W_INNER, top=C_FILL, left=C_FILL2))
    o.append(box(93, 9, 34, 11, 7, 6, stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
    _p = iso(93, 16, 36)
    o.append(f'<circle cx="{_p[0]:.2f}" cy="{_p[1]:.2f}" r="1.5" fill="{RED}" class="palfv-ledp"/>')
    Z.add('センサ柱', 93, 9, 104, 16)

    # 現場のAGV（1レーン・一方通行）
    o.append(path3([(6, 52, .3), (118, 52, .3)], C_INNER, W_HELP, dash='7 5', cls='palfv-route'))
    for e in (-6.5, 6.5):
        o.append(line((6, 52 + e, .3), (118, 52 + e, .3), C_HELP, W_HAIR, dash='3 6'))
    o.append('<g class="palfv-agv palfv-agv-3">' + agv(8, 45, axis='x', ident='a3') + '</g>')
    Z.move('右AGV', 8, 45, 28, 58, dx=86, dur=12.0, phase=1.0)

    # FDE（タブレット）と現場作業者
    o.append(person(62, 70, pose='tablet', facing='y'))
    Z.person('FDE', 62, 70)
    o.append(person(80, 72, pose='stand', facing='y'))
    Z.person('現場作業者', 80, 72)

    # 受入・出荷の仮置き（現場側の手前）
    o.append(rollcage(10, 66))
    o.append(rollcage(28, 66))
    Z.add('仮置きカゴ車', 10, 66, 44, 77)

    # 現場と開発の境（低い間仕切り）
    o.append(path3([(0, 88, 0), (236, 88, 0)], C_HELP, W_HAIR, dash='10 6'))

    # ---------------- SCENE 02：仕組みをつくる ----------------
    o.append(workstation(120, 100, mon=3))
    Z.add('開発デスク1', 120, 100, 160, 118)
    o.append(person(140, 126, pose='sit', facing='y'))
    Z.person('システムエンジニア1', 140, 126)
    o.append(workstation(120, 146, mon=2))
    Z.add('開発デスク2', 120, 146, 160, 164)
    o.append(person(140, 172, pose='sit', facing='y'))
    Z.person('システムエンジニア2', 140, 172)
    o.append(person(100, 132, pose='point', facing='x'))
    Z.person('開発リード', 100, 132)

    o.append(server_rack(196, 100))
    o.append(server_rack(210, 100))
    Z.add('エッジサーバ', 196, 100, 221, 114)

    # ---------------- SCENE 03：データが現場改善につながる ----------------
    # 稼働ボード（自立パネル）：仕分け実績・作業進捗・AGV稼働を現場で共有する
    #   面は x–z 平面にあるので、中身も世界座標のまま描く（画面座標で描くと歪む）
    BX, BY, BZ, BW, BH = 52, 120, 16, 30, 22
    o.append(box(BX + 13, BY + 2, 0, 4, 4, BZ, stroke=C_EDGE, w=W_INNER,
                 top=C_FILL, left=C_FILL2))                      # 支柱
    o.append(line((BX + 9, BY + 4, 0), (BX + 21, BY + 4, 0), C_EDGE, W_INNER))   # 台座
    o.append(poly([(BX, BY, BZ), (BX + BW, BY, BZ),
                   (BX + BW, BY, BZ + BH), (BX, BY, BZ + BH)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
    o.append(line((BX + 1.5, BY, BZ + BH - 3.4), (BX + BW - 1.5, BY, BZ + BH - 3.4),
                  C_INNER, W_HAIR))                              # 見出し罫
    for k in range(4):                                           # 稼働バー
        zz = BZ + BH - 6.6 - k * 3.2
        o.append(line((BX + 2.6, BY, zz), (BX + BW - 2.6, BY, zz), C_HELP, W_EDGE))
        o.append(f'<g class="palfv-bar palfv-bar-{k}">'
                 + line((BX + 2.6, BY, zz), (BX + 2.6 + (BW - 5.2) * .55, BY, zz),
                        C_EDGE, W_EDGE) + '</g>')
    o.append(path3([(BX + 2.6, BY, BZ + 2.4), (BX + 8, BY, BZ + 4.4),
                    (BX + 13.5, BY, BZ + 3.4), (BX + 19, BY, BZ + 5.6),
                    (BX + BW - 2.6, BY, BZ + 4.9)],
                   RED, W_INNER, cls='palfv-trend'))
    Z.add('稼働ボード', BX, BY, BX + BW, BY + 6)
    o.append(person(40, 128, pose='stand', facing='x'))
    Z.person('改善の確認', 40, 128)

    # 設備 → 収集ノード → 画面（意味のある線だけ）
    HUB = iso(108, 74, 52)
    o.append(f'<circle cx="{HUB[0]:.2f}" cy="{HUB[1]:.2f}" r="3.4" fill="none" '
             f'stroke="{C_EDGE}" stroke-width=".8" class="palfv-hub"/>')
    for (sx_, sy_, sz_, cls_) in ((60, 20, 14, 'sorter'), (96, 12, 40, 'sensor'),
                                  (40, 50, 7, 'agv'), (64, 70, 17, 'tablet')):
        _s = iso(sx_, sy_, sz_)
        o.append(f'<path d="M{_s[0]:.2f} {_s[1]:.2f}Q{(_s[0]+HUB[0])/2:.2f} '
                 f'{min(_s[1],HUB[1])-9:.2f} {HUB[0]:.2f} {HUB[1]:.2f}" fill="none" '
                 f'stroke="{C_HELP}" stroke-width=".6" pathLength="1" '
                 f'class="palfv-feed palfv-feed-{cls_}"/>')
    for (tx_, ty_, tz_, cls_) in ((132, 101, 30, 'mon1'), (132, 147, 30, 'mon2'), (62, 120, 36, 'board')):
        _t = iso(tx_, ty_, tz_)
        o.append(f'<path d="M{HUB[0]:.2f} {HUB[1]:.2f}Q{(_t[0]+HUB[0])/2:.2f} '
                 f'{min(_t[1],HUB[1])-9:.2f} {_t[0]:.2f} {_t[1]:.2f}" fill="none" '
                 f'stroke="{C_HELP}" stroke-width=".6" pathLength="1" '
                 f'class="palfv-feed palfv-feed-{cls_}"/>')

    o.append(dim((0, 194, 0), (120, 194, 0), off=11))
    return ''.join(o)


# ============================================================
# データの流れ（設備 → 取得 → 連携 → 統合 → 分析 → 現場改善）
#   意味のある設備同士だけを結ぶ。点と線をランダムに置かない。
# ============================================================
def data_network():
    """現場とシステムを結ぶ線。クラスタの実際の設備位置から座標を計算する。
       意味のある設備同士だけを結び、点と線をランダムに置かない。"""
    def mid(a, b, lift=26):
        return ((a[0] + b[0]) / 2, min(a[1], b[1]) - lift)

    rack = LP(101, 22, 42)        # 保管ラック上部
    sorter = LP(147, 93, 20)      # 仕分けコンベヤ
    agv = LP(90, 52, 8)           # AGV 通路
    hub = RP(108, 74, 52)         # 右：収集ノード
    mon = RP(132, 101, 30)        # 右：開発モニタ
    field = RP(60, 40, 18)        # 右：現場設備

    lines = [
        ('L0', [rack, mid(rack, sorter, 18), sorter]),                 # 出庫指示 → 仕分け
        ('L1', [agv, mid(agv, sorter, 14), sorter]),                   # 搬送実績 → 仕分け
        ('C0', [sorter, mid(sorter, hub, 54), hub]),                   # 現場データ → システム（赤）
        ('R0', [field, mid(field, hub, 16), hub]),                     # 現場設備 → 収集
        ('R1', [hub, mid(hub, mon, 14), mon]),                         # 収集 → 可視化
        ('R2', [mon, mid(mon, agv, 72), agv]),                         # 改善の反映 → 現場
    ]
    o = []
    for name, pts in lines:
        d = 'M%.1f %.1f' % pts[0] + ''.join('L%.1f %.1f' % p for p in pts[1:])
        o.append(f'<path d="{d}" fill="none" stroke="{C_HELP}" stroke-width=".7" '
                 f'class="palfv-link palfv-draw" pathLength="1"/>')
        for (a, b) in (pts[0], pts[-1]):
            o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="1.8" fill="{C_EDGE}" class="palfv-node"/>')
    return ''.join(o), lines


def data_signals(lines):
    """データ信号。意味のある接続ラインの上だけを流す。赤は1本に限定。"""
    o = []
    for i, (name, pts) in enumerate(lines):
        d = 'M%.1f %.1f' % pts[0] + ''.join('L%.1f %.1f' % p for p in pts[1:])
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
                  at(*LEFT_AT, left_cluster()), ' opacity="1"'))

    # 右クラスタ
    body.append(g('palfv-l-panel',
                  at(*RIGHT_AT, right_cluster()), ' opacity="1"'))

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
