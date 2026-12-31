"""The sleeves once more, three times as fine as the first pass, with their form and their folds. Step 1 ends with this;
`python3 sleeves.py` does only this part again.

Slack alone does not make a tailor's sleeve: the cloth stays soft everywhere or crumples like paper. A sleeve that is pushed
together buckles into a staggered net of hollows, and so vanilla's coats have it: each hollow with a short steep side above, a
crease, and a long flat side below, pointed at both ends; where two meet there is an edge. They are laid out first, no two
alike and none deep, and over them the few long folds that a pressed worsted sleeve shows: drags from the armpit, a break at
the elbow. Then the cloth gets just the length that they need and settles over them (slack.py), which joins some of them and
takes the hardness out.

A place on the sleeve is given as the angle round the arm (0 outwards, 90 in front, 180 towards the body, -90 behind) and
as cm along the arm below the shoulder joint (elbow 24.5, wrist 49). Both arms count the same way.
"""
import pickle
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.ndimage import gaussian_filter, maximum_filter

import folds
import slack
from body import WORK
from clay import normals
from form import quads, triangles
from occlusion import cast
from stand import arm_weights, arms, blend, matrices, step
from suit_drape import FLEX, body_under, opened, too_close
from surface import refine, unit

FINE = 3
# The sleeve's section, measured on vanilla's coats: flat outside and behind, so that a crossed arm does not look like a ball.
#        cm    half widths: outwards, inwards, front, back    how square (2 = an ellipse)
FORM = [(-6, 6.40, 7.0, 8.0, 8.6, 2.50), (2, 6.25, 7.0, 7.3, 8.4, 2.50), (6, 6.00, 6.8, 6.7, 8.0, 2.40), (11, 5.50, 7.2, 5.9, 7.3, 2.70),
        (14, 5.35, 7.4, 5.7, 6.9, 2.70), (17, 5.30, 7.3, 5.8, 6.6, 2.60), (20, 5.15, 7.0, 5.9, 6.2, 2.60), (23, 5.05, 6.7, 5.7, 5.6, 2.60),
        (26, 4.90, 6.3, 5.2, 5.5, 2.60), (30, 4.75, 5.9, 5.1, 6.0, 2.50), (36, 4.55, 5.4, 5.0, 5.3, 2.40), (44, 4.35, 4.6, 4.9, 4.9, 2.20),
        (52, 4.20, 4.3, 4.9, 4.9, 2.10)]
# Its head goes on from the shoulder's line and turns down in a corner: how far down it reaches along the cloth, where the
# corner is (cm from the seam, in x and y), how sharp it is, and up to how many cm from the shoulder point along the seam.
HEAD = dict(reach=5.5, corner=(1.0, -1.6), sharp=1.8, wide=(4.0, 13.0))

# How deep the hollows of the net are (cm), by cm down the arm and angle. The game's light falls steeply from above, so every
# level hollow is a dark band on a hanging arm: they stay shallow, least so outside and behind, which the crossed arm shows.
ANGLES = np.arange(-180, 181, 30.0)
DOWN = np.arange(4, 41, 4.0)
#                   -180  -150  -120   -90   -60   -30     0    30    60    90   120   150   180
DEEP = np.array([(0.05, 0.10, 0.20, 0.20, 0.10, 0.00, 0.00, 0.05, 0.13, 0.16, 0.16, 0.08, 0.05),
                 (0.16, 0.19, 0.30, 0.32, 0.29, 0.17, 0.15, 0.18, 0.26, 0.29, 0.24, 0.18, 0.16),
                 (0.29, 0.33, 0.43, 0.48, 0.46, 0.48, 0.45, 0.42, 0.47, 0.47, 0.40, 0.29, 0.29),
                 (0.35, 0.40, 0.50, 0.56, 0.57, 0.60, 0.56, 0.53, 0.58, 0.58, 0.48, 0.36, 0.35),
                 (0.38, 0.43, 0.50, 0.53, 0.54, 0.58, 0.55, 0.46, 0.46, 0.45, 0.40, 0.37, 0.38),
                 (0.35, 0.38, 0.41, 0.43, 0.41, 0.45, 0.46, 0.34, 0.32, 0.32, 0.31, 0.33, 0.35),
                 (0.31, 0.33, 0.35, 0.37, 0.36, 0.40, 0.42, 0.31, 0.29, 0.29, 0.28, 0.29, 0.31),
                 (0.22, 0.25, 0.29, 0.33, 0.34, 0.39, 0.38, 0.35, 0.35, 0.35, 0.30, 0.24, 0.22),
                 (0.11, 0.12, 0.17, 0.20, 0.24, 0.30, 0.27, 0.26, 0.26, 0.24, 0.19, 0.14, 0.11),
                 (0.05, 0.06, 0.07, 0.10, 0.13, 0.16, 0.14, 0.12, 0.12, 0.10, 0.08, 0.05, 0.05)])
LEAN = np.array([-0.12, -0.53, -0.57, -0.47, -0.05, 0.26, 0.45, 0.53, 0.57, 0.62, 0.68, 0.47, -0.12])      # how steeply the creases slant, by angle: + falls outwards
LESS = (18, 22, 28, 33), (1, 0.6, 0.6, 1)                  # share of that by cm down the arm: over the crook they lie more level
# The net: cm down the arm of the first and the last row, from one to the next; how many hollows lie in a row; half a hollow's
# length as a share of its room; how far out of place they lie (share of a row's step round and down), out of size and of slant
# (spread); how high the crease bows (cm); how steeply the steep side falls, and how wide it may be (cm).
NET = dict(first=6.2, last=37.5, gap=3.0, across=4, long=(0.85, 1.12), loose=(0.6, 0.6), uneven=0.4, astray=0.2, bow=(0.5, 1.8),
           slope=(0.45, 0.65), steep=(1.0, 2.3))
LIFT = 0.4                                                 # by how much of the hollows' mean depth the cloth between them stands out
SEED = {1: 8, -1: 9}                                       # another number, other folds: look at them from all sides, arms hanging and crossed
# The few folds that a good sleeve always has are drawn by hand over the net, which alone would crease it all over alike. Three
# points (angle, cm), then height, width of the flat side, of the steep side, depth of the hollow beside it (as a share), width
# of the way out of that. Points in the order of rising angle: the steep side lies below the line, in falling order above it.
RIDGES = {1: [(((2, -2.5), (-38, 3.2), (-82, 10.0)), 0.8, 4.6, 0.9, 0.7, 2.6),            # from the shoulder point down behind the arm: the raised arm's edge
              (((112, 10.5), (70, 4.6), (30, -1.2)), 0.38, 3.4, 0.9, 0.6, 2.4),           # over the front of the head
              (((-20, 18.6), (46, 14.0), (114, 9.2)), 0.5, 4.6, 1.5, 0.55, 3.0),          # two long drags from the armpit down and outwards
              (((-4, 25.4), (66, 20.0), (142, 16.4)), 0.52, 4.0, 1.5, 0.55, 2.8),
              (((44, 22.8), (104, 24.2), (166, 25.4)), 0.32, 3.0, 2.0, 0.4, 3.0),         # the break at the elbow: two that open from the crook like a fan
              (((26, 31.4), (84, 29.2), (148, 27.8)), 0.26, 3.0, 2.0, 0.4, 3.0),          # (level ones side by side look like rubber bands)
              (((-20, 35.6), (56, 34.0), (136, 31.0)), 0.18, 3.8, 2.0, 0.4, 3.0),         # one turn round the quiet forearm
              (((-134, 11.4), (-88, 15.0), (-40, 18.2)), 0.42, 4.2, 1.5, 0.5, 3.0),       # behind the upper arm
              (((-116, 24.4), (-70, 22.0), (-20, 22.8)), 0.38, 3.4, 1.5, 0.5, 2.8),       # over the elbow and under it
              (((-158, 26.8), (-110, 26.4), (-62, 29.0)), 0.3, 3.0, 1.6, 0.5, 2.8)],
          -1: [(((0, -2.4), (-42, 3.4), (-88, 10.6)), 0.72, 4.8, 0.9, 0.7, 2.6),
               (((116, 11.2), (66, 5.0), (24, -1.4)), 0.4, 3.6, 0.9, 0.6, 2.4),
               (((-6, 20.4), (58, 14.6), (124, 9.6)), 0.52, 4.6, 1.5, 0.55, 3.0),
               (((6, 25.2), (76, 19.6), (148, 16.4)), 0.5, 4.0, 1.5, 0.55, 2.8),
               (((40, 22.4), (104, 23.4), (168, 25.0)), 0.32, 3.0, 2.0, 0.4, 3.0),
               (((30, 31.0), (88, 28.6), (150, 27.2)), 0.26, 3.0, 2.0, 0.4, 3.0),
               (((-10, 38.0), (60, 34.4), (140, 31.6)), 0.18, 3.8, 2.0, 0.4, 3.0),
               (((-128, 10.4), (-84, 14.4), (-36, 18.8)), 0.42, 4.2, 1.5, 0.5, 3.0),
               (((-126, 24.6), (-78, 21.6), (-26, 22.6)), 0.38, 3.4, 1.5, 0.5, 2.8),
               (((-150, 27.4), (-104, 26.8), (-54, 29.4)), 0.3, 3.0, 1.6, 0.5, 2.8)]}


# ---------------------------------------------------------------- form
def place(P, s, bend=6.0):
    """Where points lie on the arm: cm along it, angle round it, distance from its axis, and the way out from there. The
    axis turns the elbow in a curve, or the sleeve would have a kink there. bend: half that curve's length."""
    _, (S, E, H) = arms(**FLEX)
    p = P * [s, 1, 1]
    upper = np.linalg.norm(E - S)
    u, v = (E - S) / upper, unit(H - E)

    def axis(t):
        k = np.clip((t - upper + bend) / (2 * bend), 0, 1)[..., None]
        t = t[..., None]
        curve = E - u * bend + 2 * bend * (u * (k - k * k / 2) + v * k * k / 2)
        return np.where(t < upper - bend, S + u * t, np.where(t > upper + bend, E + v * (t - upper), curve)), u * (1 - k) + v * k

    far = (p - E) @ v
    t = np.where(far > 0, upper + far, np.minimum((p - S) @ u, upper))
    for _ in range(25):
        c, way = axis(t)
        t = t + 0.8 * ((p - c) * way).sum(-1) / (way * way).sum(-1)
    c, way = axis(t)
    way, out = unit(way), p - c
    front = unit([0, 0, -1.0] + way * way[..., 2:])
    side = np.cross(way, front)
    side *= np.sign(side[..., :1])
    return t, np.degrees(np.arctan2((out * front).sum(-1), (out * side).sum(-1))), np.linalg.norm(out, axis=-1), unit(out) * [s, 1, 1]


def downwards(P):
    """cm of cloth from the armhole to every point."""
    return np.r_[np.zeros((1, P.shape[1])), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]


def shaped(P, s):
    """The plain sleeve with the sections of FORM, from the armhole's round on."""
    t, a, r, out = place(P, s)
    T = np.array(FORM)
    o, i, f, b, n = np.moveaxis(PchipInterpolator(T[:, 0], T[:, 1:])(np.clip(t, T[0, 0], T[-1, 0])), -1, 0)
    x, z = np.cos(np.radians(a)), np.sin(np.radians(a))
    R = (np.abs(x / np.where(x > 0, o, i)) ** n + np.abs(z / np.where(z > 0, f, b)) ** n) ** (-1 / n)
    return P + out * ((R - r) * step((downwards(P) - 1) / 6) * (1 - step((t - 40) / 8)))[..., None]


def headed(P, s):
    """The sleeve's head: a curve from the seam to the corner and down, column by column. Without it there is a hollow
    behind the seam, and the raised arm sits in the shoulder like a ball in its socket."""
    P, v, seam = P.copy(), downwards(P), np.linalg.norm(np.diff(P[0], axis=0, append=P[:1, 0]), axis=1)
    from_top = np.minimum(np.r_[0, np.cumsum(seam)[:-1]], np.cumsum(seam[::-1])[::-1])      # column 0 is the shoulder point
    much = 1 - step((from_top - HEAD["wide"][0]) / np.ptp(HEAD["wide"]))
    t = np.linspace(0, 1, 400)[:, None]
    a, b, c = (1 - t) ** 2, 2 * HEAD["sharp"] * t * (1 - t), t * t
    for j in np.where(much > 0)[0]:
        i = v[:, j] < HEAD["reach"]
        end = [np.interp(HEAD["reach"], v[:, j], q) for q in P[:, j].T]
        curve = (a * P[0, j] + b * (P[0, j] + [HEAD["corner"][0] * s, HEAD["corner"][1], 0]) + c * end) / (a + b + c)
        long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(curve, axis=0), axis=1))]
        P[i, j] += much[j] * (np.stack([np.interp(v[i, j] / HEAD["reach"] * long[-1], long, q) for q in curve.T], 1) - P[i, j])
    return P


# ---------------------------------------------------------------- folds
def hollows(F, seed):
    """How deep the cloth sinks: the net of hollows, every other row shifted by half. Where two overlap, the deeper one counts,
    which leaves an edge between them."""
    rng = np.random.default_rng(seed)
    deep = RegularGridInterpolator((DOWN, ANGLES), DEEP)
    k, h = NET, np.zeros(F.t.shape)
    for i in range(int((k["last"] - k["first"]) / k["gap"]) + 1):
        for j in range(k["across"]):
            a = ((j + 0.5 * (i % 2) + k["loose"][0] * rng.uniform(-0.5, 0.5)) / k["across"] * 360 + 180) % 360 - 180
            t = k["first"] + (i + k["loose"][1] * rng.uniform(-0.5, 0.5)) * k["gap"]
            low = deep([(np.clip(t, DOWN[0], DOWN[-1]), a)])[0] * np.exp(rng.normal(0, k["uneven"]))
            cm = F.girth[np.abs(F.t - t).argmin(0)[0], 0] / 360                     # of cloth for a degree
            half = 180 / k["across"] * rng.uniform(*k["long"]) * cm
            lean = np.interp(a, ANGLES, LEAN) * np.interp(t, *LESS) + rng.normal(0, k["astray"])
            bow, skew = rng.uniform(*k["bow"]), rng.normal(0, 0.25)                  # one end hangs more than the other
            steep = np.clip(low / rng.uniform(*k["slope"]), *k["steep"])
            flat = max(2 * k["gap"] - steep, 1.5)
            x = ((F.a - a + 180) % 360 - 180) * cm / half
            y = F.t - t + lean * x * half - bow * (x * x - 0.33) * (1 + skew * np.sign(x))      # cm below the crease
            wide = np.where(y < 0, steep, flat) * np.maximum(1 - np.abs(x), 0) ** 0.8
            h = np.maximum(h, low * np.maximum(1 - x * x, 0) * np.maximum(1 - np.abs(y) / np.maximum(wide, 1e-3), 0))
    return h


def drawn(F, s):
    """The folds of a sleeve as heights over its plain form."""
    def one(line, *how):
        a, t = line[1]                                               # cm round the arm, counted from the fold's middle
        cm = F.girth[np.abs(F.t - t).argmin(0)[0], 0] / 360
        return folds.ledge(((F.a - a + 180) % 360 - 180) * cm, F.t, [((b - a) * cm, u) for b, u in line], *how)
    h = -hollows(F, SEED[s]) * step((F.t - 0.5) / 2.5) * (1 - 0.75 * step((F.t - 38) / 6)) * step((46 - F.t) / 4) * step((F.v - 0.6) / 3.5)
    h -= LIFT * gaussian_filter(h, 14, mode=("nearest", "wrap"))
    h += sum(one(*f) for f in RIDGES[s]) * step((F.v - 0.2) / 2.2)
    return gaussian_filter(h, (0.8, 0.9), mode=("nearest", "wrap"))


# ---------------------------------------------------------------- everything together
def fine_sleeve(J, X, s):
    """One sleeve in its folds, and its plain form under them: (rows, columns, 3) each, columns running round. X: the
    first pass, which holds the armhole."""
    k, g = FINE, J.g[s]["sleeve"]
    cut, laid = (refine(a[g], k, True)[:, :-1] for a in (J.X, X))
    R, C = cut.shape[:2]
    tri = triangles(quads(np.arange(R * C).reshape(R, C), True))
    tri = tri if s > 0 else tri[:, ::-1]
    face = lambda P: unit(normals(P.reshape(-1, 3), tri)).reshape(P.shape)
    # the cut on the standing figure, sewn to the armhole of the first pass
    W = arm_weights(cut.reshape(-1, 3), s)
    B = blend(W, matrices(**FLEX)) @ np.linalg.inv(blend(W, matrices()))
    P = (np.einsum("vij,vj->vi", B[:, :3, :3], cut.reshape(-1, 3)) + B[:, :3, 3]).reshape(cut.shape)
    P += (laid[0] - P[0]) * (1 - step(np.arange(R) / (4.0 * k)))[:, None, None]
    P = headed(shaped(P, s), s)
    N, (t, a, _, _) = face(P), place(P, s)
    h = drawn(SimpleNamespace(t=t, a=a, v=downwards(P), girth=np.linalg.norm(np.roll(P, -1, 1) - P, axis=-1).sum(1, keepdims=True)), s)
    # length for the folds, evened out: where exactly it goes, the cloth decides; taut round the arm, or it falls into flutes
    more = np.stack([gaussian_filter(e, (12, 8.6), mode=("nearest", "wrap")) for e in np.moveaxis(slack.longer(P, P + N * h[..., None], True), -1, 0)], -1)
    more[..., 0] = np.minimum(more[..., 0], 0) - 0.008
    V, T, arm = body_under(matrices(**FLEX))
    T = T[arm > 0.3]
    free = cast((P + 0.02 * N).reshape(-1, 3), -N.reshape(-1, 3), V, T, 6.0).reshape(R, C)
    loose = step((t - 1) / 4) * (1 - 0.6 * step((t - 38) / 6)) * step((46 - t) / 4)
    lo, hi = -np.minimum(np.maximum(-h, 0) + 0.35 * loose, np.maximum(free - 0.35, 0.05)), np.maximum(h, 0) + 0.35 * loose
    held = np.zeros((R, C))
    held[0] = held[-1] = 1
    sunk = None
    for m, bend, dt in ((2, 6.0, 1 / 1200), (1, 1.2, 1 / 2000)):
        n = np.arange(held[::m, ::m].size).reshape(held[::m, ::m].shape)
        net = slack.Net([np.c_[n, n[:, :1]]], [(n[:, -1:], n[:, 1:2])])
        shut = lambda a: [np.concatenate([a[::m, ::m], a[::m, ::m][:, :1]], 1)]
        sunk = slack.lay(net, shut(P), shut(N), shut(more), shut(lo), shut(hi), shut(h) if sunk is None else [refine(sunk[0][:, :-1], 2, True)],
                         held=shut(held), pull=300.0, aim=shut(h), firm=2500.0, bend=bend, steps=1500, dt=dt)
    Q = opened(P + sunk[0][:, :-1], s, least=0.25, fixed=k)
    # off the skin
    y = Q[..., 1]
    gap = 0.45 + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (np.abs(Q[..., 0]) > 19)
    for _ in range(3):
        m = face(Q)
        need = too_close(Q.reshape(-1, 3), m.reshape(-1, 3), V, T, gap.ravel()).reshape(R, C)
        need[:2 * k] *= np.linspace(0, 1, 2 * k)[:, None]
        soft = gaussian_filter(maximum_filter(need, 9, mode=("nearest", "wrap")), 3.0, mode=("nearest", "wrap"))
        soft[0] = 0
        Q += m * soft[..., None]
    return Q, P


def both(J, X):
    """{1: left, -1: right} of the sleeves in their folds, and of their plain forms."""
    out = {s: fine_sleeve(J, X, s) for s in (1, -1)}
    return {s: a for s, (a, _) in out.items()}, {s: b for s, (_, b) in out.items()}


if __name__ == "__main__":
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    d["sleeves"], d["plain"] = both(d["jacket"], d["laid"])
    pickle.dump(d, open(WORK + "/jacket.pkl", "wb"))
