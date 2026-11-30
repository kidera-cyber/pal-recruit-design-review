# -*- coding: utf-8 -*-
"""
===== CAREER INDEX：9職種の図版 =====

FV背景・CROSSOVER相関図と同じ30度アイソメトリック投影、同じ線の階層で描く。
職種ごとに「その仕事で実際に見えているもの」を置き、9枚が同じ絵にならないようにする。
文字は図版の中に入れない（職種名・説明はHTMLテキストで持つ）。

仕事内容は work.html の承認済み職種紹介に合わせている。
未確認の業務・製品機能は描かない。
"""
from fv_iso import (iso, poly, line, path3, box, wirebox, plate, grid_floor, dim,
                    C_STRUCT, C_EDGE, C_INNER, C_HELP, C_FILL, C_FILL2, RED,
                    W_STRUCT, W_EDGE, W_INNER, W_HELP, W_HAIR)
from fv_parts import rack, conveyor, diverter, chute, agv, rollcage, case_box
from fv_people import person, truck, dock, workstation, server_rack
from ci_parts import table, panel, stand, laptop, cabinet, cleancart, foodline, hose, route


# ------------------------------------------------------------------ 01
def s_bpo():
    """物流センター運営：保管・搬送・仕分けの現場を、運営責任者と作業者が回している。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(rack(10, 6, bays=3, levels=3, bw=22, depth=10, lh=13))
    o.append(conveyor(8, 44, 74, axis='x', w=13, z=12))
    o.append(diverter(50, 44, w=13))
    o.append(chute(52, 58, 13, w=11, z=12, drop=5))
    o.append(rollcage(51, 72))
    for i in range(4):
        o.append(case_box(14 + i * 7, 47.5, 12.4, s=6.6, h=4.8))
    o.append(route([(90, 14), (90, 76)], cls='ci-route'))
    o.append(agv(84, 20, axis='y', load=True))
    o.append(person(30, 62, h=20, facing='y', pose='scan'))          # 検品
    o.append(person(74, 60, h=21, facing='x', pose='point'))         # 現場運営責任者
    return ''.join(o)


# ------------------------------------------------------------------ 02
def s_clean():
    """衛生清掃・クレンリネス：食品製造ラインの清掃。計画を立て、複数現場の運用まで支える。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(foodline(10, 10, 72, w=14, z=13))
    o.append(cleancart(16, 54))
    o.append(person(40, 58, h=21, facing='y', pose='scan'))          # ライン清掃
    o.append(hose((40, 56, 14), (24, 56, 12), sag=4.0))
    # 床洗浄（スクイジー）
    o.append(box(60, 62, 0, 9, 6, 5, stroke=C_EDGE, w=W_INNER, top=C_FILL, left=C_FILL2))
    o.append(line((68, 65, 5), (74, 66, 16), C_EDGE, W_INNER))
    o.append(person(78, 56, h=21, facing='x', pose='tablet'))        # 清掃計画の確認
    o.append(stand(96, 24, 14))
    o.append(panel(88, 24, 14, w=22, h=16, rows=5))                  # 清掃計画・チェック表
    o.append(route([(14, 74), (104, 74)], dash='4 6', cls='ci-route'))
    return ''.join(o)


# ------------------------------------------------------------------ 03
def s_fde():
    """FDE：物流現場に立ち、作業者と課題を確認し、設備・データを技術要件へつなぐ。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(conveyor(8, 12, 56, axis='x', w=13, z=12))
    for i in range(3):
        o.append(case_box(14 + i * 7, 15.5, 12.4, s=6.4, h=4.6))
    o.append(box(72, 10, 0, 11, 11, 24, stroke=C_STRUCT, w=W_EDGE, top=C_FILL, left=C_FILL2))
    for k in range(3):
        p = iso(72, 21, 19 - k * 4)
        o.append(f'<path d="M{p[0]:.2f} {p[1]:.2f}l{11*0.866:.2f} {-11*0.5:.2f}" '
                 f'stroke="{C_INNER}" stroke-width="{W_HAIR}"/>')
    led = iso(73.6, 21, 21)
    o.append(f'<circle cx="{led[0]:.2f}" cy="{led[1]:.2f}" r="1.3" fill="{RED}"/>')
    o.append(route([(10, 60), (104, 60)], cls='ci-route'))
    o.append(agv(14, 53, axis='x', load=True))
    o.append(person(50, 44, h=23, facing='x', pose='tablet'))        # FDE
    o.append(person(66, 46, h=21, facing='y', pose='stand'))         # 現場作業者
    # 設備 → 端末 → 技術側
    a, b, c = iso(72, 16, 23), iso(54, 44, 17), iso(100, 30, 30)
    for (p, q) in ((a, b), (b, c)):
        o.append(f'<path d="M{p[0]:.2f} {p[1]:.2f}Q{(p[0]+q[0])/2:.2f} '
                 f'{min(p[1],q[1])-8:.2f} {q[0]:.2f} {q[1]:.2f}" fill="none" '
                 f'stroke="{C_HELP}" stroke-width=".55"/>')
    o.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="2.2" fill="none" '
             f'stroke="{C_EDGE}" stroke-width=".6"/>')
    return ''.join(o)


# ------------------------------------------------------------------ 04
def s_system():
    """システム・プロダクト開発：現場で使われる仕組みをつくり、稼働を見ながら改善する。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(workstation(10, 14, mon=3))
    o.append(person(30, 40, h=22, facing='y', pose='sit'))
    o.append(workstation(10, 52, mon=2))
    o.append(person(30, 78, h=21, facing='y', pose='sit'))
    o.append(server_rack(90, 14))
    o.append(server_rack(104, 14))
    o.append(stand(78, 52, 15))
    o.append(panel(70, 52, 15, w=24, h=17, bars=4, trend=True))      # 稼働情報
    o.append(route([(62, 36), (108, 36)], dash='3 5', cls='ci-route'))
    return ''.join(o)


# ------------------------------------------------------------------ 05
def s_dts():
    """配送・運行：入出荷バースでの積み込みと、安全・品質・時間を守る運行管理。"""
    o = [grid_floor(0, 0, 124, 88, step=18)]
    o.append(dock(8, 10, bays=2, bw=30, depth=14, h=12))
    o.append(truck(14, -34, axis='y', length=58, cab=17, h=22))
    o.append(rollcage(16, 40))
    o.append(rollcage(34, 40))
    o.append(person(56, 42, h=21, facing='x', pose='scan'))          # 積み込み確認
    o.append(route([(10, 70), (116, 70)], dash='8 6', cls='ci-route'))
    o.append(line((10, 78, .3), (116, 78, .3), C_HELP, W_HAIR, dash='4 7'))
    o.append(stand(96, 24, 14))
    o.append(panel(88, 24, 14, w=24, h=16, rows=4))                  # 運行・配車の予定
    o.append(person(80, 52, h=21, facing='y', pose='stand'))         # 運行管理
    return ''.join(o)


# ------------------------------------------------------------------ 06
def s_sales():
    """営業・事業開発：顧客と向き合い、要望の裏にある物流課題を探して提案につなげる。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(table(24, 32, w=46, d=22, h=12))
    o.append(laptop(30, 38, 12))
    # 机上の図面（現場レイアウト）
    o.append(plate(50, 36, 12.2, 16, 12, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    for k in range(3):
        o.append(line((50, 38 + k * 3.2, 12.3), (66, 38 + k * 3.2, 12.3), C_HELP, W_HAIR))
    o.append(person(34, 62, h=22, facing='y', pose='point'))         # 提案する側
    o.append(person(56, 24, h=22, facing='y', pose='sit'))           # 顧客
    o.append(person(74, 60, h=21, facing='x', pose='stand'))
    o.append(laptop(56, 24, 12))
    o.append(cabinet(96, 44, w=13, d=9, h=20, shelves=2))
    o.append(stand(96, 14, 15))
    o.append(panel(88, 14, 15, w=22, h=16, bars=3, trend=True))      # 物流課題と改善の見立て
    return ''.join(o)


# ------------------------------------------------------------------ 07
def s_mkt():
    """マーケティング・コンテンツ制作：Webとコンテンツをつくり、反応を見ながら改善する。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(stand(50, 10, 16))
    o.append(panel(32, 10, 16, w=44, h=26, wire=True))               # Webページのワイヤー
    o.append(table(14, 46, w=40, d=20, h=12))
    o.append(laptop(20, 52, 12))
    o.append(laptop(38, 52, 12))
    o.append(person(26, 74, h=22, facing='y', pose='sit'))
    o.append(person(60, 60, h=21, facing='x', pose='point'))
    o.append(stand(98, 50, 14))
    o.append(panel(88, 50, 14, w=24, h=16, bars=4, trend=True))      # アクセスと反応
    return ''.join(o)


# ------------------------------------------------------------------ 08
def s_staffing():
    """人材派遣営業：物流現場の人員課題に向き合い、配置と仕組みの活用を提案する。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(stand(26, 8, 16))
    o.append(panel(10, 8, 16, w=36, h=22, rows=6))                   # 配置・シフトのボード
    o.append(person(30, 36, h=22, facing='y', pose='point'))         # コーディネーター
    o.append(conveyor(60, 18, 48, axis='x', w=12, z=12)
             if True else '')
    for i in range(3):
        o.append(case_box(66 + i * 7, 21, 12.4, s=6.2, h=4.4))
    o.append(person(72, 44, h=21, facing='y', pose='scan'))          # 現場スタッフ
    o.append(person(88, 46, h=21, facing='y', pose='stand'))
    o.append(rollcage(98, 60))
    o.append(route([(14, 70), (108, 70)], dash='5 6', cls='ci-route'))
    # 配置の対応づけ（ボード → 現場）
    a, b = iso(44, 18, 22), iso(74, 42, 18)
    o.append(f'<path d="M{a[0]:.2f} {a[1]:.2f}Q{(a[0]+b[0])/2:.2f} {min(a[1],b[1])-9:.2f} '
             f'{b[0]:.2f} {b[1]:.2f}" fill="none" stroke="{C_HELP}" stroke-width=".55"/>')
    return ''.join(o)


# ------------------------------------------------------------------ 09
def s_corp():
    """コーポレート：人・組織・会社運営を支え、社内の仕組み自体も改善していく。"""
    o = [grid_floor(0, 0, 118, 84, step=18)]
    o.append(cabinet(90, 10, w=14, d=9, h=24, shelves=3))
    o.append(cabinet(90, 24, w=14, d=9, h=24, shelves=3))
    o.append(table(14, 16, w=40, d=20, h=12))
    o.append(laptop(20, 22, 12))
    o.append(person(26, 44, h=22, facing='y', pose='sit'))
    o.append(table(14, 52, w=40, d=20, h=12))
    o.append(laptop(20, 58, 12))
    o.append(person(26, 80, h=22, facing='y', pose='sit'))
    o.append(person(66, 48, h=22, facing='x', pose='stand'))         # 面談・社内連携
    o.append(person(66, 62, h=21, facing='x', pose='point'))
    o.append(stand(96, 54, 14))
    o.append(panel(88, 54, 14, w=22, h=15, rows=4))
    return ''.join(o)


SCENES = [
    ('bpo', s_bpo), ('clean', s_clean), ('fde', s_fde),
    ('system', s_system), ('dts', s_dts), ('sales', s_sales),
    ('mkt', s_mkt), ('staffing', s_staffing), ('corp', s_corp),
]
