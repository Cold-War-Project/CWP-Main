"""The songkok (peci): a stiff band of velvet over card with nearly upright sides, and a flat top set in a little below its edge. It
folds flat for the pocket, which leaves a crease along the top and a faint ridge down the middle of the front and of the back.

Shape in real centimetres in the hat's own frame, as in blocked.py; then the points its mesh keeps, and its textures.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator

import lowpoly as L
import paint
from blocked import FINE, TURN, Piece, around, leaning, soft, unit
from felt import named
from paint import VELVET, bump

LONG, WIDE = 10.45, 8.72                                             # half its length and width at the foot, outside
HIGH = (10.8, 10.3, 9.3)                                             # height of its edge in front, in the middle, behind
LEAN = (2.45, 0.80, 0.60)                                            # how far the wall leans in up to there: front, side, back
SUNK = 0.42                                                          # the top lies this far below its edge
FOLD = (0.22, 0.30, 1.05)                                            # the crease: how deep it notches the edge, how much deeper it is in the middle, half its width
THICK = 0.36                                                         # card, velvet and lining
LINING = (0.125, 0.105, 0.095)
SHEEN = 1.25


def crease(x):
    return np.exp(-(np.abs(x) / FOLD[2]) ** 1.5)


def high(z):
    q = z / LONG
    return HIGH[1] + np.where(q < 0, HIGH[0] - HIGH[1], HIGH[2] - HIGH[1]) * np.abs(q) ** 1.6


def plan(cols=FINE):
    """For every angle its place on the foot, the way straight out of the oval and the lean of the wall."""
    t = np.linspace(0, TURN, cols + 1)
    full = 1 + 0.045 * np.sin(np.pi * soft(75, 180, np.degrees(np.abs(((t + np.pi) % TURN) - np.pi))))      # card gives way: it takes the head's own shape, widest behind the ears
    o = np.stack([WIDE * np.sin(t) * full, -LONG * np.cos(t) * full], -1)
    out = unit(np.stack([np.sin(t) / WIDE, -np.cos(t) / LONG], -1))
    return t, o, out, around(LEAN)(t)


def profile(rows, noise=None):
    """The wall from under its lower edge, up and over the upper edge and down to the top: (rows, columns, 3)."""
    t, o, out, lean = plan()
    ridge = np.exp(-(o[:, 0] / 0.75) ** 2)
    H = high(o[:, 1] + out[:, 1] * -lean) - FOLD[0] * crease(o[:, 0])
    line = []
    for j in range(len(t)):
        a = H[j]
        k = [(-THICK, 0.05), (-0.22, -0.07), (-0.06, -0.02), (0.0, 0.14)]
        k += [(-lean[j] * v + 0.10 * np.sin(np.pi * v) + 0.13 * ridge[j] * v ** 1.5, 0.14 + (a - 0.34 - 0.14) * v) for v in np.linspace(0.06, 1, 16)]
        s = k[-1][0]
        k += [(s - 0.03 - 0.26 * (1 - np.cos(b)), a - 0.30 + 0.30 * np.sin(b)) for b in np.radians((25, 50, 75, 100, 125, 150))]
        k += [(s - 0.56, a - SUNK * 0.75), (s - 0.60, a - SUNK)]
        k = np.array(k)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
        line.append(PchipInterpolator(d / d[-1], k)(np.linspace(0, 1, rows + 1)))
    k = np.array(line).swapaxes(0, 1)                                # rows, columns, (out, up)
    P = np.stack([o[:, 0] + out[:, 0] * k[..., 0], k[..., 1], o[:, 1] + out[:, 1] * k[..., 0]], -1)
    if noise is not None:                                            # nothing sewn by hand is quite true
        w = noise(P * [1, 0.5, 1], 6.0) * soft(0.5, 5.0, P[..., 1])
        P = P + 0.05 * w[..., None] * np.stack([out[:, 0], 0 * out[:, 0], out[:, 1]], -1)
    P[:, -1] = P[:, 0]
    return P


def lid(edge, rows=60):
    """The top, from its rim (first row) to the middle."""
    q = np.linspace(1, 0, rows + 1)[:, None]
    x, z = edge[:, 0] * q, edge[:, 2] * q
    y = high(z) - SUNK - (FOLD[0] + FOLD[1] * (1 - q ** 4)) * crease(x) + 0.16 * (1 - q ** 2) * np.exp(-((np.abs(x) - 3.0) / 1.9) ** 2)
    y += (edge[:, 1] - y[0]) * q ** 6                                # it meets the wall
    P = np.stack([x, y, z], -1)
    P[-1] = P[-1].mean(0)
    return P


def inside(cols=FINE):
    """The band of leather in it, and in to the head, so that no light shows between them."""
    t, o, out, lean = plan(cols)
    k = np.array([(-THICK + 0.02, 0.05), (-THICK - 0.05, 0.5), (-THICK - 0.12, 2.0), (-THICK - 0.30, 2.5), (-1.3, 2.75), (-2.5, 2.8)])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
    k = PchipInterpolator(d, k)(np.linspace(0, d[-1], 25))
    P = np.stack([np.stack([o[:, 0] + out[:, 0] * s, y + 0 * t, o[:, 1] + out[:, 1] * s], -1) for s, y in k])
    P[:, -1] = P[:, 0]
    return P


class Even:
    """paint.Noise for grids."""

    def __init__(self, seed):
        self.n = paint.Noise(seed)

    def __call__(self, P, size):
        return self.n(P.reshape(-1, 3), size).reshape(P.shape[:-1])


def pieces(seed=4):
    W = profile(110, Even(seed))
    out = [Piece("wall", "velvet", W, axis=4.0), Piece("crown", "velvet", lid(W[-1]), up=1), Piece("sweatband", "leather", inside(), inwards=True)]
    out[0].n = leaning(turned_out(out[0]))
    return out


def turned_out(q):
    """Which side of the wall one sees: it goes round two edges, so the piece's own guess may fail."""
    n = q.normals()
    mid = len(n) // 2
    return n * np.sign((n[mid] * q.P[mid] * [1, 0, 1]).sum())


def low(step=6):
    q = {p.name: p for p in pieces()}
    W = q["wall"].P
    rows = L.pick(W, 11, 2.2)
    parts = [named(L.strip(q["wall"], rows, np.arange(144 * i, 144 * (i + 1) + 1, step)), name) for i, name in enumerate(("wall", "wall2"))]
    parts.append(L.dome(q["crown"], 0, step, 260))
    for i, name in enumerate(("sweatband", "sweatband2")):
        parts.append(named(L.strip(q["sweatband"], L.pick(q["sweatband"].P, 5, 1.0), np.arange(144 * i, 144 * (i + 1) + 1, 12), size=0.6), name))
    return list(q.values()), parts


def shell(rows=60):
    """For seat.py: its outside from the foot to the middle of the top."""
    W = profile(110)
    first = int(np.argmax(W[:, 0, 1] > 0.10))
    P = np.concatenate([W[first:], lid(W[-1], rows)[1:]])
    crown = Piece("crown", "velvet", P, axis=4.0)
    return crown, None


def paint_hat(all_pieces, parts, uvs, head=None, S=512, seed=4):
    m = paint.Mesh(parts, uvs)
    tx = paint.Texels(m, S)
    name = np.array([q.name.rstrip("2") for q in parts])[tx.part]
    ao = paint.shadow(tx, paint.sheet_scene(all_pieces, head))
    noise = paint.Noise(seed)
    P = tx.P
    velvet = np.isin(name, ("wall", "crown"))
    # the pile lies this way here and that way there, as hands have left it
    brushed = noise(P * [1, 0.55, 1], 3.2) + 0.55 * noise(P * [1, 0.7, 1], 1.4)
    # card is never quite even, least where he takes hold of it, and the velvet over it draws small folds under the upper edge
    relief = np.where(velvet, 0.026 * noise(P * [1, 0.55, 1], 4.6) + 0.010 * noise(P * [1, 0.7, 1], 2.0), 0)
    # velvet is darkest where one looks straight into its pile, and shines where one looks along it: for somebody who stands in front that is
    # towards the sides and over the edges. The game's light does only a part of that by itself
    aside = np.degrees(np.arccos(np.clip(-tx.N[:, 2] / np.maximum(np.hypot(tx.N[:, 0], tx.N[:, 2]), 1e-6), -1, 1)))
    tone = np.where(velvet, 0.07 * brushed + SHEEN * soft(35, 100, aside), 0)
    wall = name == "wall"
    top = high(P[:, 2]) - FOLD[0] * crease(P[:, 0])
    down = top - P[:, 1]
    relief[wall] += (0.006 * bump(P[:, 1] - 0.30, 0.25) + 0.006 * bump(down - 0.45, 0.30))[wall]    # turned in at both edges
    middle = np.exp(-((P[:, 0] / 1.9) ** 2))                         # in front and behind, where it is folded
    relief[wall] += ((0.007 + 0.010 * middle) * soft(0.25, 0.7, down) * (1 - soft(1.0, 3.2, down)) * noise(P * [1, 0.16, 1], 0.62))[wall]
    relief[wall] += (0.022 * np.exp(-((np.abs(P[:, 0]) / 0.16) ** 1.3)) * soft(0.6, 3.0, P[:, 1]))[wall]
    tone[wall] += (1.0 * bump(down, 0.24) + 0.45 * bump(P[:, 1], 0.20))[wall]
    x, y = tx.grain.T
    band = name == "sweatband"
    a, thread = paint.stitches(y - 0.42, x, 0.28, 0.035)
    relief[band] += (a + 0.004 * noise(P, 0.12) + 0.010 * noise(P * [1, 2.5, 1], 1.6))[band]
    dark = np.clip(ao, 0.05, 1) ** 0.42
    shade = np.clip(VELVET * dark * (1 + tone), 0, 1)
    own = np.array(LINING) * (dark * (1 + 0.05 * noise(P, 1.0) + 0.06 * noise(P, 0.25)))[:, None] * (1 + 0.5 * thread * band)[:, None]
    return m, tx, ao, dict(shade=shade, relief=relief, velvet=velvet.astype(float), own=own, band=band.astype(float))


def save(tx, stem, look):
    n = len(tx.x)
    paint.save(tx, stem, look["shade"], look["relief"], look["velvet"], 0 * look["velvet"], (look["own"], look["band"]), np.tile([0.16, 0.0, 0.60], (n, 1)))
