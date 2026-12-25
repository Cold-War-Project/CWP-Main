"""The furniture of the war room: materials and mouldings that all pieces share, so that they read as one set.

    body    black lacquer             window bodies
    wall    dark cast concrete        what is fixed to the edge of the screen
    table   green baize, padded rim   titles, the bar at the bottom, keys that decide
    keys    bakelite in steel sockets
    trims   dark steel; bright steel only where something is framed on purpose

Heights are texture pixels above the ground, like everything in stage.py. A light edge comes from the ring of
lamps, never from a drawn line. No moulding is wider than six pixels, three on a 1080p screen.
"""
import numpy as np

from stage import cloth, disc, metal, paint

LACQUER = paint("#1A1C1B", 0.45, bump=0.05, grain=2.2)
CONCRETE = paint("#212120", 0.65, bump=0.16, grain=2.4)
BAKELITE = paint("#272928", 0.26)
PADDING = paint("#101010", 0.22, coat=0.7)            # rim of the table
BAIZE = cloth("#1D4635", bump=0.45, grain=1.7)
RED = paint("#371412", 0.30, coat=0.4)
GLASS = paint("#172932", 0.14, coat=1.0)              # keys that lead to the map
STEEL = metal("#A09E99", 0.28, bump=0.03)
DARK_STEEL = metal("#5A5956", 0.32, bump=0.03)
HOLE = paint("#060606", 0.60)
WELL = paint("#141514", 0.55)

LIP = [(0, 0), (0, 1.2), (0.8, 2.0), (2.0, 2.0), (2.8, 1.2), (2.8, 0.2)]
TRIM = [(0, 0), (0, 1.4), (1.0, 2.4), (2.0, 2.4), (3.0, 1.4), (3.0, 0)]
BEZEL = [(0, 0), (0, 2.5), (1.2, 4.2), (3.5, 4.6), (5.5, 3.4), (5.5, 0.4)]


def edge(up, w=3.4):
    """Profile of a key of the given height: straight sides, a round shoulder w pixels wide."""
    return [(0, 0.2), (0, up - 2.6), (w * 0.2, up - 0.9), (w * 0.6, up - 0.1), (w, up)]


def dome(r, up, cap):
    """Profile of a round cap: sides of the height up, then a dome that rises by cap."""
    a = np.linspace(0.12, np.pi / 2 * 0.98, 18)
    return [(0, 0.4), (0, up), *zip(r * (1 - np.cos(a)), up + cap * np.sin(a))]


def ring(s, shape, profile=LIP, m=DARK_STEEL, z=0.0):
    """A moulding along an outline: lip of a socket, trim of a window, bezel of an instrument."""
    return s.loft(shape, [(o, h + z) for o, h in profile], m, cap=False)


def floor(s, shape, inset, m=HOLE, z=0.2):
    return s.loft(shape, [(inset, z)], m)


def key(s, shape, m=BAKELITE, up=9.0, gap=4.0):
    """A key in its socket. shape: outer edge of the lip."""
    ring(s, shape)
    floor(s, shape, 2.8)
    return s.loft(shape, [(o + gap, h) for o, h in edge(up)], m)


def round_key(s, x, y, r, m=BAKELITE, cap=0.30):
    """r: outer edge of the bezel."""
    ring(s, disc(x, y, r), BEZEL)
    floor(s, disc(x, y, r), 5.5)
    return s.loft(disc(x, y, r - 8), dome(r - 8, 5, (r - 8) * cap), m, smooth=60)


def well(s, shape, m=WELL):
    """A list or a gauge sunk into the ground: the lip catches the light, the floor lies in its shadow."""
    ring(s, shape, [(0, 0), (0, 1.0), (0.8, 1.8), (2.0, 1.8), (3.0, 0.8), (3.4, -1.6)])
    return floor(s, shape, 3.4, m, -1.6)


def over(a, b, x=0, y=0):
    """Lays the picture b on a, its corner at (x, y). Both h, w, 4."""
    b = b[max(-y, 0):, max(-x, 0):]
    under = a[max(y, 0):, max(x, 0):][:b.shape[0], :b.shape[1]]
    b = b[:under.shape[0], :under.shape[1]]
    k, rest = b[..., 3:], under[..., 3:] * (1 - b[..., 3:])
    under[..., :3] = (b[..., :3] * k + under[..., :3] * rest) / np.maximum(k + rest, 1e-4)
    under[..., 3:] = k + rest
    return a
