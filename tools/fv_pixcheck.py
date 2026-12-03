# -*- coding: utf-8 -*-
"""
===== FV 背景：画面上の干渉検証（ピクセル実測） =====

fv_zones.py は「床の上で平面的に重なっているか」だけを見る。
しかしアイソメトリックでは、床の上で離れていても、
高さと奥行きの投影で画面上は重なって見えることがある。
AGVがソーターの上を横切って見えたのは、この種類の重なりだった。

ここでは実際に Chrome で描画し、指定した2つのグループの
インクのピクセルが重なっているかを数える。
走行体は1周期を等分してサンプリングし、その和集合（掃引した見え方）で見る。

  python3 fv_pixcheck.py            … 既定の組み合わせを検証
  python3 fv_pixcheck.py --save     … マスク画像も書き出す

終了コード 0＝重なりなし／1＝重なりあり。
"""
import os, sys, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fv_scene, fv_anim, svg_min
import build_fv_blueprint as B

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SCALE = 2
FRAMES = 14           # 1周期あたりのサンプル数（走行体の掃引）

# 「画面上でも重なってはいけない」組み合わせ。
#   §03：AGVの移動経路と、ソーター／コンベヤ周辺の動きが重なって見えないこと
PAIRS = [
    ('左：AGV', '.palfv-agv-0,.palfv-agv-1',
     '左：仕分けライン', '.palfv-sortline'),
]


def _svg():
    return svg_min.minify(B.recolor(fv_scene.build()), keep_class=True)


def _frame_css(idx, moving):
    """1フレーム分のCSS。moving=False なら動きを止めて初期位置で描く。"""
    css = fv_anim.css().replace('.palfv ', '#f%d ' % idx)
    if not moving:
        return css + '\n#f%d *{animation:none !important}' % idx
    out = [css]
    for cls, d, dur, delay, hold in fv_anim.AGV:
        t = dur * idx / FRAMES
        out.append('#f%d .%s{animation-delay:-%.3fs !important;'
                   'animation-play-state:paused !important}' % (idx, cls, t))
    for cls, d, dur, n in (fv_anim.PKG, fv_anim.PKG2, fv_anim.PKG3):
        for i in range(n):
            t = dur * idx / FRAMES + i * dur / n
            out.append('#f%d .%s-%d{animation-delay:-%.3fs !important;'
                       'animation-play-state:paused !important}' % (idx, cls, i, t))
    return '\n'.join(out)


def render(sel, moving, path, svg=None):
    """sel のグループだけを可視にして、1周期分を重ね描きした画像を作る。"""
    svg = svg or _svg()
    n = FRAMES if moving else 1
    head = ['<meta charset=utf-8><style>html,body{margin:0;background:#fff}',
            '.w{position:absolute;top:0;left:0;width:%dpx;height:%dpx}' % (fv_scene.VB_W, fv_scene.VB_H),
            '.w .palfv__map{display:block;width:100%;height:100%}',
            # 指定したグループ以外は描かない（白のまま）
            '.w .palfv__map,.w .palfv__map *{visibility:hidden}']
    head.append(''.join('.w %s,.w %s *{visibility:visible}' % (s, s) for s in sel.split(',')))
    for i in range(n):
        head.append(_frame_css(i, moving))
    body = ''.join('<div class="w" id="f%d">%s</div>' % (i, svg) for i in range(n))
    html = ''.join(head) + '</style>' + body
    f = tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8')
    f.write(html); f.close()
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--force-device-scale-factor=%d' % SCALE,
                    '--window-size=%d,%d' % (fv_scene.VB_W, fv_scene.VB_H),
                    '--screenshot=' + path, 'file://' + f.name],
                   capture_output=True)
    os.unlink(f.name)
    return path


def mask(path, thr=236):
    """白地の上に描かれたインクを拾う。薄い補助線も拾えるよう閾値は高めにする。"""
    from PIL import Image
    im = Image.open(path).convert('L')
    return im, im.point(lambda v: 255 if v < thr else 0)


def check(save=False):
    from PIL import Image
    tmp = tempfile.mkdtemp()
    svg = _svg()
    bad = 0
    for an, asel, bn, bsel in PAIRS:
        pa = os.path.join(tmp, 'a.png'); pb = os.path.join(tmp, 'b.png')
        render(asel, True, pa, svg)
        render(bsel, False, pb, svg)
        _, ma = mask(pa); _, mb = mask(pb)
        inter = Image.composite(ma, Image.new('L', ma.size, 0), mb)
        na = sum(ma.histogram()[255:]); nb = sum(mb.histogram()[255:])
        ni = sum(inter.histogram()[255:])
        px = SCALE * SCALE
        print('  %s(%d px) × %s(%d px) → 重なり %d px' %
              (an, na // px, bn, nb // px, ni // px))
        if save:
            d = os.path.dirname(os.path.abspath(__file__))
            ma.save(os.path.join(d, 'pixcheck_a.png'))
            mb.save(os.path.join(d, 'pixcheck_b.png'))
            inter.save(os.path.join(d, 'pixcheck_x.png'))
        if ni:
            bad += 1
    return bad


if __name__ == '__main__':
    n = check('--save' in sys.argv)
    print('画面上の干渉：' + ('なし' if not n else '%d 組で重なりあり' % n))
    sys.exit(1 if n else 0)
