# -*- coding: utf-8 -*-
"""
===== CROSSOVER v3：3領域の精密アイソメトリック線画 =====

FV背景（tools/fv_*.py）と同じ投影・同じ線の階層で描く。
別の描き方にすると、同じページの中で世界観が割れるため、
部品はすべて fv_parts / fv_people から持ってくる。

  BPO・現場運営          … 物流センターの床（ラック／コンベヤ／仕分け／AGV／作業者）
  FDE                    … 現場でタブレットを持つFDE（設備とデータでつながる）
  システム・プロダクト開発 … 開発デスク（倉庫マップ・稼働情報）とエッジサーバ

クラス名は生成後に palfv- → xv- へ置換する（build_crossover.py）。
FV専用CSSと同じクラスのままだと、どちらの指定が効いているか分からなくなるため。
"""
from fv_iso import (iso, poly, line, path3, box, wirebox, plate, grid_floor, dim,
                    C_STRUCT, C_EDGE, C_INNER, C_HELP, C_FILL, C_FILL2, RED,
                    W_STRUCT, W_EDGE, W_INNER, W_HELP, W_HAIR)
from fv_parts import rack, conveyor, diverter, chute, agv, rollcage, case_box
from fv_people import person, workstation, server_rack


def _route(pts, cls='', dash='4 3'):
    """床に引いた搬送ルート（破線）。"""
    return path3(pts, stroke=C_HELP, w=W_HAIR, dash=dash, cls=cls)


# ------------------------------------------------------------------ 01 BPO
def scene_bpo():
    """物流センターの運営。保管 → 搬送 → 仕分け → 出荷準備 を1つの床に収める。"""
    o = []
    o.append(grid_floor(0, 0, 200, 120, step=20))

    # 保管：ラック2列（奥）
    o.append(f'<g class="xv-bpo-rack">{rack(14, 8, bays=3, levels=3, bw=24, depth=11, lh=15)}</g>')
    o.append(f'<g class="xv-bpo-rack">{rack(14, 30, bays=3, levels=3, bw=24, depth=11, lh=15)}</g>')

    # 搬送：コンベヤ（x方向）＋ 流れるケース
    CY, CX, CL = 74, 18, 120
    o.append(conveyor(CX, CY, CL, axis='x', w=14, z=11))
    for i in range(5):
        o.append(case_box(CX + 8 + i * 4, CY + 4.5, 11.6, s=6.4, h=4.6,
                          cls=f'xv-pkg xv-pkg-{i}'))

    # 仕分け：ダイバータ2基 → シュート → カゴ車
    for k, dx in enumerate((44, 80)):
        o.append(diverter(CX + dx, CY, w=14, z=11))
        o.append(chute(CX + dx, CY + 14, 16, w=12, z=11, drop=5))
        o.append(rollcage(CX + dx - 1, CY + 32, 0))
        # 仕分け先を示す赤の短い線（面積を抑えるため線のみ）
        a = iso(CX + dx + 2, CY + 15, 11.5)
        b = iso(CX + dx + 2, CY + 21, 9.4)
        o.append(f'<path d="M{a[0]:.2f} {a[1]:.2f}L{b[0]:.2f} {b[1]:.2f}" stroke="{RED}" '
                 f'stroke-width=".75" fill="none" class="xv-bpo-sort xv-bpo-sort-{k}"/>')

    # 搬送ルートとAGV（往復ではなく、一方向の周回）
    o.append(_route([(150, 16, .2), (150, 104, .2), (46, 104, .2)], cls='xv-route'))
    o.append(f'<g class="xv-agv xv-agv-0">{agv(150, 20, 0, axis="y", load=True)}</g>')
    o.append(f'<g class="xv-agv xv-agv-1">{agv(138, 100, 0, axis="x", load=False)}</g>')

    # 作業者（スキャン・立ち）
    o.append(person(CX + 30, CY + 24, 0, h=17, facing='y', pose='scan'))
    o.append(person(CX + 96, CY + 26, 0, h=17, facing='y', pose='stand'))
    o.append(person(60, 54, 0, h=17, facing='x', pose='point'))

    return ''.join(o)


# ------------------------------------------------------------------ 02 FDE
def scene_fde():
    """現場に立つFDE。設備・AGV・現場データと、技術側をつなぐ位置に置く。
       人物が主役なので、床の範囲を狭くして人物を大きく見せる。"""
    o = []
    o.append(grid_floor(2, 6, 92, 68, step=16))

    # 現場側：コンベヤの端部と制御盤
    o.append(conveyor(6, 14, 48, axis='x', w=12, z=11))
    for i in range(3):
        o.append(case_box(12 + i * 7, 17.5, 11.6, s=6.2, h=4.4, cls=f'xv-pkg xv-pkg-{i}'))
    o.append(box(64, 12, 0, 10, 11, 22, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    for k in range(4):
        p = iso(64, 23, 18 - k * 4)
        o.append(f'<path d="M{p[0]:.2f} {p[1]:.2f}l{10*0.866:.2f} {-10*0.5:.2f}" '
                 f'stroke="{C_INNER}" stroke-width="{W_HAIR}"/>')
    pled = iso(65.4, 23, 19.5)
    o.append(f'<circle cx="{pled[0]:.2f}" cy="{pled[1]:.2f}" r="1.2" fill="{RED}" class="xv-led"/>')

    # AGV（搬送ルート上を一方向に）
    o.append(_route([(14, 62, .2), (84, 62, .2)], cls='xv-route'))
    o.append(f'<g class="xv-agv xv-agv-0">{agv(16, 58, 0, axis="x", load=True)}</g>')

    # FDE：タブレットを持ち、設備側を向いて立つ（この図の主役）
    o.append(person(40, 38, 0, h=23, facing='x', pose='tablet', cls='xv-fde-person'))
    # 現場スタッフ（課題を伝える）
    o.append(person(26, 46, 0, h=21, facing='y', pose='stand'))

    # データの線：設備 → FDEの端末 → 技術側へ
    a = iso(65, 16, 21)
    b = iso(48, 38, 20)
    c = iso(88, 24, 34)
    o.append(f'<path d="M{a[0]:.2f} {a[1]:.2f}Q{(a[0]+b[0])/2:.2f} {min(a[1],b[1])-9:.2f} '
             f'{b[0]:.2f} {b[1]:.2f}" stroke="{C_HELP}" stroke-width=".55" fill="none" '
             f'pathLength="1" class="xv-wire xv-wire-in"/>')
    o.append(f'<path d="M{b[0]:.2f} {b[1]:.2f}Q{(b[0]+c[0])/2:.2f} {min(b[1],c[1])-12:.2f} '
             f'{c[0]:.2f} {c[1]:.2f}" stroke="{C_HELP}" stroke-width=".55" fill="none" '
             f'pathLength="1" class="xv-wire xv-wire-out"/>')
    o.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="2.3" fill="none" stroke="{C_EDGE}" '
             f'stroke-width=".65" class="xv-wire-node"/>')
    return ''.join(o)


# ------------------------------------------------------------------ 03 SYSTEM
def scene_sys():
    """開発側。現場の稼働を見ながら、現場で使われる仕組みをつくる。"""
    o = []
    o.append(grid_floor(2, 6, 100, 70, step=16))

    # 開発デスク（モニタ内に倉庫マップ・稼働バー・推移）
    o.append(workstation(8, 14, mon=3))
    o.append(person(28, 38, 0, h=22, facing='y', pose='sit'))
    o.append(person(54, 40, 0, h=21, facing='y', pose='point'))

    # エッジサーバ（現場に置かれる機器）
    o.append(server_rack(76, 10, w=11, d=14, h=32))
    o.append(server_rack(90, 10, w=11, d=14, h=32))

    # 現場とのつながり（配線トレイ）
    o.append(_route([(8, 64, .2), (96, 64, .2), (96, 28, .2)], cls='xv-route'))
    a = iso(82, 26, 33)
    b = iso(44, 18, 30)
    o.append(f'<path d="M{a[0]:.2f} {a[1]:.2f}Q{(a[0]+b[0])/2:.2f} {min(a[1],b[1])-11:.2f} '
             f'{b[0]:.2f} {b[1]:.2f}" stroke="{C_HELP}" stroke-width=".55" fill="none" '
             f'pathLength="1" class="xv-wire xv-wire-in"/>')
    return ''.join(o)


SCENES = {'bpo': scene_bpo, 'fde': scene_fde, 'sys': scene_sys}
