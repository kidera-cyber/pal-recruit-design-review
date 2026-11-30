# -*- coding: utf-8 -*-
"""
生成したSVG断片の外接矩形を求める。

fv_* の部品は、どれも絶対座標で path / polygon / circle / ellipse / rect を出す。
断片の中に transform は入らない（入っていれば例外にして気づけるようにする）。
viewBox を目分量で決めると、イラストが切れたり余白が出たりするため、
必ずここで測ってから viewBox を決める。
"""
import re

_NUM = re.compile(r'-?\d+(?:\.\d+)?')


def _nums(s):
    return [float(x) for x in _NUM.findall(s)]


def bbox(svg_body):
    if 'transform=' in svg_body:
        raise ValueError('断片に transform が含まれている。外接矩形を正しく測れない。')
    xs, ys = [], []

    for d in re.findall(r'\sd="([^"]+)"', svg_body):
        # M/L/H/V/Q/C/Z のみ。H/V は直前の座標を引き継ぐ。
        cx = cy = 0.0
        for cmd, arg in re.findall(r'([MLHVQCZmlhvqcz])([^MLHVQCZmlhvqcz]*)', d):
            v = _nums(arg)
            u = cmd.upper()
            if u == 'Z':
                continue
            if u == 'H':
                for n in v:
                    cx = n
                    xs.append(cx)
                    ys.append(cy)
            elif u == 'V':
                for n in v:
                    cy = n
                    xs.append(cx)
                    ys.append(cy)
            else:
                for i in range(0, len(v) - 1, 2):
                    cx, cy = v[i], v[i + 1]
                    xs.append(cx)
                    ys.append(cy)

    for p in re.findall(r'\spoints="([^"]+)"', svg_body):
        v = _nums(p)
        xs += v[0::2]
        ys += v[1::2]

    for tag in re.findall(r'<circle\b[^>]*>', svg_body):
        cx = _attr(tag, 'cx')
        cy = _attr(tag, 'cy')
        r = _attr(tag, 'r')
        if cx is None or cy is None:
            continue
        r = r or 0
        xs += [cx - r, cx + r]
        ys += [cy - r, cy + r]

    for tag in re.findall(r'<ellipse\b[^>]*>', svg_body):
        cx, cy = _attr(tag, 'cx'), _attr(tag, 'cy')
        rx, ry = _attr(tag, 'rx') or 0, _attr(tag, 'ry') or 0
        if cx is None or cy is None:
            continue
        xs += [cx - rx, cx + rx]
        ys += [cy - ry, cy + ry]

    for tag in re.findall(r'<rect\b[^>]*>', svg_body):
        x, y = _attr(tag, 'x'), _attr(tag, 'y')
        w, h = _attr(tag, 'width') or 0, _attr(tag, 'height') or 0
        if x is None or y is None:
            continue
        xs += [x, x + w]
        ys += [y, y + h]

    if not xs:
        raise ValueError('座標を1つも取り出せなかった。')
    return min(xs), min(ys), max(xs), max(ys)


def _attr(tag, name):
    m = re.search(r'\s' + name + r'="(-?\d+(?:\.\d+)?)"', tag)
    return float(m.group(1)) if m else None


def view_box(svg_body, pad=4.0):
    x0, y0, x1, y1 = bbox(svg_body)
    return (f'{x0-pad:.1f} {y0-pad:.1f} {x1-x0+pad*2:.1f} {y1-y0+pad*2:.1f}',
            (x1 - x0 + pad * 2), (y1 - y0 + pad * 2))
