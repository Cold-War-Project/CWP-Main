"""Homburg, fedora and panama as the game gets them: which points of the fine shape its mesh keeps, and how their textures are painted.

What repeats over the whole surface (nap of the felt, ribs of the ribbon, weave of the straw) is a pattern of patterns.py; here is only what
sits in one place: contact shadows, seams and stitches, the ribbon's edges, creases, the marks of use.
"""
from copy import copy

import numpy as np

import lowpoly as L
import paint
from blocked import bound_from, pieces, soft
from paint import FELT, LEATHER, RIBBON, STRAW, bump


def rolled(q, k):
    """A closed piece whose rows begin at column k."""
    w = copy(q)
    w.P, w.n = (np.concatenate([a[:, k:-1], a[:, : k + 1]], 1) for a in (q.P, q.n))
    return w


def named(part, name):
    part.name = name
    return part


def low(h, crown=560, step=8, fine=6, folds=False):
    """The parts of the game's mesh. crown: its triangles. step: every so many columns of the 288 a corner (36 of them round the crown), fine:
    at the edge of the brim, which draws the outline. folds: a crown with more to it than one dent keeps its corners where they are seen."""
    q = {p.name: p for p in pieces(h)}
    for p in q.values():
        p.base = (h.wide, h.long)
    C, U = q["crown"].P, q["brim"].P
    start = int(np.nonzero((C[..., 1] - C[:1, :, 1]).max(1) > h.band - 0.30)[0][0])      # the ribbon hides what is lower
    hollows = [(k * (h.pinch[1] - h.pinch[0]), h.pinch[2], h.pinch[3], 3.0) for k in (1, -1)] if h.pinch else []
    parts = [L.dome(q["crown"], start, step, crown, counts=L.seen(C, hollows) if folds else None)]
    w = L.lengths(U).mean(1)
    end = bound_from(h, U) if h.bound else len(U) - 1                # felt and binding share this line: if they overlapped, one would cut through the other
    parts.append(L.ring(q["brim"], L.pick(U[: end + 1], 4), fine))  # as many corners as the edge has: else slits open beside it
    parts.append(L.ring(q["under"], L.pick(q["under"].P[: end + 1], 6 if h.bound else 4), fine, size=0.8))   # a rolled brim shows its lower side
    if h.bound:
        parts.append(L.ring(q["binding"], L.pick(q["binding"].P, 6, 6.0), fine, start=w[-1] - h.bound + 0.4, seam=144, twist=True))
    else:
        parts.append(L.ring(q["edge"], np.array([0, 4, 8]), fine, start=w[-1] + 0.4, seam=144, twist=True))
    knot = int(round(h.bow[0] / 360 * 288 / step)) * step            # the ribbon's join is under the knot, its other seam opposite
    r = rolled(q["ribbon"], knot)
    rows = np.unique(np.r_[np.linspace(0, 40, 3 if not h.pleats else 4).astype(int), 43, 46])
    for i, name in enumerate(("ribbon", "ribbon2")):
        parts.append(named(L.strip(r, rows, np.arange(144 * i, 144 * (i + 1) + 1, step)), name))
    for name in ("wing", "tail"):
        parts.append(L.strip(q[name], np.array([0, 2, 10, 18, 20]), L.pick(q[name].P, 7, 2.0, axis=1)))
    parts.append(L.strip(q["knot"], np.array([0, 2, 10, 18, 20]), np.array([0, 2, 8, 14, 16])))
    for i, name in enumerate(("sweatband", "sweatband2")):
        parts.append(named(L.strip(q["sweatband"], L.pick(q["sweatband"].P, 5, 1.0), np.arange(144 * i, 144 * (i + 1) + 1, 12), size=0.6), name))
    return list(q.values()), parts


def hat(h, all_pieces, parts, uvs, stem, head=None, S=1024, stitched=(), soft_felt=1.0, outline=0.0, rings=()):
    """Paints one hat. stitched: rows of stitches along the brim, each (distance from its edge, top or under). soft_felt: how uneven the felt is.
    outline: how much a dull ribbon needs the bow's edges drawn, light on the bow and a shadow beside it. rings: for straw, the lines
    round the hat where the weaver put in more strands: rows of the crown's and of the brim's fine grid."""
    straw = bool(rings)
    m = paint.Mesh(parts, uvs)
    tx = paint.Texels(m, S)
    n, name = len(tx.x), np.array([q.name.rstrip("2") for q in parts])[tx.part]
    ao = paint.shadow(tx, paint.sheet_scene(all_pieces, head))
    noise = paint.Noise(h.seed)
    P, relief, tone = tx.P, np.zeros(n), np.zeros(n)
    on = lambda *k: np.isin(name, k)
    # ---- felt
    k = on("crown", "brim", "under", "edge")
    cloud, dapple = noise(P, 5.0), noise(P, 1.4)
    relief[k] += soft_felt * (0.0050 * cloud + 0.0035 * dapple)[k]
    tone[k] += (0.012 * cloud + 0.010 * dapple + 0.008 * noise(P, 0.55))[k]
    c = on("crown")
    foot = P[:, 1] - np.interp(np.arctan2(P[:, 0], -P[:, 2]) % (2 * np.pi), np.linspace(0, 2 * np.pi, 289), all_pieces[0].P[0, :, 1])
    relief[c] += (0.030 * bump(foot - h.band - 0.30, 0.28))[c]       # above the tight ribbon the felt swells a little
    if straw:                                                        # a groove, the row beside it a little proud; sun and hands have left their mark
        for k, rows in zip((c, on("brim", "under")), rings):
            for row in rows:
                d = (tx.r - row) * (0.106 if k is c else h.brim[2] / 80)
                relief[k] += (0.008 * bump(d - 0.16, 0.09) - 0.012 * bump(d, 0.06))[k]
                tone[k] -= (0.11 * bump(d, 0.055))[k]
        tone[c] -= (0.05 * soft(1.6, 0.1, foot - h.band))[c]
    # ---- brim: from its edge inwards
    wide = {q.name: L.lengths(q.P) for q in all_pieces}
    for i, q in enumerate(parts):
        k = tx.part == i
        if q.name in ("brim", "under"):
            s = wide[q.name]
            edge = (s[-1][None] - s)[np.clip(tx.r[k].round().astype(int), 0, len(s) - 1), np.clip(tx.c[k].round().astype(int) % 288, 0, 287)]
            t = np.arctan2(P[k][:, 0], -P[k][:, 2]) * 13.5           # about the way along the edge
            for d, side in stitched:
                if side in (q.name, "both"):
                    a, thread = paint.stitches(edge - d, t)
                    relief[k] += a
                    tone[k] += 0.05 * thread - 0.10 * bump(edge - d, 0.09)
    # ---- ribbon round the crown, bow, bound edge: x along it, y across, in cm
    x, y = tx.grain.T
    r = on("ribbon")
    selvedge = lambda d: 0.012 * bump(d - 0.055, 0.035) - 0.010 * bump(d - 0.13, 0.03)
    relief[r] += (selvedge(y) + selvedge(h.band - y))[r] * (h.pleats == 0)
    relief[r] += (0.010 * noise(P * [1, 2.2, 1], 2.6))[r]
    if h.pleats:                                                     # no light gets under the edge of a fold
        y = np.where(r, np.interp(tx.r, [0, 40, 46], [0, h.band, h.band + 0.3]), y)      # not the way over the folds' edges
        for k in range(1, h.pleats):
            low = np.ceil(40 * k / h.pleats) - 1                     # the row right under the next fold; from there to the next row is its edge
            tone[r] -= (0.42 * np.where(tx.r < low, np.exp(-(np.maximum(low - tx.r, 0) ** 1.3)), np.clip((low + 1.7 - tx.r) / 1.7, 0, 1)))[r]
        relief[r] += (0.010 * noise(np.stack([x, 5.0 * y, 0 * x], -1), 2.4))[r]
        ao[r] = tx.blur(ao, 2.0)[r]
    fold = np.where(r, soft(h.band - 0.03, h.band + 0.03, y), 0)     # its edge turns in to the felt: no light gets there, though a line of it would
    for i, q in enumerate(parts):
        k = tx.part == i
        if q.name in ("wing", "tail", "knot"):
            s = wide[q.name][-1].mean()
            d = np.minimum(y[k], s - y[k])
            relief[k] += selvedge(d) + 0.006 * noise(P[k], 0.9)
        if outline and q.name in ("ribbon", "ribbon2", "wing", "tail", "knot"):
            rim = np.concatenate([e for p in all_pieces if p.name in ("wing", "tail", "knot") for e in (p.P[0], p.P[-1], p.P[:, -1], p.P[:, 0][:: 1 if p.name == "knot" else 99])])
            d = paint.cKDTree(rim).query(P[k])[0]
            tone[k] += outline * (0.35 * bump(d - 0.07, 0.06) if q.name not in ("ribbon", "ribbon2") else -bump(d, 0.17))
        if q.name == "binding":
            full = wide["binding"][-1].mean()
            d = np.minimum(y[k], full - y[k])
            a, thread = paint.stitches(d - 0.16, x[k], 0.26, 0.030)
            a = 0.5 * a
            ease = 0.003 * np.cos(x[k] * 2 * np.pi / 0.8 + 1.5 * noise(P[k], 3.0)) * soft(0.75, 0.1, d)      # the ribbon is drawn in at its inner edge
            relief[k] += a + selvedge(d) + ease
            tone[k] += 0.03 * thread - 0.06 * bump(d - 0.16, 0.07) - 0.45 * bump(d, 0.05)
    # ---- leather: a hem with a row of stitches, grain, folds
    b = on("sweatband")
    a, thread = paint.stitches(y - 0.42, x, 0.28, 0.035)
    relief[b] += (a + 0.004 * noise(P, 0.12) + 0.010 * noise(P * [1, 2.5, 1], 1.6))[b]
    lightness = STRAW if straw else np.where(on("ribbon", "wing", "tail", "knot", "binding"), RIBBON, FELT)
    dark = np.clip(ao, 0.05, 1) ** 0.42 * (1 - 0.6 * fold)
    shade = np.clip(lightness * dark * (1 + tone), 0, 1)
    own = np.array(LEATHER) * (dark * (1 + 0.05 * noise(P, 1.0) + 0.06 * noise(P, 0.25)))[:, None] * (1 + 0.5 * thread * b)[:, None]
    props = np.tile([0.16, 0.0, 0.62], (n, 1))
    felt = on("crown", "brim", "under", "edge").astype(float)
    paint.save(tx, stem, shade, relief, felt, 1 - felt - b, (own, b.astype(float)), props)
    return m, tx, ao
