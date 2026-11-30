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

import fv_scene, fv_anim

HTML = os.path.join(ROOT, 'site', 'redesign', 'newtop-c-v2.html')
CSS = os.path.join(ROOT, 'site', 'redesign', 'assets', 'css', 'pal-home-fv.css')
CHECK = '--check' in sys.argv
APPLY = '--apply' in sys.argv


def main():
    svg = fv_scene.build()
    css = fv_anim.css()
    print(f'  SVG : {len(svg):,} bytes')
    print(f'  CSS : {len(css):,} bytes')

    html = open(HTML, encoding='utf-8').read()
    cur = re.search(r'<svg class="palfv__map".*?</svg>', html, re.S)
    same = bool(cur) and cur.group(0) == svg
    print('  現在の正本と', '一致' if same else '差分あり')

    if CHECK:
        sys.exit(0 if same else 1)
    if APPLY and not same:
        html = html[:cur.start()] + svg + html[cur.end():]
        open(HTML, 'w', encoding='utf-8').write(html)
        print('  正本HTMLへ反映しました。tools/build_home.py で home.html を作り直してください。')


if __name__ == '__main__':
    main()
