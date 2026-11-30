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
#   AGV は通路に沿った直線走行。車体の向きと進行方向を一致させるため、
#   曲がらない区間だけを走らせ、端で設備の背後／画面外に入って再開する。
AGV = [
    ('palfv-agv-0', dict(dx=152),  11.0, 0.0),    # 奥の通路を +x へ
    ('palfv-agv-1', dict(dx=152),  13.5, 4.2),    # 手前の通路を +x へ
    ('palfv-agv-2', dict(dy=58),    8.5, 2.0),    # 右端の通路を +y へ
]
PKG = ('palfv-pkg', dict(dx=126), 9.0, 7)          # コンベヤ上の荷物（7個）
TRUCK = [
    ('palfv-truck-0', dict(dy=0),  0, 0),          # 接車中（動かさない）
    ('palfv-truck-1', dict(dy=34), 16.0, 6.0),     # バースへ後退
]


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
/* --- B. AGV・AMR が通路を走る（直線区間。車体の向きは進行方向と一致） --- */
.palfv .palfv-agv{will-change:transform}""")
    for i, (cls, d, dur, delay) in enumerate(AGV):
        sx, sy = mv(**d)
        o.append(f"""@keyframes {cls}-run{{
  0%  {{transform:translate(0,0);opacity:0}}
  6%  {{opacity:1}}
  88% {{opacity:1}}
  100%{{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:0}}
}}
.palfv .{cls}{{animation:{cls}-run {dur}s {delay}s linear infinite}}""")

    # --- コンベヤ上の荷物 ---
    sx, sy = mv(**PKG[1])
    o.append(f"""
/* --- C. コンベヤ上の荷物が一方向に流れ、仕分け点で分岐する --- */
@keyframes palfv-pkg-run{{
  0%  {{transform:translate(0,0);opacity:0}}
  5%  {{opacity:1}}
  82% {{opacity:1}}
  100%{{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:0}}
}}
.palfv .palfv-pkg{{will-change:transform}}""")
    n = PKG[3]
    for i in range(n):
        o.append(f".palfv .palfv-pkg-{i}{{animation:palfv-pkg-run {PKG[2]}s "
                 f"{i * PKG[2] / n:.2f}s linear infinite}}")

    # --- トラック ---
    o.append("""
/* --- D. 輸配送：1台はバースへ後退、1台は接車したまま荷役 --- */""")
    for cls, d, dur, delay in TRUCK:
        if dur == 0:
            o.append(f".palfv .{cls}{{/* 接車中。動かさない */}}")
            continue
        sx, sy = mv(**d)
        o.append(f"""@keyframes {cls}-back{{
  0%  {{transform:translate(0,0);opacity:0}}
  8%  {{opacity:1}}
  70% {{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:1}}
  94% {{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:1}}
  100%{{transform:translate({sx:.2f}px,{sy:.2f}px);opacity:0}}
}}
.palfv .{cls}{{animation:{cls}-back {dur}s {delay}s cubic-bezier(.4,0,.5,1) infinite}}""")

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

/* 接続点の明滅（データが届いた合図） */
.palfv .palfv-node{transform-box:fill-box;transform-origin:center}
@keyframes palfv-node{
  0%,100%{opacity:.35;transform:scale(1)}
  50%    {opacity:1;transform:scale(1.5)}
}
.palfv .palfv-node:nth-of-type(6n+1){animation:palfv-node 3.6s 1.6s ease-in-out infinite}
.palfv .palfv-node:nth-of-type(6n+2){animation:palfv-node 4.4s 2.3s ease-in-out infinite}
.palfv .palfv-node:nth-of-type(6n+3){animation:palfv-node 5.2s 1.9s ease-in-out infinite}
.palfv .palfv-node:nth-of-type(6n+4){animation:palfv-node 4.0s 3.1s ease-in-out infinite}
.palfv .palfv-node:nth-of-type(6n+5){animation:palfv-node 5.8s 2.7s ease-in-out infinite}
.palfv .palfv-node:nth-of-type(6n)  {animation:palfv-node 4.8s 3.8s ease-in-out infinite}""")

    # --- 設備の稼働合図・画面 ---
    o.append("""
/* --- E/G. 設備の稼働合図と、管制画面の中の変化 --- */
@keyframes palfv-blink{0%,100%{opacity:.25}50%{opacity:1}}
.palfv .palfv-agvsig{animation:palfv-blink 1.6s linear infinite}
.palfv .palfv-ledp  {animation:palfv-blink 2.4s .6s linear infinite}
.palfv .palfv-led-1 {animation:palfv-blink 1.9s .2s linear infinite}
.palfv .palfv-led-3 {animation:palfv-blink 2.7s .9s linear infinite}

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

    # --- 停止・配慮 ---
    o.append("""
/* --- 停止ボタンと prefers-reduced-motion --- */
/* 停止時も設計図は完成状態のまま。動くものは定位置で静止させる。 */
.palfv.is-paused .palfv__map *{animation-play-state:paused !important}
@media (prefers-reduced-motion: reduce){
  .palfv .palfv__map *{animation:none !important}
  .palfv .palfv-sig{opacity:0}
  .palfv .palfv-agv,
  .palfv .palfv-pkg,
  .palfv .palfv-truck-1{opacity:1}
  .palfv .palfv-draw{stroke-dashoffset:0}
}""")
    return '\n'.join(o)


if __name__ == '__main__':
    out = css()
    open('fv-anim.css', 'w', encoding='utf-8').write(out)
    print('bytes', len(out))
    for cls, d, dur, delay in AGV:
        print(' ', cls, d, '->', tuple(round(v, 1) for v in mv(**d)))
