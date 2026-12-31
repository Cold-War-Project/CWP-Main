"""The kinds of locks that the haircuts share. A cut takes recipe() and changes single numbers:

    LOCKS, STRANDS = recipe(over=dict(wide=2.0), front=None)          None leaves a kind out
"""
import numpy as np

from locks import along, scatter
from skull import angles, unit

THICK = 1.55         # cm of height from which hair counts as top


def top(f, d):
    return (f.high(d) > getattr(f.cut, "THICK", THICK)) & (f.parting(d)[1] < 0.5) & (angles(d)[1] > 30)


def sides(f, d):
    return ~top(f, d) & (f.inside(d) > np.maximum(0.5, f.fringe(d) * 0.6)) & (f.high(d) > 0.55)


def short(f, d):
    return (f.high(d) <= 0.62) & (f.inside(d) > (f.fringe(d) if hasattr(f.cut, "FRINGE") else 0.3) / 2)


def _towards(f, d, by):
    """Moved by cm from the edge towards the middle of the hair."""
    q = f.flat(d)
    e = 0.02
    g = np.stack([f.inside(f.round(q + [e, 0])) - f.inside(f.round(q - [e, 0])), f.inside(f.round(q + [0, e])) - f.inside(f.round(q - [0, e]))], -1)
    g /= np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)
    return f.round(q + g * np.reshape(by, (-1, 1)) / 10)


def edge(gap, lo, hi, low=-90, inwards=(0.1, 0.5), high=95):
    """Roots along the edge between the angles lo and hi from the front (his left +), `inwards` cm from it."""
    def roots(f, rng):
        line = np.roll(f.line, len(f.line) // 2, 0)          # from the nape round his right to the front and on
        az, el = angles(line)
        line = line[(az > lo) & (az < hi) & (el > low) & (el < high)]
        d = along(line, f, gap, lambda d: d, rng)
        return _towards(f, d, rng.uniform(*inwards, len(d)))
    return roots


def crown(gap, lo, hi, front=(0.6, 3.0)):
    """Roots in a belt behind the front edge."""
    return lambda f, rng: scatter(f, gap, lambda f, d: (np.abs(f.inside(d) - sum(front) / 2) < (front[1] - front[0]) / 2) & (angles(d)[0] > lo) & (angles(d)[0] < hi) & (angles(d)[1] > 20), rng)


def parting(side, back):
    def roots(f, rng):
        p = f.part
        t = np.gradient(p, axis=0)
        n = unit(np.cross(t, p))
        n *= np.sign(n[:, :1]) * side
        return along(p, f, 0.75, lambda d: unit(d + n[np.abs((d[:, None] - p[None])).sum(-1).argmin(1)] * back), rng)
    return roots


def recipe(strands=None, **change):
    kinds = dict(
        short=dict(row="short", wide=1.3, long=1.5, level=(0.70, 1.05), seg=2, bury=0.45, roots=[lambda f, r: scatter(f, 1.18, short, r)]),
        sides=dict(row="mid", wide=1.75, long=1.4, level=(0.68, 1.04), seg=4, tuck=0.35, thin=0.35, tilt=0.09, roots=[lambda f, r: scatter(f, 1.36, sides, r)]),
        under=dict(row="long", wide=1.9, tuck=0.3, thin=0.4, level=(0.70, 0.86), seg=5, roots=[lambda f, r: scatter(f, 1.9, top, r)]),
        over=dict(row="big", wide=2.2, level=(0.88, 1.07), seg=5, cols=2, tuck=0.32, thin=0.5, tilt=0.11, roots=[lambda f, r: scatter(f, 2.1, top, r)]),
        front=dict(row="big", wide=1.6, slim=0.0, thin=0.45, calm=4, tilt=0.09, level=(0.86, 1.07), seg=7, early=1.6, bury=1.0, roots=[edge(0.52, -46, 33, 14)]),
        loose=dict(row="long", wide=0.95, slim=0.0, thin=0.5, calm=4, tilt=0.2, level=(1.05, 1.2), free=0.35, stray=0.9, seg=7, early=1.5, bury=0.8, roots=[crown(2.0, -50, 25)]),
        temples=dict(row="mid", wide=1.35, long=1.2, thin=0.35, level=(0.80, 1.10), seg=4, early=1.4, bury=0.9, roots=[edge(0.85, 34, 68, -20), edge(0.85, -68, -34, -20)]),
        wisps=dict(row="wisp", wide=0.75, long=0.55, thin=0.3, level=(0.75, 1.15), seg=3, bury=0.6, stray=0.35, roots=[edge(0.95, -68, 68, -20, (-0.28, 0.08))]),
        part=dict(row="long", wide=1.3, thin=0.35, level=(0.88, 1.06), seg=5, early=1.5, bury=0.9, roots=[parting(-1, 0.012), parting(1, 0.012)]))
    for name, c in change.items():
        if c is None:
            kinds.pop(name)
        else:
            kinds[name] = {**kinds.get(name, {}), **c}
    rows = dict(long=dict(count=110, bend=0.05, root=0.30, point=0.72, ends=0.5, clump=0.66, shine=0.16),
                mid=dict(count=100, bend=0.05, root=0.20, point=0.65, ends=0.55, clump=0.66, shine=0.10),
                short=dict(count=80, bend=0.04, point=0.45, ends=0.55, clump=0.55, shine=0.0, root=0.10),
                big=dict(count=165, bend=0.06, open=0.02, tufts=5, clump=0.66, shine=0.28, at=0.30, root=0.20, point=0.72, ends=0.5, gap=0.42),
                wisp=dict(count=8, bend=0.10, point=0.5, ends=0.6, clump=0.35, shine=0.0, root=0.05, tufts=2, gap=0.0, open=0.12, thick=0.85, even=1))
    for name, c in (strands or {}).items():
        rows[name] = {**rows[name], **c}
    return [dict(name=n, **k) for n, k in kinds.items()], rows


# fine soft hair: long narrow locks that lie flush, hardly lighter or darker than their neighbours
SOFT = dict(round=0.14, tilt=0.03, level=(0.86, 1.02))
SOFT_SIDES = dict(SOFT, wide=1.15, long=2.1, seg=6, thin=0.5, tuck=0.25, roots=[lambda f, r: scatter(f, 1.42, sides, r)])
SOFT_STRANDS = dict(tail=0.10, root=0.08, gap=0.08, clump=0.35, bend=0.03)


def shade(f):
    """Brightness of the cap: dark under thick hair, as light as the locks where hair is short."""
    return lambda d: np.clip(1.08 - getattr(f.cut, "DEPTH", 0.33) * f.high(d), 0.42, 1.0)
