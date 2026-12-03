# -*- coding: utf-8 -*-
"""
===== CAREER INDEX：9職種の図版 v3 =====

FV背景・CROSSOVER相関図と同じ30度アイソメトリック投影、同じ線の階層で描く。

9枚で揃えるもの（シリーズとして成立させるため）
  視点・縮尺・線の太さ・グレーの濃度・赤の使い方・人物の描き方・表示サイズ

9枚で変えるもの（職種を見分けられるようにするため）
  空間構成（壁の有無と位置／屋内か屋外か）
  主役（その職種がいちばん長く向き合っているもの）
  人物の作業内容と服装（ヘルメット／衛生帽／ジャケット／反射ベスト）
  情報密度と構図

v2 では9枚すべてに「奥の壁＋左手の壁」の入隅を置いたため、
どの職種も同じ箱庭に見えていた。v3 ではその共通の箱をやめ、
床（126 × 82 単位）だけを共通にして、囲いは職種ごとに必要な分だけ置く。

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

W, D = 126, 82          # 9枚に共通する床の広さ（＝共通の縮尺）
HEAD_ROOM = 40          # 9枚に共通する上方の余地。図版の枠はこれで決める


def _p(x, y, **kw):
    """この節の人物。近くで見る図版なので、脚の間隔・首・肩まで描き足す。"""
    kw.setdefault('detail', True)
    return person(x, y, **kw)


def _floor(step=21):
    """床。9枚で唯一の共通要素。囲いは職種ごとに必要な分だけ置く。"""
    return (plate(0, 0, 0, W, D, fill='#FDFDFE', stroke=C_HELP, w=W_HAIR)
            + grid_floor(0, 0, W, D, step=step))


def _sheet(x, y, z, w, d, *, rows=4, cols=4, red=None):
    """机・床に広げた図面。枠と方眼、必要なら赤の動線。"""
    o = [plate(x, y, z, w, d, fill=C_FILL2, stroke=C_EDGE, w=W_HAIR)]
    for k in range(1, rows):
        yy = y + d * k / rows
        o.append(line((x + 1.5, yy, z + .05), (x + w - 1.5, yy, z + .05), C_HELP, W_HAIR))
    for k in range(1, cols):
        xx = x + w * k / cols
        o.append(line((xx, y + 1.5, z + .05), (xx, y + d - 1.5, z + .05), C_HELP, W_HAIR))
    if red:
        o.append(path3([(px, py, z + .1) for px, py in red], RED, W_HAIR, dash='3 2'))
    return ''.join(o)


# ================================================================== 01
def s_bpo():
    """物流センター運営：保管から出荷までを回しながら、運営そのものを改善していく。

       空間：壁を描かず、保管ラックそのものを背景にする（広い倉庫）。
       主役：中央を横切る仕分けライン。手前は出荷待ちのヤード。"""
    o = [_floor()]

    # --- 奥：保管エリア。格子のラックが背景をつくる ---
    o.append(rack(2, 1, bays=4, levels=2, bw=26, depth=11, lh=11))
    o.append(kiosk(112, 2, h=17, w=12, inner=c_sched(3)))

    # --- 走行路：保管と仕分けをつなぐ ---
    o.append(route([(2, 20), (124, 20)], dash='7 5'))
    o.append(agv(30, 16, axis='x', load=True))
    o.append(rollcage(94, 14))
    o.append(_p(88, 16, h=21, facing='x', pose='push', wear='vis'))

    # --- 主役：投入 → 分岐 → シュート → カゴ車 ---
    o.append(conveyor(4, 28, 104, axis='x', w=14, z=13))
    for u in (8, 16, 26, 78, 92, 100):
        o.append(case_box(u, 31.6, 13.4, s=6.8, h=4.8))
    o.append(sorter(58, 28, w=14, z=13))
    o.append(_p(44, 44, h=21, facing='y', pose='scan', wear='vis'))

    # --- 仕分け先：シュートからカゴ車へ ---
    o.append(chute(60, 42, 14, w=12, z=13, drop=5))
    o.append(rollcage(59, 58))
    o.append(rollcage(76, 56))

    # --- 手前右：検品・梱包 ---
    o.append(worktable(84, 60, w=32, d=14, h=12))
    o.append(crate_stack(88, 63, 12, n=2))
    o.append(_p(108, 64, h=21, facing='y', pose='carry', wear='vis'))

    # --- 手前左：出荷待ちヤード ---
    o.append(floor_mark(2, 54, 50, 26))
    o.append(pallet_stack(4, 56, n=3, w=18, d=13))
    o.append(pallet_stack(26, 56, n=2, w=18, d=13))
    o.append(crate_stack(8, 72, 0, n=3, s=8.0, h=4.8))
    o.append(rollcage(30, 72))

    # --- 運営を見る：当日の進みと、現場の状況を突き合わせる ---
    o.append(_p(62, 74, h=22, facing='x', pose='clipboard', wear='vis'))
    o.append(link((62, 74, 18), (112, 6, 26), lift=16, dash='3 3'))
    return ''.join(o)


# ================================================================== 02
def s_clean():
    """衛生清掃：食品の製造ラインを洗浄し、計画と運用で複数の現場を支える。

       空間：衛生区画。奥の壁は低く、側壁は置かない。
       主役：フードつきの製造ラインそのもの。"""
    o = [_floor()]
    o.append(backwall(0, 0, W, 24, kind='clean', ribs=9))
    o.append(tool_rack(6, 1, w=30, h=20))                          # 用具は区分して掛ける
    o.append(wall_panel(44, 0, 7, 26, 14, c_rows(4)))              # 清掃の手順と計画
    o.append(strip_curtain(84, 0.5, 20, z=23))                     # 衛生区画の出入口

    # --- 主役：食品の製造ライン（上部フード・充填機）と床の排水溝 ---
    o.append(foodline(6, 20, 96, w=16, z=13, hood=True, machine=50))
    o.append(drain(2, 44, 122, axis='x', w=4.2))

    # --- 洗浄：高圧洗浄機からホースを引き、ラインの足元と床を洗う ---
    o.append(floor_mark(8, 48, 66, 30))
    o.append(pressure_washer(66, 54))
    o.append(hose((68, 57, 10), (46.4, 52.5, 12.5), sag=7.0))
    o.append(_p(44, 54, h=21, facing='y', pose='wand', wear='clean', flip=True))
    o.append(spray((44, 43.3, 5.7), (44, 36.0, 2.2)))

    # --- もう一人：ラインの上面をブラシとホースで洗う ---
    o.append(_p(84, 40, h=21, facing='y', pose='wand', wear='clean', flip=True))
    o.append(spray((84, 29.3, 5.7), (84, 22.0, 6.5)))
    o.append(hose((70, 57, 10), (86.4, 38.5, 12.5), sag=6.0))

    # --- 洗浄設備と、片付け ---
    o.append(wash_station(98, 52, w=22))
    o.append(crate_stack(14, 52, 0, n=3, s=8.0, h=4.8))
    o.append(cleancart(4, 62))
    o.append(cleancart(60, 70))

    # --- 計画を見ながら、複数の現場の段取りを決める ---
    o.append(_p(26, 70, h=21, facing='x', pose='clipboard', wear='clean'))
    o.append(_p(92, 72, h=21, facing='x', pose='carry', wear='clean'))
    return ''.join(o)


# ================================================================== 03
def s_fde():
    """FDE：現場に入って設備と作業を観察し、課題を技術の要件へ翻訳する。

       空間：壁も保管ラックも描かない（01 物流センター運営との描き分け）。
       主役：設備を観察して拾い出した注目点と、それを技術の要件に変える作業。
       設備は「観察の対象」として奥に置き、手前は要件を起こす場にする。"""
    o = [_floor()]

    # --- 奥：観察の対象になる設備（搬送・検査・制御） ---
    o.append(conveyor(14, 10, 76, axis='x', w=14, z=13))
    for u in (18, 26, 36, 70, 80):
        o.append(case_box(u, 13.6, 13.4, s=6.8, h=4.8))
    o.append(sensor_gate(48, 10, w=14, z=25))
    o.append(control_panel(100, 8, w=13, d=7, h=27))
    o.append(_p(108, 26, h=21, facing='y', pose='reach', wear='vis', flip=True))
    o.append(conveyor(76, 26, 26, axis='y', w=13, z=13))
    o.append(case_box(78, 34, 13.4, s=6.6, h=4.6))
    o.append(rollcage(96, 54))

    # --- 搬送ロボットの走行（床の動線も観察の対象） ---
    o.append(route([(4, 36), (56, 36), (56, 74)], dash='7 5'))
    o.append(agv(18, 30, axis='x', load=True))

    # --- 観察：気づいた点を丸で囲み、引き出す（設計図の作法） ---
    o.append(callout(48, 17, 29, r=11.0, to=(0, -20)))
    o.append(callout(100, 15, 24, r=10.0, to=(16, -14)))
    o.append(callout(22, 36, 8, r=10.0, to=(-18, -14)))

    # --- 手前：現場で拾ったことを、その場で要件に起こす ---
    o.append(_p(30, 58, h=24, facing='x', pose='tablet', wear='vis'))
    o.append(_p(48, 60, h=22, facing='x', pose='talk', wear='work', flip=True))
    o.append(crate_stack(6, 62, 0, n=3, s=8.0, h=4.8))
    o.append(table(64, 58, w=38, d=20, h=12))
    o.append(_sheet(69, 62, 12.2, 26, 13, rows=3, cols=4,
                    red=[(72, 73), (90, 73), (90, 65)]))
    o.append(laptop(94, 62, 12.2))
    o.append(kiosk(110, 60, h=17, w=12, inner=c_flow(n=3)))

    # --- 現場 → FDE → 技術の要件 ---
    o.append(link((104, 12, 28), (37, 60, 18), lift=22, color=C_HELP, w=.6))
    o.append(link((37, 60, 18), (112, 60, 23), lift=18, color=RED, w=.6, dash='4 3'))
    return ''.join(o)


# ================================================================== 04
def s_system():
    """システム・プロダクト開発：物流現場で使われる仕組みを設計し、使われる状態まで見る。

       空間：執務室。壁は右奥の一面だけ。
       主役：開発の机（画面の中身まで描く）。手前右に、つくったものが使われている現場。"""
    o = [_floor()]
    o.append(backwall(44, 0, 82, 40, kind='office', ribs=5))
    o.append(wall_panel(50, 0, 13, 42, 24, c_plan()))              # 設計対象の平面と経路
    o.append(wall_panel(100, 0, 16, 20, 15, c_bars(5)))            # 稼働の様子
    o.append(server_rack(102, 24))
    o.append(server_rack(115, 24))

    # --- 主役：設計・実装・検証の机 ---
    o.append(_p(14, 22, h=22, facing='y', pose='sit', wear='casual'))
    o.append(_p(34, 22, h=22, facing='y', pose='sit_talk', wear='casual'))
    o.append(desk(2, 30, w=48, d=18, h=12,
                  screens=(c_plan(route=False, dock=False), c_code(), c_line())))
    o.append(_p(14, 54, h=22, facing='y', pose='sit', wear='casual'))
    o.append(desk(2, 62, w=38, d=18, h=12, screens=(c_code(), c_flow(n=3))))
    o.append(cabinet(2, 2, w=13, d=9, h=24, shelves=3, doors=True))

    # --- つくったものが、現場で使われている ---
    o.append(floor_mark(58, 54, 62, 26))
    o.append(kiosk(64, 58, h=17, w=13, inner=c_plan(route=True, dock=False)))
    o.append(_p(88, 60, h=21, facing='x', pose='scan', wear='vis'))
    o.append(rollcage(104, 58))
    o.append(crate_stack(104, 72, 0, n=2, s=8.0, h=4.8))
    o.append(link((72, 1, 34), (70, 58, 25), lift=22, color=RED, w=.6, dash='4 3'))
    return ''.join(o)


# ================================================================== 05
def s_dts():
    """配送・運行：バースでの積み込みと、安全・品質・時間を守る運行の組み立て。

       空間：屋外の構内。囲いは右奥の運行事務所だけ。
       主役：2台の車両とバース。"""
    o = [_floor()]

    # --- バースに後退してくる車と、積み込み中のバース ---
    o.append(truck(34, -30, axis='y', length=36, cab=12, h=20, detail=True))
    o.append(dock(2, 8, bays=2, bw=30, depth=14, h=12))
    o.append(backwall(74, 0, 52, 28, kind='office', ribs=4))       # 運行事務所
    o.append(wall_panel(78, 0, 8, 40, 18, c_sched(4)))             # 配車と運行の予定

    # --- 積み込み：カゴ車をバースへ送る ---
    o.append(floor_mark(2, 28, 52, 18))
    o.append(rollcage(6, 30))
    o.append(rollcage(22, 30))
    o.append(_p(16, 44, h=21, facing='x', pose='push', wear='helmet'))
    o.append(rollcage(22, 42))
    o.append(_p(40, 34, h=21, facing='y', pose='scan', wear='helmet'))
    o.append(pallet_stack(2, 58, n=2, w=18, d=13))
    o.append(rollcage(26, 62))
    o.append(crate_stack(44, 64, 0, n=3, s=8.0, h=4.8))

    # --- 構内の走行路と、出ていく車。運行を組む人 ---
    o.append(route([(2, 52), (124, 52)], dash='9 6'))
    o.append(line((2, 56, .3), (124, 56, .3), C_HELP, W_HAIR, dash='4 7'))
    o.append(_p(76, 38, h=21, facing='x', pose='clipboard', wear='work'))
    o.append(truck(66, 58, axis='x', length=56, cab=18, h=20, detail=True))
    return ''.join(o)


# ================================================================== 06
def s_sales():
    """営業・事業開発：顧客の要望の裏にある物流課題を、現場の図面から探す。

       空間：打ち合わせの場。壁は左奥の一面だけ、右奥はガラスの間仕切り。
       主役：大判の現場レイアウト図を広げた商談テーブル。"""
    o = [_floor()]
    o.append(backwall(0, 0, 74, 32, kind='office', ribs=4))
    o.append(wall_panel(6, 0, 11, 28, 18, c_plan()))               # 現場のレイアウト
    o.append(wall_panel(40, 0, 11, 26, 18, c_bars(4)))             # 改善の見立て
    o.append(partition(80, 2, 44, axis='x', h=21, glass=True))     # 右奥はガラスの間仕切り
    o.append(cabinet(108, 6, w=13, d=9, h=22, shelves=3, doors=True))

    # --- 主役：商談テーブルと、その上に広げた大判のレイアウト図 ---
    o.append(table(24, 34, w=66, d=30, h=12, skirt=True))
    o.append(_sheet(34, 39, 12.2, 42, 20, rows=4, cols=5,
                    red=[(37, 57), (71, 57), (71, 43), (54, 43)]))
    #   図面の上の、棚の並びと搬送の位置
    for k in range(4):
        o.append(box(38 + k * 9, 41.5, 12.25, 6.0, 5.0, .25,
                     stroke=C_EDGE, w=W_HAIR, top=C_FILL, left=C_FILL2, inner=False))
    o.append(laptop(27, 44, 12.2))
    o.append(laptop(80, 44, 12.2))

    # --- 顧客と、PAL。図面を挟んで向き合う ---
    o.append(_p(38, 26, h=22, facing='y', pose='sit', wear='suit'))
    o.append(_p(60, 26, h=22, facing='y', pose='sit', wear='suit'))
    o.append(_p(42, 72, h=22, facing='y', pose='sit_talk', wear='suit', flip=True))
    o.append(_p(66, 72, h=22, facing='y', pose='sit', wear='suit', flip=True))

    # --- 現場のレイアウトを指しながら説明する ---
    o.append(_p(12, 44, h=22, facing='x', pose='point', wear='suit'))
    o.append(link((14, 44, 20), (20, 1, 24), lift=12, color=C_HELP, w=.55))

    # --- 手前：持ち込んだ資料と、次の提案のための記録 ---
    o.append(table(10, 62, w=30, d=15, h=12))
    o.append(_sheet(14, 66, 12.2, 20, 8, rows=2, cols=3))
    o.append(laptop(34, 66, 12.2))
    o.append(_p(26, 78, h=22, facing='y', pose='clipboard', wear='suit', flip=True))
    o.append(cabinet(96, 62, w=13, d=9, h=20, shelves=3))
    o.append(crate_stack(112, 70, 0, n=2, s=8.0, h=4.8))
    return ''.join(o)


# ================================================================== 07
def s_mkt():
    """マーケティング：Webとコンテンツをつくり、反応を見て、新しい接点につなげる。

       空間：制作の場。壁は描かず、自立の大型ボードで奥をつくる。
       主役：画面の中身まで描いた制作デスク。"""
    o = [_floor()]
    o.append(partition(0, 6, 58, axis='x', h=20, glass=True))      # 執務室のガラス間仕切り
    o.append(board(68, 6, 13, 44, 26, c_wire(cards=3), span=32))   # 制作中のページ
    o.append(cabinet(108, 4, w=13, d=9, h=22, shelves=3))

    # --- 主役：制作デスク（ワイヤーフレーム・推移・ファネル） ---
    o.append(_p(16, 22, h=22, facing='y', pose='sit', wear='office'))
    o.append(_p(38, 22, h=22, facing='y', pose='sit_talk', wear='office'))
    o.append(desk(4, 30, w=50, d=20, h=12, pen=True,
                  screens=(c_wire(cards=2), c_line(), c_funnel())))
    o.append(cabinet(4, 2, w=13, d=9, h=22, shelves=3))

    # --- つくったものが届く先（接点） ---
    o.append(floor_mark(58, 50, 62, 28))
    o.append(kiosk(64, 56, h=16, w=13, inner=c_wire(cards=2)))
    o.append(table(88, 56, w=32, d=16, h=12))
    o.append(laptop(92, 62, 12.2))
    o.append(_sheet(106, 60, 12.2, 11, 8, rows=3, cols=2))
    o.append(_p(80, 72, h=22, facing='x', pose='talk', wear='office'))

    # --- 反応を見て、つくり直す ---
    o.append(crate_stack(10, 60, 0, n=2, s=8.0, h=4.6))
    o.append(table(22, 62, w=30, d=15, h=12))
    o.append(_sheet(26, 66, 12.2, 20, 8, rows=2, cols=3))
    o.append(_p(38, 78, h=22, facing='y', pose='clipboard', wear='office', flip=True))
    o.append(link((60, 7, 34), (70, 56, 23), lift=18, color=RED, w=.6, dash='4 3'))
    o.append(link((70, 56, 23), (94, 56, 18), lift=10, color=C_HELP, w=.55))
    return ''.join(o)


# ================================================================== 08
def s_staffing():
    """人材派遣営業：現場の人員課題に向き合い、配置と仕組みの活用まで提案する。

       空間：壁は描かない。左＝配置を決める場、右＝実際の配置先。床の区画で分ける。
       主役：配置表と、そこから現場の一人ひとりへ伸びる対応。"""
    o = [_floor()]

    # --- 左：配置を決める ---
    o.append(floor_mark(2, 26, 44, 54))
    o.append(board(2, 6, 12, 42, 26, c_matrix(5, 6), span=30))
    o.append(kiosk(6, 44, h=17, w=12, inner=c_rows(4)))            # 勤怠の端末
    o.append(cabinet(32, 44, w=13, d=9, h=20, shelves=3))

    # --- 右：配置先の物流現場 ---
    o.append(conveyor(56, 4, 68, axis='x', w=13, z=12))
    for u in (60, 68, 92, 108):
        o.append(case_box(u, 6.6, 12.4, s=6.6, h=4.6))
    o.append(rack(56, 20, bays=2, levels=2, bw=26, depth=10, lh=11))
    o.append(rollcage(112, 24))
    o.append(_p(62, 24, h=21, facing='y', pose='scan', wear='vis'))
    o.append(_p(92, 26, h=21, facing='y', pose='carry', wear='vis'))
    o.append(_p(110, 46, h=21, facing='x', pose='push', wear='vis'))
    o.append(rollcage(116, 44))
    o.append(pallet_stack(86, 56, n=2, w=18, d=13))

    # --- 配置表と、実際に入っている現場の対応 ---
    for a, b in (((44, 8, 30), (63, 24, 18)),
                 ((44, 8, 25), (93, 26, 18)),
                 ((44, 8, 20), (111, 46, 18))):
        o.append(link(a, b, lift=20, color=C_HELP, w=.55))

    # --- 派遣営業（ジャケット）が、現場の担当と話す ---
    o.append(_p(44, 68, h=22, facing='x', pose='talk', wear='suit'))
    o.append(_p(66, 70, h=21, facing='x', pose='stand', wear='vis', flip=True))
    o.append(route([(2, 78), (122, 78)], dash='5 6'))
    return ''.join(o)


# ================================================================== 09
def s_corp():
    """コーポレート：人と組織を支えながら、社内の仕組み自体も整えていく。

       空間：執務室。壁は左手の一面と、右奥の短い一面。
       主役：面談のブースと、社内の相談を受けるカウンター。"""
    o = [_floor()]
    o.append(sidewall(0, 0, 70, 30, kind='office', ribs=5))
    o.append(window(0, 30, 26, z=12, h=13))
    o.append(backwall(80, 0, 46, 28, kind='office', ribs=3))
    o.append(wall_panel(84, 0, 9, 32, 16, c_tree()))               # 組織と役割
    o.append(cabinet(10, 2, w=14, d=9, h=24, shelves=3, doors=True))
    o.append(cabinet(26, 2, w=14, d=9, h=24, shelves=3))
    o.append(cabinet(44, 2, w=14, d=9, h=24, shelves=3, doors=True))

    # --- 面談のブース ---
    o.append(partition(26, 20, 46, axis='x', h=17))
    o.append(partition(26, 20, 26, axis='y', h=17))
    o.append(_p(44, 26, h=22, facing='y', pose='sit', wear='office'))
    o.append(table(36, 34, w=28, d=14, h=12))
    o.append(laptop(40, 39, 12.2))
    o.append(_p(48, 52, h=22, facing='y', pose='sit_talk', wear='suit', flip=True))

    # --- 社内からの相談を受けるカウンター ---
    o.append(counter(84, 32, w=34, d=11, h=14))
    o.append(_p(102, 26, h=22, facing='y', pose='talk', wear='office'))
    o.append(_p(98, 54, h=22, facing='y', pose='point', wear='office', flip=True))
    o.append(cabinet(110, 62, w=13, d=9, h=20, shelves=3))

    # --- 管理業務の机 ---
    o.append(_p(14, 56, h=22, facing='y', pose='sit', wear='office'))
    o.append(desk(2, 64, w=42, d=16, h=12, screens=(c_matrix(4, 5), c_rows(6))))
    o.append(crate_stack(68, 70, 0, n=2, s=8.0, h=4.8))
    return ''.join(o)


SCENES = [
    ('bpo', s_bpo), ('clean', s_clean), ('fde', s_fde),
    ('system', s_system), ('dts', s_dts), ('sales', s_sales),
    ('mkt', s_mkt), ('staffing', s_staffing), ('corp', s_corp),
]
