# -*- coding: utf-8 -*-
"""===== PAL FV 背景：モーション =====
設計図の座標から移動量を計算して CSS を書き出す。
画面上の見た目で数字を決めず、世界座標の移動を投影して求める。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fv_iso import iso

def mv(dx=0, dy=0, dz=0):
    """世界座標の移動量 → ローカル画面座標の移動量"""
    a = iso(0, 0, 0); b = iso(dx, dy, dz)
    return (b[0] - a[0], b[1] - a[1])


# --- 動かすものと、その移動（世界座標）---
#   AGV は床に引いた通路の直線区間だけを走る。車体の向きと進行方向は一致。
#   delay は負の値にして、開始時点ですでに通路上に分散している状態にする
#   （正の delay だと待機中に同じ位置へ重なるため）。
#   端は opacity で出入りさせ、瞬間移動を見せない。
AGV = [
    # (class, 移動, 周期, 開始オフセット秒, 受け渡し停止 (t0,t1,frac) or None)
    # ===== LEFT-LANE v4：レーン2本・3台 → レーン1本・2台 =====
    # ソーターと画面上で重なっていた受け渡し動線（レーンB）を廃止し、
    # 走行距離も 164 → 140 に短縮した（誘導コンベヤの手前で止める）。
    # 動きの量を増やさないことを優先し、台数も減らしている。
    ('palfv-agv-0', dict(dx=140), 12.0, 0.0, None),            # 搬送通路
    ('palfv-agv-1', dict(dx=140), 12.0, 6.0, None),            # 半周期ずらし
    ('palfv-agv-3', dict(dx=86),  12.0, 1.0, None),            # 右：現場の搬送
]
# コンベヤ上の荷物（左の仕分けライン：-x へ流れる／右の現場ライン：+x へ流れる）
PKG = ('palfv-pkg', dict(dx=-112), 9.0, 7)   # x=200 → 88（搬送面 84〜210 の内側）
PKG2 = ('palfv-pkg2', dict(dx=54), 7.5, 4)   # 右・現場ライン：x=10 → 64（搬送面 4〜72 の内側）
PKG3 = ('palfv-pkg3', dict(dx=42), 6.5, 3)   # 右・検証ライン：x=156 → 198（搬送面 152〜208 の内側）


def css():
    o = []
    o.append("""
/* ============================================================
   ===== PAL-HOME-FV v3：物流エコシステムの設計図の動き =====
   設計図そのものは固定し、その中で動くもの（AGV・荷物・車両・
   データ信号・画面表示）だけを動かす。
   建物・ラック・床など動く必要のない構造物は固定する。
   移動量は設計図の世界座標から投影して求めた値。
   ============================================================ */""")

    # --- 初回：設計図が描かれる ---
    o.append("""
/* --- A. 設計図の初回描画（構造線・搬送経路・接続線が引かれる） --- */
.palfv .palfv-draw{stroke-dasharray:1;stroke-dashoffset:0;
  animation:palfv-draw 1.25s backwards cubic-bezier(.25,.9,.3,1)}
@keyframes palfv-draw{from{stroke-dashoffset:1}}
.palfv .palfv-l-plant .palfv-draw:nth-of-type(3n)  {animation-duration:1.45s}
.palfv .palfv-l-plant .palfv-draw:nth-of-type(4n+1){animation-duration:1.1s;animation-delay:.12s}
.palfv .palfv-l-panel .palfv-draw                  {animation-delay:.2s}
.palfv .palfv-l-net   .palfv-draw                  {animation-duration:1.5s;animation-delay:.34s}
/* 搬送ルートの床の線も引かれる */
.palfv .palfv-route{stroke-dasharray:1;stroke-dashoffset:0;
  animation:palfv-draw 1.3s .18s backwards cubic-bezier(.25,.9,.3,1)}
.palfv .palfv-l-plant{animation:palfv-bgin .85s .06s backwards ease-out}
.palfv .palfv-l-panel{animation:palfv-bgin .85s .20s backwards ease-out}
.palfv .palfv-l-net  {animation:palfv-bgin .9s .34s backwards ease-out}
.palfv .palfv-l-far  {animation:palfv-bgin .9s .05s backwards ease-out}""")

    # --- AGV ---
    o.append("""
/* --- B. AGV・AMR が通路を走る
       ・ソーター／コンベヤ／ラック／人物の占有範囲とは重ならない帯だけを走る
       ・一方通行。前進と後退の繰り返しはしない
       ・端は不透明度で出入りさせ、折り返しの瞬間移動を見せない
       ・レーンBの1台は受け渡しコンベヤの手前で停止してから抜ける --- */
.palfv .palfv-agv{will-change:transform}""")
    for cls, d, dur, delay, hold in AGV:
        sx, sy = mv(**d)
        if hold:
            t0, t1, f = hold
            o.append(f"""@keyframes {cls}-run{{
  0%   {{transform:translate(0,0);opacity:0}}
  6%   {{opacity:1}}
  {t0}%  {{transform:translate({sx*f:.2f}px,{sy*f:.2f}px)}}
  {t1}%  {{transform:translate({sx*f:.2f}px,{sy*f:.2f}px)}}
  88%  {{opacity:1}}
  100% {{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:0}}
}}
.palfv .{cls}{{animation:{cls}-run {dur}s -{delay}s linear infinite}}""")
        else:
            o.append(f"""@keyframes {cls}-run{{
  0%  {{transform:translate(0,0);opacity:0}}
  6%  {{opacity:1}}
  88% {{opacity:1}}
  100%{{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:0}}
}}
.palfv .{cls}{{animation:{cls}-run {dur}s -{delay}s linear infinite}}""")

    # --- コンベヤ上の荷物 ---
    for tag, (cls, d, dur, n) in (('左：仕分けライン', PKG), ('右：現場ライン', PKG2),
                                  ('右：検証ライン', PKG3)):
        sx, sy = mv(**d)
        o.append(f"""
/* --- C. コンベヤ上の荷物が搬送面の上だけを一方向に流れる（{tag}） --- */
@keyframes {cls}-run{{
  0%  {{transform:translate(0,0);opacity:0}}
  5%  {{opacity:1}}
  82% {{opacity:1}}
  100%{{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:0}}
}}
.palfv .{cls}{{will-change:transform}}""")
        for i in range(n):
            o.append(f".palfv .{cls}-{i}{{animation:{cls}-run {dur}s "
                     f"-{i * dur / n:.2f}s linear infinite}}")

    # --- データ信号 ---
    o.append("""
/* --- F. 現場データの流れ：設備・人・車両 → 取得 → 連携 → 統合 → 分析 → 現場改善
       意味のある接続ラインの上だけを流す。赤は中央の1本に限定する。 --- */
.palfv .palfv-sig{opacity:0}
@keyframes palfv-sig{
  0%  {stroke-dashoffset:1;opacity:0}
  10% {opacity:.95}
  85% {opacity:.95}
  100%{stroke-dashoffset:0;opacity:0}
}
.palfv .palfv-sig-0{animation:palfv-sig 5.4s 1.4s linear infinite}
.palfv .palfv-sig-1{animation:palfv-sig 6.8s 2.4s linear infinite}
.palfv .palfv-sig-2{animation:palfv-sig 4.8s 3.2s linear infinite}
.palfv .palfv-sig-3{animation:palfv-sig 7.6s 1.8s linear infinite}
.palfv .palfv-sig-4{animation:palfv-sig 6.1s 4.0s linear infinite}
.palfv .palfv-sig-5{animation:palfv-sig 8.0s 2.9s linear infinite}

/* 接続点は静止させる。
   線の上を走る信号でデータの流れは伝わるので、点そのものを明滅させる必要がない。
   12個の点が別々の周期で明滅すると、意味のないちらつきになる。 */
.palfv .palfv-node{opacity:.55}""")

    # --- 設備の稼働合図・画面 ---
    o.append("""
/* --- E/G. 設備の稼働合図と、管制画面の中の変化 --- */
@keyframes palfv-blink{0%,100%{opacity:.25}50%{opacity:1}}
/* 明滅させるのは「稼働していることに意味がある設備」だけに絞る。
   AGVの稼働灯と、センサ柱・制御盤の表示灯の2種類。
   サーバラックのLEDは汎用的なIT装飾になるため点灯したままにする。 */
.palfv .palfv-agvsig{animation:palfv-blink 1.6s linear infinite}
.palfv .palfv-ledp  {animation:palfv-blink 2.4s .6s linear infinite}
.palfv .palfv-led-1,
.palfv .palfv-led-3 {opacity:.8}

/* 作業者のバーコード読み取り（腕は動かさず、読み取りの合図だけ出す） */
@keyframes palfv-scan{0%,70%,100%{opacity:0}78%,92%{opacity:1}}
.palfv .palfv-scanbeam{animation:palfv-scan 4.6s 2.0s linear infinite}
/* FDE のタブレット画面 */
@keyframes palfv-tablet{0%,100%{opacity:.25}45%{opacity:.75}}
.palfv .palfv-tablet{animation:palfv-tablet 5.2s 1.8s ease-in-out infinite}

/* 管制モニタ：稼働率のバーが更新される */
.palfv .palfv-bar{transform-box:fill-box;transform-origin:left center}
@keyframes palfv-bar{from{transform:scaleX(.45)}to{transform:scaleX(1)}}
.palfv .palfv-bar-0{animation:palfv-bar 5.2s 1.8s ease-in-out infinite alternate}
.palfv .palfv-bar-1{animation:palfv-bar 6.4s 2.5s ease-in-out infinite alternate}
.palfv .palfv-bar-2{animation:palfv-bar 4.6s 3.2s ease-in-out infinite alternate}
.palfv .palfv-bar-3{animation:palfv-bar 7.8s 2.1s ease-in-out infinite alternate}
/* 管制モニタ：作業進捗の折れ線が引かれ直す */
.palfv .palfv-trend{stroke-dasharray:1;animation:palfv-trend 9s 2.2s ease-in-out infinite}
@keyframes palfv-trend{0%{stroke-dashoffset:1}45%,100%{stroke-dashoffset:0}}""")

    # --- 右：設備からシステムへのデータ供給 ---
    o.append("""
/* --- H. 現場設備 → 収集 → 画面：意味のある経路だけにデータを流す --- */
.palfv .palfv-feed{stroke-dasharray:.1 .9;stroke-dashoffset:1}
@keyframes palfv-feed{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
.palfv .palfv-feed-sorter{animation:palfv-feed 3.4s  -0.0s linear infinite}
.palfv .palfv-feed-sensor{animation:palfv-feed 4.1s  -1.2s linear infinite}
.palfv .palfv-feed-agv   {animation:palfv-feed 3.8s  -2.1s linear infinite}
.palfv .palfv-feed-tablet{animation:palfv-feed 4.6s  -0.7s linear infinite}
.palfv .palfv-feed-mon1  {animation:palfv-feed 3.6s  -2.6s linear infinite}
.palfv .palfv-feed-mon2  {animation:palfv-feed 4.3s  -1.6s linear infinite}
.palfv .palfv-feed-board {animation:palfv-feed 5.0s  -3.0s linear infinite}
.palfv .palfv-hub{transform-box:fill-box;transform-origin:center}
@keyframes palfv-hub{0%,100%{opacity:.5;transform:scale(1)}50%{opacity:1;transform:scale(1.25)}}
.palfv .palfv-hub{animation:palfv-hub 3.4s ease-in-out infinite}""")

    # --- 停止時・動きを減らす設定のときの静止位置 ---
    #   animation を切ると全部が keyframe 0% の位置に戻るため、
    #   同じ経路を時間差で走っているもの（AGV2台・コンベヤ上の荷物）が
    #   1点に積み重なってしまう。開始オフセット分だけ進めた位置に置き直す。
    #   .palfv-agv の transform:none（正本CSS側）に勝つよう、クラスを2つ重ねる。
    o.append("""
/* --- 停止時・動きを減らす設定のときの静止位置
       （時間差で走るものが1点に重ならないようにする） --- */""")
    rules = []
    for cls, d, dur, delay, hold in AGV:
        f = (delay % dur) / dur
        if f <= 0.001:
            continue
        sx, sy = mv(**{k: v * f for k, v in d.items()})
        rules.append((f'.palfv-agv.{cls}', sx, sy))
    for cls, d, dur, n in (PKG, PKG2, PKG3):
        for i in range(1, n):
            sx, sy = mv(**{k: v * i / n for k, v in d.items()})
            rules.append((f'.{cls}.{cls}-{i}', sx, sy))
    for sel, sx, sy in rules:
        o.append(f'.palfv.is-static {sel}{{transform:translate({sx:.2f}px,{sy:.2f}px)}}')
    o.append('@media (prefers-reduced-motion: reduce){')
    for sel, sx, sy in rules:
        o.append(f'  .palfv {sel}{{transform:translate({sx:.2f}px,{sy:.2f}px)}}')
    o.append('}')

    # --- 停止・配慮 ---
    o.append("""
/* --- 停止ボタンと prefers-reduced-motion --- */
/* 停止ボタンは .is-static を付ける（JS 側と対応）。停止時も設計図は完成状態のまま。 */
@media (prefers-reduced-motion: reduce){
  .palfv .palfv__map *{animation:none !important}
  .palfv .palfv-sig,.palfv .palfv-feed{opacity:0}
  .palfv .palfv-agv,.palfv .palfv-pkg,.palfv .palfv-pkg2,.palfv .palfv-pkg3{opacity:1}
  .palfv .palfv-draw{stroke-dashoffset:0}
}""")

    return '\n'.join(o)


if __name__ == '__main__':
    out = css()
    open('fv-anim.css', 'w', encoding='utf-8').write(out)
    print('bytes', len(out))
    for cls, d, dur, delay, hold in AGV:
        print(' ', cls, d, '->', tuple(round(v, 1) for v in mv(**d)))
