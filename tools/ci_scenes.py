# -*- coding: utf-8 -*-
"""
===== CAREER INDEX：9職種の図版 v2 =====

FV背景・CROSSOVER相関図と同じ30度アイソメトリック投影、同じ線の階層で描く。
9枚は共通の視点・共通の縮尺で、同じ広さ（126 × 82 単位）の区画に収める。

共通の骨格（9枚を一つのシリーズに見せるため）
  入隅 … 奥の壁と左手の壁。職種によって壁の表情を変える（工場／衛生区画／執務室）
  奥   … その職種が見ている情報面。壁に貼るので、掲示板が林立する絵にならない
  中   … その職種が扱う設備・什器
  手前 … 人と、その人がいま何をしているか

描き分けの原則
  ・その職種が実際に見ているもの（設備・什器・画面の中身）を置く
  ・9枚で同じ画面・同じ机にしない
  ・文字は図版に入れない（職種名・説明文はHTMLテキストが持つ）
  ・常時動くものは置かない。静止したままで成立させる

仕事内容は work.html の承認済み職種紹介に合わせる。
未確認の業務・製品機能は描かない。
"""
from fv_iso import (iso, poly, line, path3, box, wirebox, plate, grid_floor,
                    C_STRUCT, C_EDGE, C_INNER, C_HELP, C_FILL, C_FILL2, RED,
                    W_STRUCT, W_EDGE, W_INNER, W_HELP, W_HAIR)
from fv_parts import rack, conveyor, chute, agv, rollcage, case_box
from fv_people import person, truck, dock, server_rack
from ci_parts import (backwall, sidewall, window, wall_panel, board,
                      partition, strip_curtain, drain,
                      table, desk, cabinet, counter, kiosk, stand, laptop,
                      worktable, pallet_stack, crate_stack,
                      cleancart, tool_rack, wash_station, pressure_washer,
                      foodline, hose, spray,
                      sorter, control_panel, sensor_gate, screen, panel,
                      c_rows, c_bars, c_line, c_funnel, c_wire, c_plan,
                      c_matrix, c_sched, c_tree, c_notes, c_code, c_flow,
                      callout, link, route, floor_mark)

W, D = 126, 82          # 9枚に共通する区画の広さ


def _room(kind='office', h=34, side=56, step=21):
    """床と、奥・左手の壁。9枚で共通の入隅をつくる。"""
    return (plate(0, 0, 0, W, D, fill='#FDFDFE', stroke=C_HELP, w=W_HAIR)
            + grid_floor(0, 0, W, D, step=step)
            + backwall(0, 0, W, h, kind=kind)
            + sidewall(0, 0, side, h, kind=kind))


# ================================================================== 01
def s_bpo():
    """物流センター運営：保管から出荷までを回しながら、運営そのものを改善していく。"""
    o = [_room('plant', h=34, side=58)]
    o.append(wall_panel(80, 0, 12, 40, 19, c_sched(4)))           # 当日の計画と進み

    # --- 保管 ---
    o.append(rack(8, 4, bays=3, levels=3, bw=22, depth=10, lh=10))

    # --- 搬送：保管と仕分けをつなぐ走行路 ---
    o.append(route([(6, 24), (124, 24)], dash='7 5'))
    o.append(agv(18, 17, axis='x', load=True))

    # --- 仕分け：投入 → 分岐 → シュート → カゴ車 ---
    o.append(conveyor(6, 36, 72, axis='x', w=13, z=12))
    for u in (11, 19, 38, 64):
        o.append(case_box(u, 39.6, 12.4, s=6.6, h=4.8))
    o.append(sorter(44, 36, w=13))
    o.append(chute(46, 49, 14, w=11, z=12, drop=5))
    o.append(rollcage(45, 64))

    # --- 検品・梱包 ---
    o.append(worktable(82, 46, w=34, d=14, h=12))
    o.append(crate_stack(86, 49, 12, n=2))

    # --- 出荷待ちヤード ---
    o.append(floor_mark(2, 56, 46, 24))
    o.append(pallet_stack(4, 58, n=3, w=18, d=13))
    o.append(pallet_stack(25, 58, n=2, w=18, d=13))

    # --- 人：仕分け・検品・運営の判断 ---
    o.append(person(66, 56, h=21, facing='x', pose='point'))
    o.append(person(92, 68, h=21, facing='y', pose='scan'))
    o.append(rollcage(108, 66))
    o.append(person(58, 74, h=22, facing='x', pose='tablet'))
    o.append(link((58, 74, 18), (100, 1, 20), lift=14, dash='3 3'))
    return ''.join(o)


# ================================================================== 02
def s_clean():
    """衛生清掃：食品の製造ラインを洗浄し、計画と運用で複数の現場を支える。"""
    o = [_room('clean', h=32, side=54)]
    o.append(tool_rack(6, 0.8, w=30, h=22))                       # 用具は区分して掛ける
    o.append(wash_station(42, 2, w=20))
    o.append(strip_curtain(68, 0.5, 18, z=24))                    # 衛生区画の出入口
    o.append(wall_panel(90, 0, 10, 32, 19, c_rows(6)))            # 清掃の計画と手順

    # --- 食品の製造ライン（フードつき）と排水 ---
    o.append(foodline(8, 18, 70, w=14, z=13, hood=True, machine=38))
    o.append(drain(6, 38, 114, axis='x', w=4))

    # --- 洗浄 ---
    o.append(floor_mark(40, 46, 48, 26))
    o.append(table(48, 50, w=34, d=14, h=12))
    o.append(crate_stack(52, 53, 12, n=2, s=7.0, h=4.6))
    o.append(pressure_washer(14, 52))
    o.append(person(30, 52, h=21, facing='x', pose='point'))
    o.append(hose((20, 55, 13), (35.2, 53.4, 14.0), sag=7.0))
    o.append(spray((36.6, 53.4, 13.6), (48, 53.0, 9.0)))
    o.append(cleancart(4, 62))
    o.append(crate_stack(24, 70, 0, n=3, s=8.0, h=4.8))

    # --- 計画を見ながら、複数の現場の段取りを決める ---
    o.append(person(94, 56, h=21, facing='x', pose='tablet'))
    o.append(cleancart(102, 68))
    o.append(route([(10, 78), (120, 78)], dash='5 6'))
    return ''.join(o)


# ================================================================== 03
def s_fde():
    """FDE：現場に入って設備と作業を観察し、課題を技術の要件へ翻訳する。"""
    o = [_room('plant', h=30, side=50)]
    o.append(wall_panel(84, 0, 9, 38, 18, c_plan()))               # 整理した結果＝設計

    # --- 現場：L字に組んだ搬送ラインと、その制御 ---
    o.append(conveyor(8, 6, 64, axis='x', w=13, z=12))
    for u in (12, 20, 44, 60):
        o.append(case_box(u, 9.6, 12.4, s=6.6, h=4.8))
    o.append(sensor_gate(34, 6, w=13, z=23))
    o.append(conveyor(58, 19, 34, axis='y', w=12, z=12))
    o.append(case_box(60, 28, 12.4, s=6.4, h=4.6))
    o.append(control_panel(78, 5, w=12, d=6, h=25))
    o.append(rollcage(56, 56))

    # --- 搬送ロボットの走行と、現場の作業者 ---
    o.append(route([(6, 38), (46, 38), (46, 70)], dash='7 5'))
    o.append(agv(14, 32, axis='x', load=True))
    o.append(person(44, 24, h=21, facing='y', pose='stand'))

    # --- 観察：気づいた点を丸で囲み、引き出す ---
    o.append(callout(34, 12.5, 25, r=8.5, to=(0, -17)))
    o.append(callout(84, 11, 22, r=8.0, to=(13, -13)))
    o.append(callout(20, 38, 7, r=8.0, to=(-15, -13)))

    # --- FDE：現場で課題を整理し、技術側へ渡す ---
    o.append(person(26, 58, h=23, facing='x', pose='tablet'))
    o.append(crate_stack(6, 66, 0, n=3, s=8.0, h=4.8))
    o.append(kiosk(70, 58, h=16, w=11, inner=c_flow(n=3)))
    o.append(table(86, 58, w=34, d=16, h=12))
    o.append(laptop(92, 64, 12.2))
    o.append(link((82, 10, 26), (31, 60, 17), lift=18, color=C_HELP, w=.6))
    o.append(link((31, 60, 17), (74, 58, 22), lift=14, color=RED, w=.6, dash='4 3'))
    return ''.join(o)


# ================================================================== 04
def s_system():
    """システム・プロダクト開発：物流現場で使われる仕組みを設計し、使われる状態まで見る。"""
    o = [_room('office', h=38, side=52)]
    o.append(window(0, 10, 30, z=14, h=15))
    o.append(wall_panel(6, 0, 9, 50, 27, c_plan()))                # 設計対象の平面と経路
    o.append(wall_panel(60, 0, 11, 30, 23, c_flow()))              # 画面と処理の流れ
    o.append(wall_panel(94, 0, 13, 28, 19, c_bars(5)))             # 稼働の様子
    o.append(server_rack(100, 26))
    o.append(server_rack(113, 26))

    # --- 設計・実装・検証 ---
    o.append(person(20, 28, h=22, facing='y', pose='sit'))
    o.append(desk(6, 36, w=44, d=18, h=12,
                  screens=(c_plan(route=False, dock=False), c_code(), c_line())))
    o.append(person(64, 32, h=22, facing='y', pose='sit'))
    o.append(desk(52, 40, w=34, d=18, h=12, screens=(c_code(), c_flow(n=3))))

    # --- 手前左：二人で確かめる ---
    o.append(table(6, 62, w=30, d=15, h=12))
    o.append(laptop(10, 68, 12.2))
    o.append(laptop(24, 68, 12.2))

    # --- つくったものが、現場で使われている ---
    o.append(floor_mark(52, 60, 62, 20))
    o.append(kiosk(58, 64, h=16, w=12, inner=c_plan(route=True, dock=False)))
    o.append(person(82, 64, h=21, facing='x', pose='scan'))
    o.append(rollcage(96, 62))
    o.append(link((30, 1, 32), (64, 64, 24), lift=20, color=RED, w=.6, dash='4 3'))
    return ''.join(o)


# ================================================================== 05
def s_dts():
    """配送・運行：バースでの積み込みと、安全・品質・時間を守る運行の組み立て。"""
    o = [plate(0, 0, 0, W, D, fill='#FDFDFE', stroke=C_HELP, w=W_HAIR),
         grid_floor(0, 0, W, D, step=21)]

    # --- バースに後退してくる車と、積み込み中のバース ---
    o.append(truck(34, -30, axis='y', length=36, cab=12, h=20, detail=True))
    o.append(dock(2, 8, bays=2, bw=30, depth=14, h=12))
    o.append(backwall(74, 0, 52, 28, kind='office'))               # 運行事務所の壁
    o.append(wall_panel(78, 0, 8, 40, 18, c_sched(4)))             # 配車と運行の予定

    # --- 積み込み：カゴ車をバースへ送る ---
    o.append(floor_mark(2, 28, 52, 18))
    o.append(rollcage(6, 30))
    o.append(rollcage(22, 30))
    o.append(rollcage(38, 30))
    o.append(person(14, 44, h=21, facing='x', pose='point'))
    o.append(person(34, 46, h=21, facing='y', pose='scan'))
    o.append(pallet_stack(2, 58, n=2, w=18, d=13))
    o.append(rollcage(24, 62))
    o.append(rollcage(42, 64))

    # --- 構内の走行路と、出ていく車 ---
    o.append(route([(2, 52), (124, 52)], dash='9 6'))
    o.append(line((2, 56, .3), (124, 56, .3), C_HELP, W_HAIR, dash='4 7'))
    o.append(person(74, 38, h=21, facing='x', pose='tablet'))
    o.append(truck(66, 58, axis='x', length=56, cab=18, h=20, detail=True))
    return ''.join(o)


# ================================================================== 06
def s_sales():
    """営業・事業開発：顧客の要望の裏にある物流課題を、現場の図面から探す。"""
    o = [_room('office', h=34, side=50)]
    o.append(window(0, 8, 28, z=13, h=14))
    o.append(wall_panel(8, 0, 11, 30, 21, c_notes(6)))             # 聞き取った課題
    o.append(wall_panel(42, 0, 11, 34, 21, c_plan()))              # 現場のレイアウト
    o.append(wall_panel(80, 0, 11, 28, 21, c_bars(4)))             # 改善の見立て
    o.append(cabinet(112, 6, w=13, d=9, h=24, shelves=3, doors=True))

    # --- 商談：現場の図面を挟んで向き合う ---
    o.append(person(32, 24, h=22, facing='y', pose='sit'))
    o.append(person(52, 24, h=22, facing='y', pose='sit'))
    o.append(table(22, 32, w=52, d=24, h=12, skirt=True))
    o.append(plate(38, 37, 12.2, 22, 15, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    for k in range(4):
        o.append(line((40, 39 + k * 3.2, 12.3), (58, 39 + k * 3.2, 12.3), C_HELP, W_HAIR))
    for k in range(3):
        o.append(line((42 + k * 6, 39, 12.3), (42 + k * 6, 48.2, 12.3), C_HELP, W_HAIR))
    o.append(laptop(26, 40, 12.2))
    o.append(laptop(64, 40, 12.2))
    o.append(person(34, 64, h=22, facing='y', pose='sit', flip=True))
    o.append(person(56, 64, h=22, facing='x', pose='point'))

    # --- 手前：床に広げた大判の現場図面 ---
    o.append(plate(84, 52, .25, 36, 24, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR))
    for k in range(4):
        o.append(line((86, 56 + k * 5, .3), (118, 56 + k * 5, .3), C_HELP, W_HAIR))
    for k in range(4):
        o.append(line((88 + k * 8, 54, .3), (88 + k * 8, 74, .3), C_HELP, W_HAIR))
    o.append(path3([(88, 72, .35), (114, 72, .35), (114, 58, .35)], RED, W_HAIR, dash='3 2'))
    o.append(person(90, 44, h=22, facing='y', pose='point'))
    o.append(cabinet(6, 58, w=13, d=9, h=20, shelves=3))
    return ''.join(o)


# ================================================================== 07
def s_mkt():
    """マーケティング：Webとコンテンツをつくり、反応を見て、新しい接点につなげる。"""
    o = [_room('office', h=36, side=52)]
    o.append(window(0, 10, 28, z=14, h=14))
    o.append(wall_panel(8, 0, 7, 48, 28, c_wire(cards=3)))         # 制作中のページ
    o.append(wall_panel(60, 0, 10, 28, 23, c_line()))              # 反応の推移
    o.append(wall_panel(92, 0, 12, 30, 21, c_funnel()))            # 接点から商談まで

    # --- 制作 ---
    o.append(person(20, 32, h=22, facing='y', pose='sit'))
    o.append(desk(6, 40, w=42, d=18, h=12, pen=True,
                  screens=(c_wire(cards=2), c_line())))
    o.append(person(54, 44, h=22, facing='x', pose='point'))
    o.append(cabinet(6, 64, w=13, d=9, h=20, shelves=3))
    o.append(crate_stack(24, 68, 0, n=2, s=8.0, h=4.6))

    # --- 手前：つくったものが届く先 ---
    o.append(floor_mark(56, 56, 64, 24))
    o.append(kiosk(62, 62, h=15, w=13, inner=c_wire(cards=2)))
    o.append(table(86, 58, w=32, d=16, h=12))
    o.append(laptop(90, 64, 12.2))
    o.append(plate(104, 62, 12.2, 11, 8, fill=C_FILL, stroke=C_EDGE, w=W_HAIR))
    for k in range(3):
        o.append(line((105.4, 63.6 + k * 1.9, 12.3), (112.6 - k * 1.6, 63.6 + k * 1.9, 12.3),
                      C_HELP, W_HAIR))
    o.append(link((30, 1, 30), (68, 62, 22), lift=20, color=RED, w=.6, dash='4 3'))
    o.append(link((68, 62, 22), (100, 58, 18), lift=10, color=C_HELP, w=.55))
    return ''.join(o)


# ================================================================== 08
def s_staffing():
    """人材派遣営業：現場の人員課題に向き合い、配置と仕組みの活用まで提案する。"""
    o = [_room('plant', h=34, side=48)]
    o.append(wall_panel(86, 0, 12, 36, 18, c_bars(5)))             # 作業の見える化

    # --- 配置先の物流現場 ---
    o.append(conveyor(54, 4, 66, axis='x', w=12, z=12))
    for u in (58, 66, 90, 104):
        o.append(case_box(u, 6.6, 12.4, s=6.4, h=4.6))
    o.append(rack(54, 20, bays=2, levels=2, bw=24, depth=10, lh=10))
    o.append(rollcage(110, 22))
    o.append(person(60, 22, h=21, facing='y', pose='scan'))
    o.append(person(84, 24, h=21, facing='y', pose='stand'))
    o.append(person(106, 42, h=21, facing='x', pose='stand'))

    # --- 現場ごとの配置表 ---
    o.append(board(6, 32, 10, 40, 24, c_matrix(5, 6), span=30))
    o.append(kiosk(8, 62, h=16, w=11, inner=c_rows(4)))            # 勤怠の端末

    # --- 配置表と、実際に入っている現場の対応 ---
    for a, b in (((46, 32, 26), (61, 22, 18)),
                 ((46, 32, 22), (85, 24, 18)),
                 ((46, 32, 18), (107, 42, 18))):
        o.append(link(a, b, lift=18, color=C_HELP, w=.55))

    o.append(person(44, 64, h=22, facing='x', pose='tablet'))
    o.append(rollcage(66, 62))
    o.append(pallet_stack(86, 62, n=2, w=18, d=13))
    o.append(route([(6, 76), (122, 76)], dash='5 6'))
    return ''.join(o)


# ================================================================== 09
def s_corp():
    """コーポレート：人と組織を支えながら、社内の仕組み自体も整えていく。"""
    o = [_room('office', h=32, side=52)]
    o.append(window(0, 34, 16, z=13, h=13))
    o.append(wall_panel(56, 0, 10, 34, 21, c_tree()))              # 組織と役割
    o.append(wall_panel(96, 0, 10, 26, 17, c_notes(4)))            # 社内の改善メモ
    o.append(cabinet(8, 4, w=14, d=9, h=24, shelves=3, doors=True))
    o.append(cabinet(24, 4, w=14, d=9, h=24, shelves=3))

    # --- 面談のブース ---
    o.append(partition(34, 12, 44, axis='x', h=17))
    o.append(partition(34, 12, 30, axis='y', h=17))
    o.append(person(50, 18, h=22, facing='y', pose='sit'))
    o.append(table(42, 26, w=28, d=14, h=12))
    o.append(laptop(46, 31, 12.2))
    o.append(person(54, 44, h=22, facing='y', pose='sit', flip=True))

    # --- 社内からの相談を受ける ---
    o.append(counter(86, 32, w=34, d=11, h=14))
    o.append(person(104, 26, h=22, facing='y', pose='stand'))
    o.append(person(100, 54, h=21, facing='y', pose='point', flip=True))
    o.append(cabinet(112, 62, w=13, d=9, h=20, shelves=3))

    # --- 管理業務のデスク ---
    o.append(person(16, 50, h=22, facing='y', pose='sit'))
    o.append(desk(6, 58, w=40, d=18, h=12, screens=(c_matrix(4, 5), c_rows(6))))
    o.append(crate_stack(76, 68, 0, n=2, s=8.0, h=4.8))
    return ''.join(o)


SCENES = [
    ('bpo', s_bpo), ('clean', s_clean), ('fde', s_fde),
    ('system', s_system), ('dts', s_dts), ('sales', s_sales),
    ('mkt', s_mkt), ('staffing', s_staffing), ('corp', s_corp),
]
