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

# 図形から計算したモーションCSS。build() のたびに作り直し、
# build_fv_blueprint.py が fv_anim.css() の後ろへ足す。
# （SMIL の <animateMotion> は CSS の animation:none で止められないため、
#   停止ボタン・prefers-reduced-motion・画面外停止が効くように CSS で動かす）
EXTRA_CSS = []

# クラスタの配置（ここを正とし、データ線の座標もここから計算する）
LEFT_AT = (93, 133, 1.70)    # FIELD OPERATIONS
RIGHT_AT = (892, 132, 2.06)   # DIGITAL ENGINEERING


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

    床を4つの帯に分け、役割と「画面上の高さ」が重ならないようにする。
      帯1（y 6〜40）   保管ラックとピッキング通路
      帯2（y 44〜57）  AGV・AMR の搬送通路（1本・一方通行）
      帯3（y 94〜137）自動仕分けライン（コンベヤ・ダイバータ・シュート・カゴ車）
      帯4（y 142〜）  出荷ヤード（建屋の外）

    ===== LEFT-LANE v4：AGVとソーターの画面上の重なりを解消 =====
    旧版は帯2が y44〜80 の2レーン・AGV3台で、
      ・レーンB用の受け渡しコンベヤ（104,78）
      ・誘導コンベヤ（196,44〜86）
    が AGV レーンの真上に投影され、画面上で 329px 重なっていた
    （床面だけを見る fv_zones では検出できない種類の重なり）。
    v4 では
      ・レーンを1本（y 44〜57）に統合し、受け渡しコンベヤを廃止
      ・仕分けラインを y 86 → 94 へ前へ出し、建屋の奥行を 130 → 142 に拡張
      ・AGVの走行距離を 164 → 140 に短縮（誘導コンベヤの手前で止める）
      ・AGVを3台 → 2台（動きの量を減らす）
      ・通路に進行方向の矢印を入れ、一方通行であることを読めるようにする
    検証は tools/fv_pixcheck.py（実際に描画してピクセルの重なりを数える）。
    """
    Z = ZL
    Z.reset()
    o = []
    W, D, H = 230, 142, 46

    # ---------------- 車両ヤード（建屋の背面：入出荷トラック） ----------------
    #   ===== LEFT-YARD v1 =====
    #   入荷 → 保管 → 搬送 → 仕分け → 出荷 の流れの「入口」を足す。
    #   画面では中央のコピー寄りに出るため、左右の背景が中央へ届く効果もある（§04）。
    #   建屋の柱より奥にあるので、warehouse_frame より先に描いて奥に回す。
    o.append(plate(126, -78, 0, 116, 74, fill='#FDFDFE', stroke=C_HELP, w=W_HAIR))
    o.append(grid_floor(126, -78, 116, 74, step=24))
    for vy in (-54, -28):                       # 車両レーンの区画線
        o.append(line((128, vy, .2), (240, vy, .2), C_INNER, W_HAIR, dash='8 6'))
    o.append(truck(150, -62, axis='y', length=54, cab=18, h=22))
    Z.add('入荷トラック', 150, -62, 172, -8)
    o.append(rollcage(196, -34, small=True))
    o.append(rollcage(210, -34, small=True))
    Z.add('荷降ろしカゴ車', 196, -34, 222, -25)
    o.append(person(188, -14, pose='clipboard', facing='x'))   # 入荷受付
    Z.person('入荷受付', 188, -14)

    o.append(mark_draw(warehouse_frame(0, 0, W, D, H, bay=46, tone='quiet'), 'polygon'))

    # ---------------- 帯1：保管ラック ----------------
    o.append(rack(56, 6, bays=3, levels=4, bw=30, depth=12, lh=11))
    o.append(rack(56, 28, bays=3, levels=4, bw=30, depth=12, lh=11))
    Z.add('ラックA', 56, 6, 146, 18)
    Z.add('ラックB', 56, 28, 146, 40)
    o.append(person(104, 23, pose='scan', facing='y'))        # ピッキング通路
    Z.person('ピッキング作業者', 104, 23)

    # ---------------- 帯3：自動仕分けライン（固定） ----------------
    #   流れ：誘導コンベヤ（y方向・右端）→ 仕分けコンベヤ（-x方向）→ ダイバータ → シュート → カゴ車
    #   palfv-sortline でまとめる：AGVと画面上で重なっていないかを
    #   このクラス単位でピクセル比較して検証するため（tools/fv_pixcheck.py）。
    SX0, SX1, SY = 84, 210, 94           # 仕分けコンベヤ
    _s = []
    _s.append(conveyor(196, 46, 48, axis='y', w=14, z=12))    # 誘導（AGV通路の右端より外）
    Z.add('誘導コンベヤ', 196, 46, 210, 94)
    _s.append(conveyor(SX0, SY, SX1 - SX0, axis='x', w=14, z=12))
    Z.add('仕分けコンベヤ', SX0, SY, SX1, SY + 14)
    for dx in (150, 106):
        _s.append(diverter(dx, SY))
        Z.add(f'ダイバータ{dx}', dx, SY, dx + 22, SY + 17)
        _s.append(chute(dx + 2, SY + 15, 16, w=13, z=12, drop=7))
        Z.add(f'シュート{dx}', dx + 2, SY + 15, dx + 15, SY + 31)
        _s.append(rollcage(dx + 1, SY + 32))
        Z.add(f'カゴ車{dx}', dx + 1, SY + 32, dx + 17, SY + 43)
    o.append('<g class="palfv-sortline">' + ''.join(_s) + '</g>')

    # 仕分けラインの作業者（コンベヤの手前側に立つ）
    o.append(person(128, 116, pose='scan', facing='y'))
    Z.person('検品作業者', 128, 116)
    o.append(person(172, 116, pose='stand', facing='y'))
    Z.person('仕分け作業者', 172, 116)

    # ---------------- 出荷ヤード（建屋の外側：画面左下に出る帯） ----------------
    #   仕分け後のカゴ車を出荷待機させる場所。建屋の床（0〜142）の外に
    #   コンクリートのエプロンを伸ばし、そこに待機列と作業者を置く。
    o.append(plate(96, 142, 0, 150, 56, fill='#FDFDFE', stroke=C_EDGE, w=W_EDGE))
    o.append(grid_floor(96, 142, 150, 56, step=25))
    for ly in (164, 188):                      # 出荷レーンの区画線
        o.append(path3([(100, ly, .2), (242, ly, .2)], C_HELP, W_HAIR, dash='8 6'))
    for i in range(4):                         # 出荷待機のカゴ車
        o.append(rollcage(150 + i * 20, 150))
        Z.add(f'出荷待機{i}', 150 + i * 20, 150, 166 + i * 20, 161)
    for i in range(4):                         # 搬送用コンテナの段積み
        o.append(case_box(156 + i * 10, 172, 0, s=9, h=7))
        o.append(case_box(156 + i * 10, 172, 7, s=9, h=7))
    Z.add('出荷コンテナ', 156, 172, 195, 179)
    o.append(person(238, 158, pose='scan', facing='y'))     # 出荷検品
    Z.person('出荷検品', 238, 158)
    o.append(person(134, 174, pose='point', facing='x'))    # 現場運営責任者
    Z.person('現場運営責任者', 134, 174)
    o.append(dim((96, 202, 0), (246, 202, 0), off=8))

    # ---------------- 出荷エリア（帯3の左側） ----------------
    o.append(rollcage(38, 112))
    o.append(rollcage(58, 112))
    Z.add('出荷カゴ車1', 38, 112, 54, 123)
    Z.add('出荷カゴ車2', 58, 112, 74, 123)
    for i in range(3):
        o.append(case_box(40 + i * 9, 128, 0, s=8, h=6))
    Z.add('出荷ケース', 40, 128, 66, 135)
    o.append(person(76, 128, pose='stand', facing='x'))       # 出荷準備
    Z.person('出荷準備', 76, 128)

    # ---------------- コンベヤ上の荷物（-x へ流れる） ----------------
    #   7個とも同じ地点から流し、時間差（CSSのdelay）だけで間隔をつくる。
    #   位置と時間の両方をずらすと、端で搬送面からはみ出すため。
    for i in range(7):
        o.append(f'<g class="palfv-pkg palfv-pkg-{i}">' +
                 case_box(200, SY + 4, 12.4, s=8, h=6) + '</g>')
    Z.carry('仕分けライン上の荷物', 200, SY + 4, 208, SY + 4 + 8 * .78, dx=-112,
            inside=(SX0, SY, SX1, SY + 14))

    # ---------------- 帯2：AGV 搬送通路（1本・一方通行） ----------------
    LA_Y = 44                                 # 車体の占有は y 44〜57
    ly = LA_Y + 6.5                           # 通路の中心線
    o.append(path3([(6, ly, .3), (182, ly, .3)], C_INNER, W_HELP, dash='7 5',
                   cls='palfv-route'))
    for e in (-6.5, 6.5):                     # 走行帯の縁（床の上で通路と分かるように）
        o.append(line((6, ly + e, .3), (182, ly + e, .3), C_HELP, W_HAIR, dash='3 6'))
    for mx in (36, 72, 108, 144, 176):        # 進行方向の矢印（+x の一方通行）
        o.append(path3([(mx - 5, ly - 4, .3), (mx, ly, .3), (mx - 5, ly + 4, .3)],
                       C_INNER, W_HAIR))
    AGV_X0, AGV_DX = 8, 140
    o.append('<g class="palfv-agv palfv-agv-0">' + agv(AGV_X0, LA_Y, axis='x', ident='a0') + '</g>')
    o.append('<g class="palfv-agv palfv-agv-1">' + agv(AGV_X0, LA_Y, axis='x', ident='a1') + '</g>')
    Z.move('AGV-0', AGV_X0, LA_Y, AGV_X0 + 20, LA_Y + 13, dx=AGV_DX, dur=12.0, phase=0.0)
    Z.move('AGV-1', AGV_X0, LA_Y, AGV_X0 + 20, LA_Y + 13, dx=AGV_DX, dur=12.0, phase=6.0)   # 負のdelayで半周期ずらす

    # ---------------- 寸法線 ----------------
    o.append(dim((0, D, 0), (W, D, 0), off=11))
    o.append(dim((W, 0, 0), (W, D, 0), off=11))
    return ''.join(o)


def field_terminal(x, y, *, w=11, d=8, h=15):
    """現場に据え置く作業端末。台・傾いた画面・読み取り部まで描く。
       「仕組みが現場で実際に使われている」ことを示す小物。"""
    o = ['<g>']
    o.append(box(x + 2, y + 1.5, 0, w - 4, d - 3, h - 5,
                 stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
    o.append(plate(x, y, h - 5, w, d, fill=C_FILL, stroke=C_EDGE, w=W_EDGE))
    # 画面（x–z 平面・やや起こした面として扱う）
    o.append(poly([(x + 1, y + 1, h - 4), (x + w - 1, y + 1, h - 4),
                   (x + w - 1, y + 1, h + 5), (x + 1, y + 1, h + 5)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
    for k in range(3):
        zz = h - 1.4 + k * 2.1
        o.append(line((x + 2, y + 1, zz), (x + w - 2 - k * 2.4, y + 1, zz), C_HELP, W_HAIR))
    p_ = iso(x + w - 2.4, y + 1, h + 3.4)
    o.append(f'<circle cx="{p_[0]:.2f}" cy="{p_[1]:.2f}" r="1.1" fill="{RED}" '
             f'class="palfv-ledp"/>')
    o.append('</g>')
    return ''.join(o)


def ops_board(PX, PY, PZ, PW, PH):
    """運用モニタ（大型）。画面の中身は『左の物流センターの平面図』そのもの。

    ===== RIGHT-HERO v1 =====
    旧版の稼働ボードは罫線だけの白い板で、何の画面か分からなかった。
    ここでは左クラスタ（保管ラック・搬送通路・仕分けライン）を真上から見た
    レイアウト図を描き、搬送経路の上を現在地の点が流れる。
    左で動いている AGV と、右の画面に出ている点が同じものだと読める。
    面は x–z 平面にあるので、中身も世界座標のまま描く（画面座標で描くと歪む）。
    """
    o = ['<g>']
    # 支柱と台座
    for sx_ in (PX + 14, PX + PW - 19):
        o.append(box(sx_, PY + 1.5, 0, 5, 5, PZ, stroke=C_EDGE, w=W_INNER,
                     top=C_FILL, left=C_FILL2))
        o.append(line((sx_ - 3, PY + 4, 0), (sx_ + 8, PY + 4, 0), C_EDGE, W_INNER))
    # 筐体と画面
    o.append(poly([(PX, PY, PZ), (PX + PW, PY, PZ),
                   (PX + PW, PY, PZ + PH), (PX, PY, PZ + PH)],
                  fill='#FFFFFF', stroke=C_STRUCT, w=W_EDGE))
    o.append(poly([(PX + 2, PY, PZ + 2), (PX + PW - 2, PY, PZ + 2),
                   (PX + PW - 2, PY, PZ + PH - 2), (PX + 2, PY, PZ + PH - 2)],
                  fill=C_FILL2, stroke=C_INNER, w=W_HAIR))
    # 見出し罫（1本だけ。何本も引くとスライドの表紙に見える）
    hz = PZ + PH - 5.6
    o.append(line((PX + 4, PY, hz), (PX + PW - 4, PY, hz), C_INNER, W_HAIR))
    o.append(line((PX + 4, PY, hz + 2.4), (PX + 22, PY, hz + 2.4), C_EDGE, W_INNER))

    # --- 画面の中身：倉庫レイアウト（平面図）---
    #   ラックは「縦長の列」として描く。横長の帯を並べると文章の行に見えてしまう。
    def S(u, v):
        """画面内の相対座標（u:左右 0〜1／v:上下 0〜1）→ 世界座標"""
        return (PX + 5 + u * (PW - 10), PY, PZ + 4 + (1 - v) * (PH - 12))

    def srect(u0, v0, u1, v1, fill=C_FILL, stroke=C_EDGE, w=W_HAIR):
        return poly([S(u0, v0), S(u1, v0), S(u1, v1), S(u0, v1)],
                    fill=fill, stroke=stroke, w=w)

    o.append(srect(0, 0, 1, 1, fill='#FFFFFF', stroke=C_HELP, w=W_HAIR))
    # 入荷バース（上辺）
    for k in range(3):
        o.append(srect(.10 + k * .20, .03, .24 + k * .20, .09, fill=C_FILL2, stroke=C_HELP))
    # 保管ラック（3ブロック × 3列・細い縦長）と通路
    #   太い帯を数本並べると棒グラフに見えるので、実際のラック列のように細く多くする。
    for bi in range(3):
        u0 = .10 + bi * .27
        for k in range(3):
            o.append(srect(u0 + k * .055, .17, u0 + k * .055 + .036, .60))
        if bi < 2:
            o.append(line(S(u0 + .215, .15), S(u0 + .215, .62), C_HELP, W_HAIR, dash='2 2'))
    # 仕分けライン（下辺寄り）とシュート
    o.append(srect(.06, .74, .94, .80, stroke=C_EDGE, w=W_INNER))
    for k in range(5):
        uu = .14 + k * .17
        o.append(line(S(uu, .80), S(uu, .88), C_HELP, W_HAIR))
    # 出荷ヤード（下辺）
    for k in range(2):
        o.append(srect(.10 + k * .42, .91, .46 + k * .42, .97, fill=C_FILL2, stroke=C_HELP))
    # 搬送通路（AGVの経路）：右を下り、仕分け手前の通路を左へ
    route = [S(.95, .12), S(.95, .67), S(.06, .67)]
    d = 'M%.2f %.2f' % iso(*route[0]) + ''.join('L%.2f %.2f' % iso(*p_) for p_ in route[1:])
    o.append(f'<path d="{d}" fill="none" stroke="{C_STRUCT}" stroke-width=".7" '
             f'stroke-dasharray="3 2"/>')
    # 搬送の向き（矢印）
    for (uu, vv) in ((.95, .36), (.60, .67), (.24, .67)):
        if uu == .95:
            o.append(path3([S(uu - .03, vv - .04), S(uu, vv), S(uu + .03, vv - .04)],
                           C_EDGE, W_HAIR))
        else:
            o.append(path3([S(uu + .035, vv - .035), S(uu, vv), S(uu + .035, vv + .035)],
                           C_EDGE, W_HAIR))
    # 経路上を流れる現在地（左で走っている AGV と対応する）
    #   SMIL（animateMotion）ではなく CSS で動かす。
    #   SMIL は CSS の animation:none で止まらないため、停止ボタン・
    #   prefers-reduced-motion・画面外での停止が効かなくなる。
    #   経路は折れ線なので、頂点を keyframe にすれば CSS で正確に再現できる。
    p0, p1, p2 = (iso(*q) for q in route)
    L1 = ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2) ** .5
    L2 = ((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2) ** .5
    t1 = L1 / (L1 + L2) * 100 if (L1 + L2) else 50
    EXTRA_CSS.append(
        '\n/* --- D. 運用モニタの中：搬送経路の上を現在地が流れる（左のAGVと対応） --- */\n'
        '@keyframes palfv-opsdot{'
        f'0%{{transform:translate(0,0)}}'
        f'{t1:.1f}%{{transform:translate({p1[0]-p0[0]:.2f}px,{p1[1]-p0[1]:.2f}px)}}'
        f'100%{{transform:translate({p2[0]-p0[0]:.2f}px,{p2[1]-p0[1]:.2f}px)}}'
        '}\n'
        '.palfv .palfv-opsdot-0{animation:palfv-opsdot 12s 0s linear infinite}\n'
        '.palfv .palfv-opsdot-1{animation:palfv-opsdot 12s -6s linear infinite}\n')
    for k in (0, 1):
        o.append(f'<circle cx="{p0[0]:.2f}" cy="{p0[1]:.2f}" r="1.6" fill="{RED}" '
                 f'class="palfv-mapdot palfv-opsdot palfv-opsdot-{k}"/>')
    o.append('</g>')
    return ''.join(o)


# ============================================================
# 右：DIGITAL ENGINEERING
#   「現場で動いている仕組みを、技術者が設計し、運用している」
#   主役を2つに絞る：① 倉庫レイアウトを映す大型の運用モニタ
#                     ② その前で手を動かしている技術者
#   脇役は、その仕組みが実際に使われている現場（搬送ライン・端末・FDE）。
# ============================================================
def right_cluster():
    """DIGITAL ENGINEERING：現場で使われる仕組みをつくり、動かし続ける。

    ===== RIGHT-REDESIGN v2 =====
    旧版の問題（実測・観察）
      ・床板 plate(0,-14,236,208) が太い構造線で描かれ、最大面積の要素になっていた
      ・手前のおよそ6割が無人。何も起きていない床だけが残っていた
      ・主役が不在。小さなデスク2台・サーバ2本・罫線だけの白い板が点在していた
      ・稼働ボードは中身がなく「何の画面か分からない」
    v2 の方針
      ・主役① 大型の運用モニタ：中身は左の物流センターの平面図そのもの。
               搬送経路の上を現在地の点が流れ、左のAGVと対応する
      ・主役② その前に立つ技術者と、手前の開発デスク2台
      ・脇役  現場側（搬送ライン・センサ柱・現場端末・FDE・現場作業者・AGV1台）を
               手前左に寄せ、中央のコピー側へ床と主線を届かせる（§04）
      ・床は太い外形線をやめ、グリッドと区画の薄線だけにする
      ・動きは増やさない（AGV1台／荷物4個／画面内の点2つ／データ線）
    """
    Z = ZR
    Z.reset()
    o = []

    # ---------------- 床（太い外形線はやめ、区画の床版で示す） ----------------
    #   旧版は太い構造線で囲んだ大きな床板が最大面積の要素になり、
    #   手前のおよそ6割が「何も起きていない床」として残っていた。
    FW, FD = 230, 196
    o.append(grid_floor(0, 0, FW, FD, step=28))
    o.append(plate(62, 4, 0, 158, 84, fill='#FDFDFE', stroke=C_HELP, w=W_HAIR))     # 開発・運用
    o.append(plate(36, 98, 0, 122, 86, fill='#FDFDFE', stroke=C_HELP, w=W_HAIR))    # 現場
    o.append(plate(152, 116, 0, 84, 50, fill='#FDFDFE', stroke=C_HELP, w=W_HAIR))   # 検証ベンチ

    # ---------------- 主役①：大型の運用モニタ ----------------
    PX, PY, PZ, PW, PH = 70, 14, 20, 76, 46
    o.append(ops_board(PX, PY, PZ, PW, PH))
    Z.add('運用モニタ', PX, PY, PX + PW, PY + 6)

    # ---------------- 主役②：画面の前の技術者 ----------------
    o.append(person(96, 32, pose='point', facing='x'))
    Z.person('システムエンジニア', 96, 32)
    o.append(person(122, 36, pose='stand', facing='y'))
    Z.person('データエンジニア', 122, 36)

    # ---------------- 開発デスク（大画面に向かって横並び） ----------------
    #   以前は手前と奥に1台ずつ離して置いていたため、
    #   机・人・サーバがそれぞれ無関係に点在して見えていた。
    #   大画面に正対する一列にまとめ、「同じ画面を見て仕事をしている」形にする。
    o.append(workstation(78, 56, mon=3))
    Z.add('開発デスク1', 78, 56, 118, 74)
    o.append(person(98, 82, pose='sit', facing='y'))
    Z.person('開発担当1', 98, 82)
    o.append(workstation(126, 56, mon=2))
    Z.add('開発デスク2', 126, 56, 166, 74)
    o.append(person(146, 82, pose='sit', facing='y'))
    Z.person('開発担当2', 146, 82)
    o.append(server_rack(186, 40))
    o.append(server_rack(200, 40))
    Z.add('エッジサーバ', 186, 40, 211, 54)

    # ---------------- 現場と開発の境（低い間仕切り） ----------------
    o.append(path3([(0, 94, 0), (FW, 94, 0)], C_HELP, W_HAIR, dash='10 6'))

    # ---------------- 脇役：その仕組みが使われている現場（手前） ----------------
    o.append(conveyor(60, 104, 66, axis='x', w=13, z=12))
    Z.add('現場コンベヤ', 60, 104, 126, 117)
    o.append(diverter(96, 104, w=13))
    Z.add('現場ダイバータ', 96, 104, 118, 121)
    for i in range(4):
        o.append(f'<g class="palfv-pkg2 palfv-pkg2-{i}">' +
                 case_box(66, 107.5, 12.4, s=7, h=5) + '</g>')
    Z.carry('現場ライン上の荷物', 66, 107.5, 73, 107.5 + 7 * .78, dx=52,
            inside=(60, 104, 126, 117))

    # センサ柱（カメラ・スキャナ）
    o.append(box(136, 102, 0, 5, 5, 34, stroke=C_STRUCT, w=W_INNER, top=C_FILL, left=C_FILL2))
    o.append(box(133, 101, 34, 11, 7, 6, stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
    _p = iso(133, 108, 36)
    o.append(f'<circle cx="{_p[0]:.2f}" cy="{_p[1]:.2f}" r="1.5" fill="{RED}" class="palfv-ledp"/>')
    Z.add('センサ柱', 133, 101, 144, 108)

    # 現場のAGV（1レーン・一方通行）
    LY = 138
    o.append(path3([(38, LY, .3), (162, LY, .3)], C_INNER, W_HELP, dash='7 5',
                   cls='palfv-route'))
    for e in (-6.5, 6.5):
        o.append(line((38, LY + e, .3), (162, LY + e, .3), C_HELP, W_HAIR, dash='3 6'))
    for mx in (74, 112, 154):
        o.append(path3([(mx - 5, LY - 4, .3), (mx, LY, .3), (mx - 5, LY + 4, .3)],
                       C_INNER, W_HAIR))
    o.append('<g class="palfv-agv palfv-agv-3">' + agv(54, 131.5, axis='x', ident='a3') + '</g>')
    Z.move('右AGV', 54, 131.5, 74, 144.5, dx=70, dur=12.0, phase=1.0)

    # 現場で使う人と端末（搬送ラインの手前にまとめる）
    o.append(person(102, 158, pose='tablet', facing='y'))
    Z.person('FDE', 102, 158)
    o.append(person(122, 161, pose='stand', facing='y'))
    Z.person('現場作業者', 122, 161)
    o.append(field_terminal(134, 168))
    Z.add('現場端末', 134, 168, 145, 176)

    # ---------------- 脇役：検証ベンチ（手前右） ----------------
    #   現場に出す前に、実機で読み取りと搬送を確かめる場所。
    #   旧版で空いていた手前側を、意味のある作業で埋める。
    o.append(conveyor(158, 124, 58, axis='x', w=12, z=14))
    Z.add('検証コンベヤ', 158, 124, 216, 136)
    for sx_ in (190, 202):                      # 読み取りゲートの門型フレーム
        o.append(box(sx_, 122, 14, 3.4, 3.4, 22, stroke=C_EDGE, w=W_INNER,
                     top=C_FILL, left=C_FILL2))
        o.append(box(sx_, 136, 14, 3.4, 3.4, 22, stroke=C_EDGE, w=W_INNER,
                     top=C_FILL, left=C_FILL2))
    o.append(box(189, 122, 36, 15, 18, 4, stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
    _p = iso(189, 140, 37)
    o.append(f'<circle cx="{_p[0]:.2f}" cy="{_p[1]:.2f}" r="1.4" fill="{RED}" class="palfv-ledp"/>')
    Z.add('読み取りゲート', 189, 122, 206, 140)
    for i in range(3):
        o.append(f'<g class="palfv-pkg3 palfv-pkg3-{i}">' +
                 case_box(162, 127.5, 14.4, s=7, h=5) + '</g>')
    Z.carry('検証ラインの荷物', 162, 127.5, 169, 127.5 + 7 * .78, dx=44,
            inside=(158, 124, 216, 136))
    o.append(person(172, 154, pose='tablet', facing='y'))
    Z.person('検証担当', 172, 154)
    o.append(rollcage(222, 128))
    Z.add('検証用カゴ車', 222, 128, 238, 139)

    # ---------------- 設備 → 収集ノード → 画面 ----------------
    #   ===== RIGHT-FEED v2 =====
    #   旧版は設備とノードを大きな2次ベジエで結んでいたため、
    #   場面の上空に虹のような弧が何本も重なり、何を表す線か読めなかった。
    #   v2 では配線ルートとして描く：設備から真上へ立ち上げ、
    #   収集ノードの高さ（HZ）を水平に走らせてノードへ入れる。
    #   図面の中では「配線・通信経路」として自然に読める形。
    HX, HY, HZ = 88, 88, 38
    HUB = iso(HX, HY, HZ)
    o.append(f'<circle cx="{HUB[0]:.2f}" cy="{HUB[1]:.2f}" r="3.4" fill="none" '
             f'stroke="{C_EDGE}" stroke-width=".8" class="palfv-hub"/>')

    def feed(pts, cls_):
        d = 'M' + 'L'.join('%.2f %.2f' % iso(*q) for q in pts)
        o.append(f'<path d="{d}" fill="none" stroke="{C_HELP}" stroke-width=".6" '
                 f'pathLength="1" class="palfv-feed palfv-feed-{cls_}"/>')

    # 設備 → 収集ノード（立ち上げ → 水平走り）
    for (sx_, sy_, sz_, cls_) in ((96, 110, 14, 'sorter'), (136, 104, 40, 'sensor'),
                                  (98, 138, 7, 'agv'), (102, 158, 17, 'tablet'),
                                  (190, 126, 38, 'gate')):
        feed([(sx_, sy_, sz_), (sx_, sy_, HZ), (sx_, HY, HZ), (HX, HY, HZ)], cls_)
    # 収集ノード → 画面（水平走り → 下ろし）
    for (tx_, ty_, tz_, cls_) in ((90, 57, 30, 'mon1'), (138, 57, 30, 'mon2'),
                                  (96, 14, 42, 'board')):
        feed([(HX, HY, HZ), (tx_, HY, HZ), (tx_, ty_, HZ), (tx_, ty_, tz_)], cls_)

    o.append(dim((36, 190, 0), (154, 190, 0), off=11))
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
    hub = RP(88, 88, 38)          # 右：収集ノード
    mon = RP(90, 57, 30)          # 右：開発モニタ
    field = RP(96, 110, 14)       # 右：現場設備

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
        # ===== NET-WEIGHT v2 =====
        # 左右のクラスタを結ぶ線は、中央の空白を渡る唯一の「主線」。
        # C_HELP / .7 では中央マスクの下でほぼ消えていたため、
        # 補助線（C_HELP）ではなく内部構造線（C_INNER）の階層に上げる。
        # 設備そのものより弱く、床グリッドより強い、という序列は保つ。
        o.append(f'<path d="{d}" fill="none" stroke="{C_INNER}" stroke-width=".9" '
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
    EXTRA_CSS[:] = []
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
                # ===== CENTER-VEIL v2 =====
                # 旧版は .37〜.63 を不透明度 .93 で抜いていた。
                # 実測では、コピーの文字の背後の明度は最小 243／下位5% 255 で、
                # 可読性に余裕がある一方、viewBox x=450〜800 のインク量がほぼ 0 になり、
                # 背景が中央コピーを包まず、左右に離れて見えていた。
                # v2 では抜きを .62 まで弱め、範囲も広く・なだらかにして、
                # 設計図が中央の文字の背後へ薄くかかるようにする。
                # 文字は 139px / weight 900 の黒と赤。背景は細い灰色の線画なので、
                # この程度の veil でも黒・赤の視認性は落ちない（反映後に再実測する）。
                '<linearGradient id="palfv-centerfade" x1="0" x2="1">'
                '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset=".13" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset=".31" stop-color="#fff" stop-opacity=".62"/>'
                '<stop offset=".71" stop-color="#fff" stop-opacity=".62"/>'
                '<stop offset=".89" stop-color="#fff" stop-opacity="0"/>'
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
    body.append(g('palfv-l-net', net))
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
