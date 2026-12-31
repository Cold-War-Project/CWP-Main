"""The tunic's cloth and parts as finished pieces: the suit's step with four buttons, closed fronts and what is sewn on. Step 3."""
import pickle

import numpy as np
from scipy.spatial import cKDTree

import folds
from base import common
from form import DART
from pulls import front_folds

# rows of the game mesh at the front edge: where the pocket flaps have theirs, and close together where the lapel breaks
ROWS = np.array([71.6, 74.2, 77.8, 81.4, 84.9, 88.3, 91.3, 94.4, 98.0, 101.6, 105.2, 108.8, 112.1, 115.1, 117.7, 119.8, 122.4])
# more of the back than a suit shows: soft drags from the shoulder blades to the small of the back, where a tunic is cut close
folds.BACK = folds.BACK + [dict(path=[(37.6, 131.5), (41.5, 125.0), (45.4, 117.6), (48.4, 110.4)], height=0.58, steep=0.9, soft=2.8, grow=0.4, die=0.5),
                           dict(path=[(32.8, 119.5), (37.2, 115.2), (42.2, 111.2), (47.2, 108.4)], height=0.44, steep=0.8, soft=2.2, grow=0.4, die=0.45)]
CALM = "lapel", "collar", "flap", "pocket", "pflap", "ribbons", "button", "strap"      # what lies on the cloth keeps it calm underneath
common(globals(), HEMS=ROWS, lines=[
    ("big, small = folds.trunk(at, s, waist=0.6) * quiet, folds.creases(at, use, quiet, s)", "big, small = front_folds(P, at, use, quiet, s, DART)"),
    ('on_top = [parts[k] for k in ("lapel_l", "lapel_r", "collar_l", "collar_r", "flap_l", "flap_r", "welt", "button_0", "button_1", "square") if k in parts]',
     "on_top = [v for k, v in parts.items() if k.startswith(CALM)]"),
    ("    on_top.append(X[edge[np.abs(X[edge[:, 0], 1] - LOW_BUTTON_Y).argmin(), :5]])      # so does the open buttonhole\n",
     "    on_top.append(X[edge[X[edge[:, 0], 1] > 84][:, :5]])                 # so does the closed front\n"),
    ('    for i in (0, 1):\n        P = parts["button_%d" % i]\n', '    for name in [k for k in parts if k.startswith("button")]:\n        P = parts[name]\n'),
    ('out.append(Piece("button_%d" % i, "button", P, n, None, [0, 5, 8], np.linspace(0, 32, 17), side=1, disc=n0, K=1, flip=flip, dense=1.6))',
     "out.append(metal(name, P, n, n0, flip))"),
    ("row([0.0, 0.55, 0.72, 0.93])", "row([0.0, 0.5, 0.76, 0.97])"),
    ("    out.append(lining(out, d))\n", "    out += sewn_on(parts)\n    on_its_lines(out)\n    out.append(lining(out, d))\n"),
    ('            on = (y < y1) & (y > 82) & (p.P[..., 2] < -10)', "            on = (y < y1) & (p.P[..., 2] < -10)"),      # the skirt stays closed too
    (" * np.clip((y - 82) / 8, 0, 1)\n", "\n"),
    ('    by["welt"].hide |= under(by["welt"], [by["lapel_l"]], 0.6)\n    if "square" in by:\n        by["square"].hide |= under(by["square"], [by["welt"]], 0.5)\n',
     '    for s in "lr":\n        by["front_" + s].hide |= under(by["front_" + s], [by["pocket_" + s]], 0.9) | under(by["front_" + s], [by["flap_" + s]], 0.9)\n        by["pocket_" + s].hide |= under(by["pocket_" + s], [by["pflap_" + s]], 1.3)\n'
     '        by["front_" + s].hide |= covered(by["front_" + s], [by["lapel_" + s], by["collar"]]) > 1.2\n'
     '        sink(by["front_" + s], covered(by["front_" + s], [by[k + s] for k in ("lapel_", "pocket_", "flap_")] + [by["collar"]]))\n'
     '    by["back"].hide |= covered(by["back"], [by["collar"]]) > 1.2\n    sink(by["back"], covered(by["back"], [by["collar"]]))\n')])


def covered(p, above):
    """How far (cm) each point of p lies from the nearest place that is not covered by other pieces. Unlike in `under` the piece's own
    border is no such place where it is covered too: the strip along the lapel's fold came through the lapel on a heavy man."""
    V, T, n = [], [], 0
    for q in above:
        v, t = triangles_of(q)                                       # noqa: F821
        V.append(v), T.append(t + n)
        n += len(v)
    ok = p.use & np.isfinite(p.P).all(-1) & np.isfinite(p.n).all(-1)
    hit = np.zeros(p.use.shape, bool)
    hit[ok] = cast(p.P[ok], p.n[ok], np.concatenate(V), np.concatenate(T), 2.6) < 2.6      # noqa: F821
    hit |= ~ok                                                       # where there is no cloth nothing can be seen of it
    size = [np.nanmedian(np.linalg.norm(np.diff(p.P, axis=a), axis=-1)) for a in (0, 1)]
    return distance_transform_edt(np.pad(hit, 1, mode="edge"), sampling=size)[1:-1, 1:-1]      # noqa: F821


def sink(p, deep, by=0.40):
    """Cloth that lies under something else goes in a little, so that it does not come through where the body bends."""
    t = np.clip(deep / 1.4, 0, 1)
    move = (by * t * t * (3 - 2 * t))[..., None] * np.nan_to_num(p.n)
    for q in (p.P, *getattr(p, "mesh", ())[:1]):
        q -= move


TAB_TURN = (6.18 - 0.28) / (7.9 - 0.28)                              # share of a tab's length where it begins to narrow (suit_parts.py)


def on_its_lines(pieces, near=0.7, wide=2.3):
    """Flaps get their rows and columns where the mesh of the front below has its own, tabs where the collar's has. Both then bend at the
    same places; a flap that bent elsewhere went through the coat over a raised thigh."""
    by = {p.name: p for p in pieces}
    for name, rows, base in (("flap_", True, "front_%s"), ("pflap_", False, "front_%s"), ("tab_", True, "collar")):
        for s in "lr":
            p, f = by[name + s], by[base % s if "%" in base else base]
            ok = np.argwhere(np.isfinite(f.P).all(-1))
            tree = cKDTree(f.P[tuple(ok.T)])
            (nr, nw), (r0, c0) = p.core, (p.r0, p.c0)
            for axis, use in ((1, True), (0, rows)):
                if not use:
                    continue
                L = p.P[r0 + nr // 2, c0:c0 + nw] if axis else p.P[r0:r0 + nr, c0 + nw // 2]
                on = ok[tree.query(L)[1], axis].astype(float)
                on = np.convolve(np.pad(on, 4, mode="reflect", reflect_type="odd"), np.ones(9) / 9, "valid")      # whole steps of the fine grid: smoothed
                cm = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
                o = np.argsort(on)
                at = np.interp([v for v in (f.c if axis else f.r) if on.min() < v < on.max()], on[o], cm[o])
                at = np.sort(at[(at > near) & (at < cm[-1] - near)])
                if name == "pflap_":                                 # its curved edge wants more
                    ends = np.r_[0, at, cm[-1]]
                    at = np.sort(np.r_[at, [(a + b) / 2 for a, b in zip(ends, ends[1:]) if b - a > wide]])
                if name == "tab_" and not axis:                      # where it begins to narrow
                    turn = cm[-1] * TAB_TURN
                    at = np.sort(np.r_[at[np.abs(at - turn) > near], turn])
                old, first = (p.c, c0) if axis else (p.r, r0)
                n = nw if axis else nr
                new = np.r_[old[old <= first], first + np.interp(at, cm, np.arange(n)), old[old >= first + n - 1]]
                if axis:
                    p.c = new
                else:
                    p.r = new


def metal(name, P, n, n0, flip):
    """A pressed button: small ones get fewer points."""
    rings, spokes = P.shape[:2]
    few = 17 if name[-1].isdigit() else 13
    return Piece(name, "button", P, n, None, [0, rings - 5, rings - 2], np.linspace(0, spokes - 1, few), side=side_of(name), disc=n0, K=1, flip=flip, dense=1.6)      # noqa: F821


def side_of(name):
    return -1 if name.endswith("_r") else 1


def sewn_on(parts):
    """Pockets, their flaps, straps, collar tabs, ribbons, badges and stars."""
    out = []
    share = lambda r0, n: lambda v: r0 + np.asarray(v, float) * (n - 1)
    for name, r, c, deep, dense in [(k, *how) for t in "lr" for k, how in (
            ("pocket_" + t, ([0.14, 0.52, 0.89, 1.0], [0, 0.10, 0.35, 0.372, 0.628, 0.65, 0.90, 1], 0.46, 1.0)),
            ("pflap_" + t, ([0, 0.45, 0.78, 1], [0, 0.07, 0.20, 0.34, 0.5, 0.66, 0.80, 0.93, 1], 0.40, 1.15)),
            ("strap_" + t, ([0, 0.08, 0.30, 0.55, 0.78, 0.88, 0.95, 1], [0, 0.5, 1], 0.42, 1.1)), ("tab_" + t, ([0, 0.5, 1], [0, 0.5, 1], 0.14, 1.3)))] + [
            (k, [0, 1], np.linspace(0, 1, 5), 0.32, 1.7) for k in parts if k.startswith("ribbons")]:
        L = refine(parts[name], 2)                                   # noqa: F821
        flip = sign_out(L, spine(L))                                 # noqa: F821
        if name.startswith("strap"):
            flip = 1 if grid_normals(L)[..., 1].mean() > 0 else -1   # noqa: F821
        sides = ("c0", "c1", "r1") if name.startswith(("pocket", "strap")) else ("c0", "c1", "r0") if name.startswith("tab") else ("c0", "c1", "r0", "r1")
        round_ = 0.06 if name.startswith("ribbons") else 0.04 if name.startswith("tab") else 0.10
        Q, m, use, r0, c0 = extended(L, flip, sides, round_, dict.fromkeys(sides, deep))      # noqa: F821
        nr, nw = L.shape[:2]
        row, col = share(r0, nr), share(c0, nw)
        R = lines([0] if r0 else [], row(r), row(1) + 1, row(1) + 5) if name.startswith("ribbons") else lines([0, r0 - 1] if r0 else [], row(r), row(1) + 1, row(1) + 5)      # noqa: F821
        C = lines([0], c0 - 1, col(c), col(1) + 1, col(1) + 5)       # noqa: F821
        out.append(Piece(name, "ribbon" if name.startswith("ribbons") else "tab" if name.startswith("tab") else "wool", Q, m, use, R, C, side=side_of(name), r0=r0, c0=c0, K=2, flip=flip, core=(nr, nw), dense=dense))      # noqa: F821
    for name in [k for k in parts if k.startswith(("badge", "star"))]:
        P = parts[name]
        n0 = unit(P[0, 0] - P[-1].mean(0))                           # noqa: F821
        flip = 1 if np.nanmean((grid_normals(P)[1:4] * n0).sum(-1)) > 0 else -1      # noqa: F821
        n = grid_normals(np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1), flip)[:, 3:-3]      # noqa: F821
        n[0] = n0
        if name.startswith("star"):
            out.append(Piece(name, "button", P, n, None, [0, len(P) - 2, len(P) - 1], np.linspace(0, P.shape[1] - 1, 11), side=side_of(name), disc=n0, K=1, flip=flip, dense=1.5))      # noqa: F821
        else:
            out.append(metal(name, P, n, n0, flip))
    return out


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
