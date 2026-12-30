"""Bare form of a cut: outside, cap and guides on the head.   python stage_a.py CUT OUT.png"""
import sys

import numpy as np

from skull import HEAD, ortho
from cap import cap
from hairform import Form
from gameview import sheet

if __name__ == "__main__":
    f = Form(sys.argv[1])
    d, p, tri, q, flip = cap(f)
    tri = np.where(flip[:, None], tri[:, ::-1], tri)       # clockwise seen from outside, as the game wants it
    print("cap: %d points, %d triangles" % (len(p), len(tri)))
    skin = (HEAD.p, HEAD.tri, (0.8, 0.62, 0.5))
    hull = f.shell(d)
    rng = np.random.default_rng(3)
    roots = q[rng.random(len(q)) < 2]
    r = f.round(roots + rng.normal(0, 0.03, roots.shape))
    r = r[f.inside(r) > 0.1]
    w = f.walk(r, 36)
    L = f.long(r)
    lines = []
    for a, l in zip(w, L):
        n = max(3, int(l / 0.25))
        t = np.linspace(0, 1, n)
        a = a[:n]
        c = np.array([0.95, 0.75, 0.25]) * (0.5 + 0.5 * rng.random())
        lines.append((f.shell(a, f.high(a) * (0.75 + 0.3 * np.sin(np.pi * t ** 0.8)) + 0.05), c))
    views = ((0, 0), (45, 0), (-45, 0), (90, 0), (-90, 0), (180, 0), (0, 89.9))
    ims = [ortho([skin, (hull, tri, (0.42, 0.33, 0.26))], a, t) for a, t in views]
    ims += [ortho([skin, (p, tri, (0.30, 0.24, 0.2))], a, t, lines=lines) for a, t in views]
    sheet(ims, 7).save(sys.argv[2])
