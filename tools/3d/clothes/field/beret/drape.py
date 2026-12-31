"""Lets a military beret settle on the head: a flat bag of felt on a leather band, pulled to the right.
Step 1:  python3 drape.py [OUT.pkl]          (coordinates of the head's mesh: x to the wearer's left, y up, z to the back)

The bag is one piece: a disc, folded under at its rim, running back in to the band. First it is drawn down to the right, as the
hand does that shapes it wet, then it hangs by its own weight and stiffness. The front left, where the badge sits, is stiffened
and stands up."""
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent), str(HERE.parent.parent.parent)]

from body import WORK
from cloth import body_field, sampled
from felt import bends, settle
from gamefiles import every, first, read_mesh
from gameview import HEAD, find_asset

TOP = float(HEAD.p[:, 1].max())
MID = np.array([0.0, -1.5])                      # middle of the skull (x, z)
AROUND, RIM = 144, 14.2                          # points round the band; radius of the bag laid flat
STEP = 0.5                                       # cm between rings
EDGE = [(0, 7.9), (45, 8.5), (90, 9.9), (135, 11.5), (180, 12.4)]      # the band's lower edge: degrees from the front, cm below the crown
HIGH = 1.35                                      # height of the leather band
ROOM = 0.52, 0.85                                # the band's distance from the skin: at least; share of the hair's height below it, which it presses down
CLEAR = 0.25                                     # the felt's distance from the hair
# What the game's soldiers and townsmen have on their heads under a hat with the tag pope_cap1
CUTS = "male_hair_european_05_entity", "male_hair_european_13_entity", "male_hair_european_08_pope_cap1_entity"
THICK = 1.4                                      # no more room than this (the last one is thicker at the nape)
WEIGHT, STIFF, FIRM = 0.045, 600.0, 2.2e5        # wet felt: g/cm2, against bending (dyn cm), against stretching (dyn/cm); dry it is stiffer
BADGE = 22.0, 20.0, 4.8                          # the stiffened front: its middle and half width (degrees, to the left), its height above the band (cm)
# The hands that shape it, as many times its weight and where to: one draws it over to the right, then the other presses the flap
# that hangs there down against the head
DRAW, PRESS = (6.0, (-0.66, -0.72, 0.22), 3500), (5.5, (-0.08, -0.99, 0.05), 5000)
REST = 0.8                                       # how firmly the crown is held meanwhile
FLAP = -7.0, 2.5, 0.15                           # the flap begins this far to the right, over so many cm; it lies this close to hair and ear
SHRINKS = 0.0005                                 # how little wet felt resists being pushed together: it is moulded, it does not fold


def skull(ears=False):
    """The head above the band's line, without ears and brow: triangles."""
    t = HEAD.tri
    m = HEAD.p[t].mean(1)
    ear = (np.abs(m[:, 0]) > 7.6) & (m[:, 1] < TOP - 9.5) & (not ears)
    return HEAD.p, t[(m[:, 1] > TOP - (21 if ears else 15)) & ~ear]


def hair():
    """The hair's height over the skin: points of the scalp, their normals, cm."""
    P, N = sampled(*skull(), 0.45)
    tree, high = cKDTree(P), np.zeros(len(P))
    for name in CUTS:
        folder, tree_, e = find_asset(name)
        px = next(p for p in every(tree_, "pdxmesh") if first(p, "name") == first(e, "pdxmesh"))
        for m in read_mesh(str(folder / first(px, "file"))):
            q = np.r_[m.p, m.p[m.tri].mean(1)]
            i = tree.query(q, 5)[1]
            h = np.einsum("vkj,vkj->vk", q[:, None] - P[i], N[i]).mean(1)
            for c, v in zip(P[i[:, 0]], h):
                k = tree.query_ball_point(c, 1.1)
                high[k] = np.maximum(high[k], v)
    d = ((P[:, None] - P[None]) ** 2).sum(-1)
    w = np.exp(-d / 2 / 0.8 ** 2)
    return P, N, (w @ np.minimum(high, THICK)) / w.sum(1)


def direction(a):
    """Unit vectors in the plan: 0 degrees = front, 90 = the wearer's left."""
    a = np.radians(a)
    return np.stack([np.sin(a), -np.cos(a)], -1)


def head_line(a, y, V, T):
    """Distance of the skin from the middle in directions a (degrees) at heights y."""
    P, N = sampled(V, T, 0.12)
    q = P[:, [0, 2]] - MID
    b, r = np.degrees(np.arctan2(q[:, 0], -q[:, 1])), np.hypot(*q.T)
    out = []
    for i, h in zip(np.ravel(a), np.ravel(y)):
        w = np.exp(-(((b - i + 180) % 360 - 180) / 3.5) ** 2 - ((P[:, 1] - h) / 0.45) ** 2)
        out.append((w * r).sum() / w.sum())
    return np.array(out).reshape(np.shape(a))


def ring(up):
    """The band `up` cm above its lower edge: a smooth oval round the head."""
    a = np.arange(AROUND) * 360 / AROUND
    low = np.interp(np.abs((a + 180) % 360 - 180), *np.array(EDGE).T)
    f = np.fft.rfft(low)
    f[9:] = 0
    y = TOP - np.fft.irfft(f, AROUND) + up
    V, T = skull()
    r = head_line(a, np.minimum(y, TOP - 7.0), V, T)
    f = np.fft.rfft(r)
    f[5:] = 0                                                        # leather does not follow every hollow
    P, _, h = hair()
    q = MID + r[:, None] * direction(a)
    room = np.maximum(ROOM[0], ROOM[1] * h[cKDTree(P).query(np.c_[q[:, 0], y, q[:, 1]], 12)[1]].mean(1))
    g = np.fft.rfft(room)
    g[7:] = 0
    r = np.maximum(np.fft.irfft(f, AROUND), r - 0.10) + np.maximum(np.fft.irfft(g, AROUND), ROOM[0])
    return np.c_[MID[0] + r * np.sin(np.radians(a)), y, MID[1] - r * np.cos(np.radians(a))]


class Bag:
    """The bag laid flat, as rings of points from the middle over the rim to the band, and its springs."""

    def __init__(self, around):
        long = 2 * RIM - around
        n = int(round(long / STEP))
        self.s = np.arange(1, n + 1) * long / n                      # cm from the middle along the felt
        self.rho = np.minimum(RIM - np.sqrt((self.s - RIM) ** 2 + 0.35 ** 2) + 0.35, self.s)      # radius; the fold at the rim is round
        self.a = np.arange(AROUND) * 360 / AROUND
        m, ds, da = AROUND, long / n, 2 * np.pi / AROUND
        g = np.arange(n * m).reshape(n, m)
        r = np.roll(g, -1, 1)
        q = np.stack([g[:-1], r[:-1], r[1:], g[1:]], -1).reshape(-1, 4)
        mid = n * m
        self.tri = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]], np.stack([np.full(m, mid), r[0], g[0]], 1)]
        self.g, self.count = g, n * m + 1
        hoop = self.rho * da
        pair = lambda a, b, L, k: (np.stack([a.ravel(), b.ravel()], 1), np.broadcast_to(L, a.shape).ravel(), np.broadcast_to(k, a.shape).ravel())
        wide = (hoop[:-1] + hoop[1:])[:, None] / 2
        slant = np.hypot(ds, wide)
        E = [pair(g, r, hoop[:, None], FIRM * ds / hoop[:, None]), pair(g[:-1], g[1:], ds, FIRM * wide / ds),
             pair(g[:-1], r[1:], slant, 0.25 * FIRM), pair(r[:-1], g[1:], slant, 0.25 * FIRM),
             pair(np.full(m, mid), g[0], self.s[0], FIRM * hoop[0] / ds)]
        self.e, self.rest, self.ke = (np.concatenate(k) for k in zip(*E))
        run = lambda a, b, c, h, k: (np.stack([a.ravel(), b.ravel(), c.ravel()], 1), np.broadcast_to(h, a.shape).ravel(), np.broadcast_to(k, a.shape).ravel())
        rr = np.roll(g, 1, 1)
        B = [run(g[:-2], g[1:-1], g[2:], ds, STIFF * hoop[1:-1, None] / ds), run(rr, g, r, hoop[:, None], STIFF * ds / hoop[:, None])]
        self.b, h, self.kb = (np.concatenate(k) for k in zip(*B))
        self.h = np.stack([h, h], 1)
        area = np.r_[(hoop[:, None] * ds * np.ones((n, m))).ravel(), np.pi * self.s[0] ** 2 / 3]
        self.mass = WEIGHT * area
        self.home = np.r_[np.stack([self.s[:, None] * np.sin(np.radians(self.a)), 0 * g, -self.s[:, None] * np.cos(np.radians(self.a))], -1).reshape(-1, 3), [[0, 0, 0]]]
        mid_, half, tall = BADGE                                     # the stiffened front left
        up = self.s[-1] - self.s                                     # cm above the band
        k = np.exp(-(((self.a - mid_ + 180) % 360 - 180) / half) ** 4)[None] * np.exp(-(up / tall) ** 6)[:, None]
        self.badge = np.r_[k.ravel(), 0]
        self.give = 0.45 + 2.0 * self.badge[self.b[:, 1]]
        self.kb = self.kb * (1 + 60 * self.badge[self.b[:, 1]])


def start(bag, high):
    """The flat bag, tilted to the right over the head, its last ring on the band."""
    d = direction(bag.a)
    under = bag.s > RIM
    n, m = bag.g.shape
    x = np.zeros((n, m, 3))
    x[..., 0], x[..., 2] = bag.rho[:, None] * d[:, 0], bag.rho[:, None] * d[:, 1] + MID[1]
    x[..., 1] = np.where(under, -0.5 - 0.3 * (bag.s - RIM), 0.5)[:, None]
    c, k = np.cos(np.radians(TILT)), np.sin(np.radians(TILT))
    move = lambda x: np.stack([x[..., 0] * c - x[..., 1] * k, x[..., 0] * k + x[..., 1] * c, x[..., 2]], -1) + [SHIFT, TOP + 3.0, 0.0]
    x = move(x)
    t = np.clip((bag.s - RIM) / (bag.s[-1] - RIM), 0, 1)[:, None, None] ** 1.5
    x = x * (1 - t) + high[None] * t
    return np.r_[x.reshape(-1, 3), move(np.array([[0, 0.5, MID[1]]]))]


TILT, SHIFT, LEAN = 20.0, -1.8, 0.12


def even(x, bag, times):
    """Takes out the fine ripple of a net whose threads were pushed together: every point goes half way to its neighbours."""
    X, mid = x[bag.g].copy(), x[-1].copy()
    for _ in range(times):
        X = 0.5 * X + 0.25 * (np.roll(X, 1, 1) + np.roll(X, -1, 1))
        inner = X[0].mean(0)
        X[:-1] = 0.5 * X[:-1] + 0.25 * (np.r_[mid[None, None].repeat(AROUND, 1), X[:-2]] + X[1:])
        mid = 0.5 * mid + 0.5 * inner
    X[-1] = x[bag.g[-1]]
    return np.r_[X.reshape(-1, 3), mid[None]]


def main(out, quick=False):
    low, high = ring(0.0), ring(HIGH)
    girth = np.linalg.norm(np.roll(high, -1, 0) - high, axis=1).sum()
    print("band %.1f cm round" % girth)
    bag = Bag(girth / 2 / np.pi)
    x = start(bag, high)
    held = np.zeros(bag.count, bool)
    held[bag.g[-1]] = True
    goal = x.copy()
    up = np.clip(bag.s[-1] - bag.s, 0, BADGE[2] + 1)[:, None, None]  # the stiffened part stands on the band, leaning out a little
    out_ = np.c_[direction(bag.a)[:, 0], np.zeros(AROUND), direction(bag.a)[:, 1]]
    wall = high[None] + up * (0.985 * np.array([0, 1.0, 0]) + LEAN * out_[None])
    goal[bag.g] = np.where(bag.badge[bag.g][..., None] > 0.02, wall, goal[bag.g])
    kt, gap = 3000.0 * bag.badge, np.full(bag.count, CLEAR)
    box = (-17, TOP - 20, -19), (17, TOP + 9, 17)
    P, N, h = hair()
    q, n = sampled(*skull(), 0.2)
    d, i = cKDTree(P).query(q, 8)
    k = 1 / (d + 0.1)
    haired = body_field(q + n * ((k * h[i]).sum(1) / k.sum(1))[:, None], n, *box, smooth=0.4)
    skin = body_field(*sampled(*skull(True), 0.2), *box, smooth=0.4)
    body = np.minimum(haired[0], skin[0]), *skin[1:]                  # the hair's surface where there is hair, else skin and ear
    k = dict(held=held, goal=goal, home=bag.home, give=bag.give)
    f = 0.4 if quick else 1.0
    go = lambda x, rest, kb, pull, n, **o: settle(x, bag.mass, bag.tri, bag.e, rest, bag.ke, bag.b, bag.h, kb, body, gap, pull, kt=kt, steps=int(n * f), **k, **o)
    pull = lambda much, to: 981 * much * np.array(to) / np.linalg.norm(to)
    x = go(x, bag.rest, bag.kb, pull(*DRAW[:2]), DRAW[2], soft=SHRINKS, drag=8.0)
    k_ = np.clip((FLAP[0] - x[:, :1]) / FLAP[1], 0, 1)
    k_ = k_ * k_ * (3 - 2 * k_)
    gap = CLEAR + (FLAP[2] - CLEAR) * k_[:, 0]
    soft = bag.kb * (1 - 0.92 * k_[bag.b[:, 1], 0])                  # there the hand rolls the fold where it wants it
    x = go(x, bag.rest, soft, k_ * pull(*PRESS[:2]) + (1 - k_) * pull(REST, DRAW[1]), PRESS[2], soft=SHRINKS, drag=8.0, grip=0.15)
    x = drawn = even(x, bag, 3)
    # dry: it keeps the lengths and the bends it was given, and is firmer
    now = np.linalg.norm(x[bag.e[:, 0]] - x[bag.e[:, 1]], axis=1)
    x = go(x, now, 3 * bag.kb, (0, -981.0, 0), 2500, bent=0.85 * bends(x, bag.tri, bag.b, bag.h), grip=0.6, drag=14.0)
    x = even(x, bag, 1)
    with open(out, "wb") as f_:
        pickle.dump(dict(low=low, high=high, s=bag.s, x=x[bag.g], mid=x[-1], drawn=drawn[bag.g]), f_)
    return bag, low, high, x


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(WORK).parent / "beret" / "beret.pkl"))
