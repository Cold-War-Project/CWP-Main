"""The closed tunic's cloth and parts as finished pieces: as the western tunic's, with a stand collar and its liner in place of lapels,
shirt and tie, and with stiff shoulder boards. Step 3."""
import numpy as np

from base import common
from boards import underside
from form import DART
from pulls import front_folds

ROWS = np.array([71.6, 74.6, 78.4, 82.2, 86.0, 89.8, 93.6, 97.4, 101.2, 105.0, 108.6, 112.2, 115.8, 119.2, 122.2])      # rows of the game mesh at the front edge
UP = np.array([0, 5, 10, 15, 20, 23, 26, 29, 31, 33, 36])            # and above the armhole's line: close together along the neck
# Columns of the collar and its liner, from the front end to the middle behind; rows of the collar: share of its height, then down inside
ROUND_THE_NECK = np.array([0, 0.04, 0.09, 0.145, 0.20, 0.255, 0.31, 0.37, 0.435, 0.5])
WIDE_ROUND = np.r_[ROUND_THE_NECK, 1 - ROUND_THE_NECK[-2::-1]]
MINE = [
    (("    # ------------------------------------------------ lapels and collar\n", "    # ------------------------------------------------ pockets, buttons\n"), "    out += standing(parts)\n"),
    (("    # ------------------------------------------------ shirt and tie\n", "    # ------------------------------------------------ trousers: every part of a leg"), ""),
    ("        use2[r0 + rb + 1:, :c0] = False\n", ""),                # the edge is turned all the way up
    (('    for s, tag in ((1, "l"), (-1, "r")):\n        P = refine(parts["cuff_" + tag], 2)\n', "    out.append(lining(out, d))\n"), ""),      # nor a shirt cuff or a tie
    ('            both.append(extended(a, flip, ("r1",), 0.16, 1.0, n=m))\n', '            both.append(closed(*extended(a, flip, ("r1",), 0.16, 1.0, n=m), s=s))\n'),
    ("np.r_[wrist, run], (2, 5))", "np.r_[wrist, run], (2, 5, 5 + INSIDE))"),
    ("big, small = folds.trunk(at, s, waist=0.6) * quiet, folds.creases(at, use, quiet, s)", "big, small = front_folds(P, at, use, quiet, s, DART)")]
common(globals(), of="officer_west", ROWS=ROWS, CALM=("collar", "pflap", "ribbons", "button", "strap"), lines=[
    ("common(globals(), HEMS=ROWS, lines=[\n", "common(globals(), HEMS=ROWS, UP_FRONT=UP, lines=MINE + [\n"),
    ('            ("pocket_" + t, ([0.14, 0.52, 0.89, 1.0], [0, 0.10, 0.35, 0.372, 0.628, 0.65, 0.90, 1], 0.46, 1.0)),\n', ""),
    ('("strap_" + t, ([0, 0.08, 0.30, 0.55, 0.78, 0.88, 0.95, 1], [0, 0.5, 1], 0.42, 1.1))', '("strap_" + t, ([0, 0.2, 0.4, 0.6, 0.805, 0.9, 1], [0, 0.5, 1], 0.36, 1.35))'),
    ('if name.startswith(("pocket", "strap")) else', 'if name.startswith("pocket") else'),      # a board is a slab with four edges
    (', ("tab_" + t, ([0, 0.5, 1], [0, 0.5, 1], 0.14, 1.3))', ""),
    ('if k.startswith(("badge", "star"))]:', 'if k.startswith(("star", "order"))]:'),
    ('        if name.startswith("star"):\n            out.append(Piece(name, "button", P', '        if True:\n            out.append(Piece(name, "enamel" if name.startswith("order") else "button", P'),
    ("flip=flip, dense=1.5))", 'flip=flip, dense=2.6 if name.startswith("order") else 1.5))'),
    ('(("flap_", True, "front_%s"), ("pflap_", False, "front_%s"), ("tab_", True, "collar"))', '(("pflap_", True, "front_%s"),)')])


western_trimmings, western_lines = sewn_on, on_its_lines             # noqa: F821
INSIDE = 4                                                           # rows of the fine grid from a sleeve's turned edge to the wrist


def closed(Q, m, use, r0, c0, s, up=1.8, into=0.6):
    """The sleeve's grid, on its end a funnel from the turned edge up to the wrist and `into` cm in: with no shirt cuff in it one
    would look past the hand into the empty sleeve, and through it."""
    from stand import arms, figure
    from suit_drape import FLEX
    E, H = (q * [s, 1, 1] for q in arms(**FLEX)[1][1:])
    ax, e = unit(H - E), Q[-1]                                       # noqa: F821
    far = ((e - H) @ ax)[:, None]
    out = unit(e - H - far * ax)                                     # noqa: F821
    at = H + (far - up) * ax
    to = at + out * (cast(at, out, *figure(**FLEX)[0], 9.0)[:, None] - into)      # noqa: F821
    n = unit(np.cross(np.gradient(e, axis=0), to - e))               # noqa: F821  (it looks at the hand)
    n *= np.sign((n @ ax).sum())
    f = (np.arange(1, INSIDE + 1) / INSIDE)[:, None, None]
    print("  sleeve %+d: from its edge %.1f to %.1f cm in to the wrist" % (s, *np.percentile(np.linalg.norm(to - e, axis=1), [0, 100])))
    return np.concatenate([Q, e + (to - e) * f]), np.concatenate([m, np.repeat(n[None], INSIDE, 0)]), np.concatenate([use, np.repeat(use[-1:], INSIDE, 0)]), r0, c0


def sewn_on(parts):
    out = western_trimmings(parts)
    return out + [underside(p) for p in out if p.name.startswith("strap")]


def on_its_lines(pieces):
    """The collar and its liner have their columns where the coat's neck edge has its points: with others, the collar's foot came out over that
    edge between them, as a dark saw."""
    western_lines(pieces)
    from form import TURN
    by = {p.name: p for p in pieces}
    p, linen, f, b = (by[k] for k in ("collar", "liner", "front_l", "back"))
    nr, nw = p.core
    foot = p.P[p.r0 + round((nr - 1) / 1.174), p.c0:p.c0 + nw]       # the row that is sewn to the coat
    edge = np.r_[[f.P[int(r), f.c0] for r in f.r if r >= f.up + TURN * f.K], [q for q in b.P[len(b.P) - 1, b.c.astype(int)] if q[0] > 0.5]]
    edge = edge[np.isfinite(edge).all(1)]
    far, at = cKDTree(foot[:nw // 2 + 1]).query(edge)                # noqa: F821
    at = np.sort(at[(far < 1.2) & (edge[:, 0] > 0.6)]) / (nw - 1)
    keep = [0.0]
    for v in at:
        if v - keep[-1] > 0.026 and 0.5 - v > 0.026:
            keep.append(v)
    gaps = [(a + b) / 2 for a, b in zip(keep, keep[1:] + [0.5]) if b - a > 0.09]
    half = np.sort(np.r_[keep, gaps, 0.5])
    share = np.r_[half, 1 - half[-2::-1]]
    print("  collar: %d columns, on the points of the neck edge" % len(share))
    p.c = np.r_[p.c[p.c < p.c0], p.c0 + share * (nw - 1), p.c[p.c > p.c0 + nw - 1]]
    linen.c = share * (linen.P.shape[1] - 1)


def standing(parts):
    """The stand collar, turned at its upper edge and its two ends, and the ring of linen inside it."""
    out = []
    L = refine(parts["collar"], 2)                                   # noqa: F821
    flip = sign_out(L, spine(L))                                     # noqa: F821
    Q, m, use, r0, c0 = extended(L, flip, ("r0", "c0", "c1"), 0.11, dict(r0=0.42, c0=0.42, c1=0.42))      # noqa: F821
    nr, nw = L.shape[:2]
    R = lines([0, r0 - 1], r0 + np.array([0, 0.36, 0.75, 1]) * (nr - 1))      # noqa: F821
    C = lines([0], c0 - 1, c0 + WIDE_ROUND * (nw - 1), c0 + nw, c0 + nw + 4)      # noqa: F821
    out.append(Piece("collar", "wool", Q, m, use, R, C, side=0, r0=r0, c0=c0, K=2, flip=flip, dense=1.25, core=(nr, nw)))      # noqa: F821
    P = parts["liner"]
    ring = np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1)
    flip = 1 if np.nanmean((grid_normals(ring)[8] * (ring[8] - [0, 148, -3.5]) * [1, 0, 1]).sum(-1)) < 0 else -1      # noqa: F821  (low down inside it faces the neck)
    out.append(Piece("liner", "shirt", P, grid_normals(ring, flip)[:, 3:-3], None, [1, 3, 5, 7, 8, 9, 10], WIDE_ROUND * (P.shape[1] - 1), side=0, K=1, flip=flip, dense=0.9))      # noqa: F821
    return out


def cover(pieces):
    """The right front goes in under the left one, and what that covers is left out; so does the cloth under the pocket flaps and ribbons, by less."""
    from form import EDGE_X, edge_x
    by = {p.name: p for p in pieces}
    p, left = by["front_r"], by["front_l"]
    x, y, z = np.moveaxis(p.P, -1, 0)
    with np.errstate(invalid="ignore"):
        t = np.nan_to_num(np.where(z < -9, np.clip((x - np.where(y < 140, edge_x(np.minimum(y, 140)), EDGE_X) - 0.25) / 2.2, 0, 1), 0))
        low = y > 88                                                 # the skirts part when he walks
    for q in (p.P, p.mesh[0]):
        q[..., 2] += 1.0 * t * t * (3 - 2 * t)
    p.hide |= (covered(p, [left]) > 1.0) & low                       # noqa: F821
    for s in "lr":
        f = by["front_" + s]
        sink(f, covered(f, [by[k] for k in ("pflap_" + s, "ribbons_0") if k in by and by[k].side == f.side]), 0.30)      # noqa: F821


if __name__ == "__main__":
    import pieces                                                    # so that the pickle names the module, not __main__
    pieces.main()
