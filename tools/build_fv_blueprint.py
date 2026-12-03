#!/usr/bin/env python3
# ============================================================
# ===== FV 背景（物流エコシステムの設計図）の生成 =====
#
# HOME のファーストビュー背景を、アイソメトリックの工業設計図として作る。
#   ・投影は真アイソメトリック（30度）。建物・設備・人・車両で角度と縮尺を共通にする。
#   ・白地にグレーの線画。PALレッドは稼働信号・データの流れに限定する。
#   ・同じ床の上にあるものは1つの <g> にまとめ、パララックスで位置関係が崩れないようにする。
#
#   使い方:
#     python3 -I tools/build_fv_blueprint.py            SVGとモーションCSSを書き出す
#     python3 -I tools/build_fv_blueprint.py --check    現在のファイルと一致するか確認
#     python3 -I tools/build_fv_blueprint.py --apply    正本HTML・CSSへ反映する
#
# 構成ファイル
#   fv_iso.py     投影と線の階層
#   fv_parts.py   建屋・ラック・コンベヤ・仕分け・AGV・カゴ車
#   fv_people.py  人物・トラック・ドック・管制デスク・サーバ
#   fv_scene.py   構図（左＝物流センター／右＝輸配送・FDE・開発）
#   fv_anim.py    モーション（移動量は設計図の座標から投影して求める）
# ============================================================
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import fv_scene
import fv_anim
import svg_min

HTML = os.path.join(ROOT, 'site', 'redesign', 'newtop-c-v2.html')
CSS = os.path.join(ROOT, 'site', 'redesign', 'assets', 'css', 'pal-home-fv.css')
CHECK = '--check' in sys.argv
APPLY = '--apply' in sys.argv

M_START = '/* ===== PAL-FV-MOTION v3 START'
M_END = '/* ===== PAL-FV-MOTION v3 END ===== */'

# ------------------------------------------------------------------
# 背景の線はニュートラルグレーに置き換える。
# 中央の黒と赤のタイポグラフィを主役にするため、背景に純黒・濃い黒は使わない。
# 濃度は「外形線 → 内部構造線 → 補助線」の順に落とし、一律には薄くしない。
# fv_iso の定数は CROSSOVER セクション（home の相関図）と共用しているので、
# 定数そのものは変えず、FVの出力に対してだけ置き換える。
# ------------------------------------------------------------------
PALETTE = {
    '#5F6873': '#969CA3',   # 建物・主要設備の外形線
    '#848D97': '#A5ABB2',   # 設備の輪郭線
    '#A8B1BA': '#B5BBC2',   # 内部構造線
    '#C7CDD4': '#CDD1D6',   # 床面・搬送ルート
    '#F4F5F6': '#F5F6F7',   # 薄い面塗り
    '#9AA0A5': '#B5BBC2',   # データ信号（赤以外）
}


# 色を薄くしたぶん、主要な外形線だけ線幅を少し上げて輪郭が消えないようにする。
WIDTHS = {'stroke-width="1.3"': 'stroke-width="1.5"',
          'stroke-width="0.95"': 'stroke-width="1.08"',
          'stroke-width=".95"': 'stroke-width="1.08"'}


def recolor(svg):
    for old, new in PALETTE.items():
        svg = svg.replace(old, new).replace(old.lower(), new)
    for old, new in WIDTHS.items():
        svg = svg.replace(old, new)
    return svg


def main():
    # ===== FV-SVG-MIN v1 START =====
    # 設計図のバイト数を減らす。絵は一切簡略化しない（形・線・階層・色はそのまま）。
    # クラス名は残す：CSSアニメーションが palfv-* を指しているため、落とすと動きが止まる。
    # <animateMotion> を直接ぶら下げた属性なし <g> も残す（親を外すと動く対象が変わる）。
    # 「固定部分を外部SVG化し、可動部だけインラインに残す」案は採らない。
    #   描画順（painter's algorithm）が x+y の通し順で前後関係を作っているため、
    #   2つに割ると重なり（AGVがラックの手前／奥に入る関係）が崩れる。
    svg = svg_min.minify(recolor(fv_scene.build()), keep_class=True)
    # ===== FV-SVG-MIN v1 END =====
    # 図形から計算したモーション（運用モニタの現在地など）を後ろへ足す。
    css = fv_anim.css() + ''.join(fv_scene.EXTRA_CSS)
    print(f'  SVG : {len(svg):,} bytes')
    print(f'  CSS : {len(css):,} bytes')

    # --- 干渉検証（設備・人物・AGVの占有範囲を全周期でつき合わせる）---
    bad = 0
    for label, zones in (('左（FIELD OPERATIONS）', fv_scene.ZL),
                         ('右（DIGITAL ENGINEERING）', fv_scene.ZR)):
        rep = zones.report(cycle=60)
        bad += len(rep)
        print(f'  干渉検証 {label}：固定 {len(zones.fixed)} / 走行 {len(zones.moving)} → '
              + ('問題なし' if not rep else f'{len(rep)} 件'))
        for r in rep:
            print('      ×', r)
    if bad and APPLY:
        print('  干渉が残っているため反映を中止します。')
        sys.exit(2)

    # --- 純黒が混ざっていないか ---
    import re as _re
    darks = sorted(set(c.upper() for c in _re.findall(r'#([0-9A-Fa-f]{6})', svg)
                       if int(c[:2], 16) + int(c[2:4], 16) + int(c[4:], 16) < 330
                       and c.upper() != 'E60012'))
    print('  背景の濃い色：', ', '.join('#' + d for d in darks) if darks else 'なし（純黒・濃色は不使用）')

    html = open(HTML, encoding='utf-8').read()
    cur = re.search(r'<svg\b[^>]*class="palfv__map".*?</svg>', html, re.S)
    same_svg = bool(cur) and cur.group(0) == svg

    cssfile = open(CSS, encoding='utf-8').read()
    i, j = cssfile.index(M_START), cssfile.index(M_END) + len(M_END)
    block = cssfile[:i] + M_START + '：tools/fv_anim.py が生成。手で直さないこと ===== */\n' \
        + css.strip() + '\n' + M_END + cssfile[j:]
    same_css = block == cssfile
    print('  正本HTML：', '一致' if same_svg else '差分あり',
          '／ 正本CSS：', '一致' if same_css else '差分あり')

    if CHECK:
        sys.exit(0 if (same_svg and same_css) else 1)
    if APPLY:
        if not same_svg:
            html = html[:cur.start()] + svg + html[cur.end():]
            open(HTML, 'w', encoding='utf-8').write(html)
        if not same_css:
            open(CSS, 'w', encoding='utf-8').write(block)
        print('  正本HTML・CSSへ反映しました。tools/build_home.py で home.html を作り直してください。')


if __name__ == '__main__':
    main()
