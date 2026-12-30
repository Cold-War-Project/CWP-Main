"""Lets a military beret settle on the head: a flat bag of felt on a leather band, pulled to the right.
Step 1:  python3 drape.py [OUT.pkl]          (coordinates of the head's mesh: x to the wearer's left, y up, z to the back)

The bag is one piece: a disc, folded under at its rim, running back in to the band. It hangs by its own weight and stiffness;
the front left, where the badge sits, is stiffened and stands up, the right side is drawn down over the ear."""
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent), str(HERE.parent.parent.parent)]

from body import WORK
from cloth import body_field, run, sampled
from gameview import HEAD

TOP = float(HEAD.p[:, 1].max())
MID = np.array([0.0, -1.5])                      # middle of the skull (x, z)
AROUND, RIM = 144, 13.6                          # points round the band; radius of the bag laid flat
STEP = 0.5                                       # cm between rings
EDGE = [(0, 7.9), (45, 8.5), (90, 9.9), (135, 11.5), (180, 12.4)]      # the band's lower edge: degrees from the front, cm below the crown
HIGH = 2.0                                       # height of the leather band
ROOM = 0.55                                      # the band's distance from the skin: hair lies under it
HAIR = 1.15                                      # the felt's


def skull():
    """The head without ears, brow and jaw: triangles above the band's line."""
    t = HEAD.tri
    m = HEAD.p[t].mean(1)
    ear = (np.abs(m[:, 0]) > 7.6) & (m[:, 1] < TOP - 9.5)
    return HEAD.p, t[(m[:, 1] > TOP - 15) & ~ear]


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
    r = np.maximum(np.fft.irfft(f, AROUND), r - 0.25) + ROOM
    return np.c_[MID[0] + r * np.sin(np.radians(a)), y, MID[1] - r * np.cos(np.radians(a))]


def bag(around):
    """The bag laid flat: radius of every ring and the way to it from the middle."""
    s = np.arange(1, int(round((2 * RIM - around) / STEP)) + 1) * (2 * RIM - around) / round((2 * RIM - around) / STEP)
    rho = RIM - np.sqrt((s - RIM) ** 2 + 0.35 ** 2) + 0.35           # the fold at the rim is round
    return s, np.minimum(rho, s) * 1.0


def main(out):
    low, high = ring(0.0), ring(HIGH)
    way = np.linalg.norm(np.roll(high, -1, 0) - high, axis=1)
    girth = way.sum()
    print("band %.1f cm round (size %.0f)" % (np.linalg.norm(np.roll(low, -1, 0) - low, axis=1).sum(), girth))
    s, rho = bag(girth / 2 / np.pi)
    n, m = len(s), AROUND
    a = np.arange(m) * 360 / m
    d = direction(a)
    # start: a flat bag tilted to the right over the head, its last ring on the band
    under = s > RIM
    x = np.zeros((n, m, 3))
    x[..., 0], x[..., 2] = rho[:, None] * d[:, 0], rho[:, None] * d[:, 1] + MID[1]
    x[..., 1] = np.where(under, -0.5 - 0.3 * (s - RIM), 0.5)[:, None]
    tilt = np.radians(TILT)
    c, k = np.cos(tilt), np.sin(tilt)
    top = np.array([SHIFT, TOP + 2.4, 0.0])
    x = np.stack([x[..., 0] * c - x[..., 1] * k, x[..., 0] * k + x[..., 1] * c, x[..., 2]], -1) + top
    t = np.clip((s - RIM) / (s[-1] - RIM), 0, 1)[:, None, None] ** 1.5
    x = x * (1 - t) + high[None] * t
    return low, high, s, rho, x


TILT, SHIFT = 24.0, -2.6


if __name__ == "__main__":
    low, high, s, rho, x = main(None)
    print(len(s), "rings", rho.round(1))
