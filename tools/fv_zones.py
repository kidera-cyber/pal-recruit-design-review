# -*- coding: utf-8 -*-
"""
===== FV 背景：占有範囲の管理と干渉検証 =====

設備・人物・AGVを置くときに、床面での占有範囲（平面のバウンディングボックス）を
いっしょに登録する。AGVの走行は、経路全周期をサンプリングして掃引範囲を作る。

アイソメトリックの「手前・奥」による自然な重なりと、
実際に設備を貫通してしまう不自然な重なりは別物なので、
ここで見るのは「同じ床の上で、平面的に重なっているか」だけにする。
高さ方向（z）は見ない。床を走るAGVがコンベヤの下をくぐる、といった表現は
この設計図では使っていないため。

  zones.add('sorter', 84, 86, 212, 100, kind='fixed')
  zones.move('agv-0', 8, 46, 28, 59, dx=178, dy=0, phase=0.0, dur=11.0)
  zones.report()   → 干渉の一覧（空なら問題なし）
"""

SAMPLES = 48          # 1周期あたりのサンプル数
CLEARANCE = 0.0       # 余裕（0でも接触は不可としない。重なりのみを見る）


class Zones:
    def __init__(self):
        self.fixed = []     # (name, kind, x0, y0, x1, y1)
        self.moving = []    # (name, box, dx, dy, dur, phase)
        self.carried = []   # 搬送面の上を流れる荷物

    def reset(self):
        self.fixed = []
        self.moving = []
        self.carried = []

    def add(self, name, x0, y0, x1, y1, kind='fixed'):
        self.fixed.append((name, kind, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def person(self, name, x, y, r=5.0):
        """人物は立ち位置を中心にした正方形で見る（腕・足の張り出しを含む）。"""
        self.add(name, x - r, y - r, x + r, y + r, kind='person')

    def carry(self, name, x0, y0, x1, y1, *, dx=0.0, dy=0.0, inside=None):
        """搬送面の上を流れる荷物。inside=(x0,y0,x1,y1) の内側から出ないことを確かめる。"""
        self.carried.append(dict(name=name, box=(x0, y0, x1, y1), dx=dx, dy=dy, inside=inside))

    def move(self, name, x0, y0, x1, y1, *, dx=0.0, dy=0.0, dur=1.0, phase=0.0,
             hold=None):
        """走行体。phase は開始時点ですでに進んでいる秒数（負の animation-delay に対応）。
           hold=(t0,t1,frac) を渡すと、その区間で停止する（受け渡し位置での待機）。"""
        self.moving.append(dict(name=name, box=(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)),
                                dx=dx, dy=dy, dur=dur, phase=phase, hold=hold))

    # ---------------------------------------------------------------- 検証
    @staticmethod
    def _overlap(a, b, gap=CLEARANCE):
        return (a[0] < b[2] - gap and b[0] < a[2] - gap and
                a[1] < b[3] - gap and b[1] < a[3] - gap)

    @staticmethod
    def _at(m, u):
        """0..1 の進捗 u における占有範囲。hold 区間では止まる。"""
        h = m['hold']
        if h:
            t0, t1, frac = h
            if u <= t0:
                p = u / t0 * frac if t0 else 0.0
            elif u <= t1:
                p = frac
            else:
                p = frac + (u - t1) / (1 - t1) * (1 - frac)
        else:
            p = u
        x0, y0, x1, y1 = m['box']
        return (x0 + m['dx'] * p, y0 + m['dy'] * p,
                x1 + m['dx'] * p, y1 + m['dy'] * p)

    def report(self, cycle=None):
        """全周期を通した干渉の一覧。空リストなら干渉なし。"""
        out = []
        # 走行体 × 固定物
        for m in self.moving:
            hit = {}
            for k in range(SAMPLES + 1):
                b = self._at(m, k / SAMPLES)
                for (name, kind, fx0, fy0, fx1, fy1) in self.fixed:
                    if self._overlap(b, (fx0, fy0, fx1, fy1)):
                        hit.setdefault(name, []).append(round(k / SAMPLES, 3))
            for name, us in hit.items():
                out.append(f'{m["name"]} が {name} を通過（進捗 {us[0]}〜{us[-1]}）')

        # 走行体 × 走行体（実時間で突き合わせる）
        if cycle is None:
            cycle = max([m['dur'] for m in self.moving] or [1.0])
        steps = SAMPLES * 2
        for i in range(len(self.moving)):
            for j in range(i + 1, len(self.moving)):
                a, b = self.moving[i], self.moving[j]
                worst = None
                for k in range(steps + 1):
                    t = cycle * k / steps
                    # phase は「開始時点ですでに進んでいる秒数」。
                    # CSS 側は負の animation-delay を使うので、待機状態は発生しない。
                    ua = ((t + a['phase']) % a['dur']) / a['dur']
                    ub = ((t + b['phase']) % b['dur']) / b['dur']
                    if self._overlap(self._at(a, ua), self._at(b, ub)):
                        worst = round(t, 2)
                        break
                if worst is not None:
                    out.append(f'{a["name"]} と {b["name"]} が接触（t={worst}s）')

        # 荷物が搬送面から出ていないか
        for c in self.carried:
            x0, y0, x1, y1 = c['box']
            ix0, iy0, ix1, iy1 = c['inside']
            for k in (0, SAMPLES):
                p = k / SAMPLES
                bx0, by0 = x0 + c['dx'] * p, y0 + c['dy'] * p
                bx1, by1 = x1 + c['dx'] * p, y1 + c['dy'] * p
                if bx0 < ix0 - 1e-6 or by0 < iy0 - 1e-6 or bx1 > ix1 + 1e-6 or by1 > iy1 + 1e-6:
                    out.append(f'{c["name"]} が搬送面からはみ出す'
                               f'（進捗 {p}：x {bx0:.1f}〜{bx1:.1f} / y {by0:.1f}〜{by1:.1f}）')

        # 固定物どうし（置き間違いの検出。人物と設備の重なりもここで出る）
        for i in range(len(self.fixed)):
            for j in range(i + 1, len(self.fixed)):
                n1, k1, *a = self.fixed[i]
                n2, k2, *b = self.fixed[j]
                if k1 == 'fixed' and k2 == 'fixed':
                    continue            # 設備どうしは隣接して置くことがある
                if self._overlap(tuple(a), tuple(b)):
                    out.append(f'{n1} と {n2} が重なっている')
        return out


ZONES = Zones()
