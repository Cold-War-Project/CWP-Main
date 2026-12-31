"""The gold belt of the parade dress. Only the parade cloths wear it, on a mesh of their own in which the coat is drawn in under it."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import ConvexHull

from officer_parts import dome
from surface import unit

LOW, HIGH = 98.0, 102.6                                              # its edges; the third button lies in the middle. (The coat's mesh has rows at 98.0 and 101.6)
THICK, SUNK, PULL = 0.28, 0.42, 0.85                                 # how far it stands out, how far its edges turn in, how much it draws the coat in
FADE = 7.5                                                           # cm above and below it until the coat hangs as before
BUCKLE = 2.75, 2.55, 0.46                                            # half width, half height, how far it stands out
AXIS = -3.5                                                          # z of the body's middle at the waist
ROOM = 0.14                                                          # cm that the coat stays under it on other builds
PIECES, DROPPED = ("belt_l", "belt_r", "buckle"), ("button_2",)      # the belt itself; what it hides


def outline(by, y):
    """The coat at height y as the game's mesh has it: angle round the body (0 in front, on to the wearer's left), distance from the middle."""
    out = []
    for name, keep in (("front_l", -9.0), ("front_r", 2.3), ("back", None)):
        p = by[name]
        P, rows = getattr(p, "mesh", (p.P,))[0], p.r[(p.r >= p.r0) & (p.r <= p.up)]
        for c in p.c[p.c >= p.c0]:
            q = p.at(P, rows, np.full(len(rows), c))
            q = q[np.isfinite(q).all(1)]
            x, z = (np.interp(y, q[:, 1], q[:, i]) for i in (0, 2))
            if name != "front_r" or x < -keep:                       # further in it lies under the left one
                out.append((x, z))
    x, z = np.array(out).T
    a = np.arctan2(x, AXIS - z)
    o = np.argsort(a)
    return a[o], np.hypot(x, z - AXIS)[o]


def along(a, r, t):
    """The outline's distance at angles t, on straight lines between its corners."""
    a, r = np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[r[-1], r, r[0]]
    x, z = r * np.sin(a), r * np.cos(a)
    i = np.clip(np.searchsorted(a, t) - 1, 0, len(a) - 2)
    ex, ez = x[i + 1] - x[i], z[i + 1] - z[i]
    return (x[i] * ez - z[i] * ex) / (np.sin(t) * ez - np.cos(t) * ex)


def ring(by):
    """The belt's inner side: angles, and for its lower and upper edge the coat's distance there and its own. It is taut and stiff: where
    the coat falls in it goes straight on."""
    t = np.linspace(-np.pi, np.pi, 721)
    rows = []
    for y in (LOW, HIGH):
        a, r = outline(by, y)
        cloth = along(a, r, t)
        q = np.c_[cloth * np.sin(t), cloth * np.cos(t)]
        k = np.sort(ConvexHull(q[:-1]).vertices)
        hull = along(t[k], cloth[k], t)
        even = gaussian_filter1d(hull[:-1], 14, mode="wrap")
        even = np.r_[even, even[0]]
        rows.append((cloth, even + max(0, (hull - even).max())))
    return t, np.array(rows)                                         # (edge, cloth or belt, angle)


def make(by):
    """The belt in two halves that meet in front under the buckle and behind, and the buckle."""
    from pieces import Piece, extended, lines, sign_out, spine
    t, rows = ring(by)
    corners = np.sort(np.r_[outline(by, (LOW + HIGH) / 2)[0]])
    place = lambda v, a: np.stack([np.sin(a) * (r := np.interp(a, t, rows[0, 1]) * (1 - v) + np.interp(a, t, rows[1, 1]) * v + THICK), LOW + (HIGH - LOW) * v, AXIS - np.cos(a) * r], -1)
    out = []
    for s, tag in ((1, "l"), (-1, "r")):
        a = np.linspace(0, np.pi, 161) * s
        L = place(*np.meshgrid(np.linspace(0, 1, 13), a, indexing="ij"))
        flip = sign_out(L, spine(L))
        Q, m, use, r0, c0 = extended(L, flip, ("r0", "r1"), 0.07, dict(r0=SUNK, r1=SUNK))
        nr, nw = L.shape[:2]
        k = np.sort(corners[corners * s > 0] * s)
        k = k[(k > 0.09) & (k < np.pi - 0.05)]
        k = k[np.r_[True, np.diff(k) > 0.05]]                        # its corners lie where the coat has its own
        row = lambda v: r0 + np.asarray(v, float) * (nr - 1)
        R = lines([0, r0 - 1], row([0, (101.6 - LOW) / (HIGH - LOW), 1]), row(1) + 1, row(1) + 5)
        out.append(Piece("belt_" + tag, "tab", Q, m, use, R, np.r_[0, k / np.pi * (nw - 1), nw - 1], side=s, r0=r0, c0=0, K=1, flip=flip, core=(nr, nw), dense=1.2, ring=(t, rows)))
    c, up = place(np.array(0.5), np.array(0.0)), place(np.array(1.0), np.array(0.0)) - place(np.array(0.0), np.array(0.0))
    n = unit(np.cross([1.0, 0, 0], up))
    n = n * -np.sign(n[2])
    wide, high, thick = BUCKLE
    P = dome(c, n, high, thick)
    P[-1] -= n * 0.35                                                # its rim goes down into the belt, which bends away from it
    P[..., 0] *= wide / high
    from surface import grid_normals
    flip = 1 if np.nanmean((grid_normals(P)[1:4] * n).sum(-1)) > 0 else -1
    m = grid_normals(np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1), flip)[:, 3:-3]
    m[0] = n
    k = len(P)
    out.append(Piece("buckle", "button", P, m, None, [0, k - 5, k - 3, k - 1], np.linspace(0, P.shape[1] - 1, 25), side=1, disc=n, K=1, flip=flip, dense=1.6))
    return out


def drawn_in(V, ring):
    """How the coat moves where the belt draws it in, for points V of the standing figure: out or in to the belt, and in with it."""
    t, rows = ring
    a = np.arctan2(V[:, 0], AXIS - V[:, 2])
    v = np.clip((V[:, 1] - LOW) / (HIGH - LOW), 0, 1)
    d = [np.interp(a, t, belt - cloth) for cloth, belt in rows]
    far = np.maximum(np.maximum(LOW - V[:, 1], V[:, 1] - HIGH), 0) / FADE
    fade = np.where(far < 1, (1 - np.minimum(far, 1) ** 2) ** 2, 0)
    d = (d[0] * (1 - v) + d[1] * v - PULL) * fade
    return d[:, None] * np.c_[np.sin(a), 0 * a, -np.cos(a)]


def worn(G):
    """The finished mesh (gamemesh.py) with the belt on: the coat and what lies on it drawn in under it. Down there the figure stands as in the
    file's pose, and every body shape is drawn in alike."""
    from gamemesh import normals_again, vertex_normals
    V, name = G["stand"], np.array(G["names"])[G["piece"]].astype(str)
    of = lambda *k: np.any([np.char.startswith(name, x) for x in k], 0)
    a = np.arctan2(V[:, 0], AXIS - V[:, 2])
    d = np.where(of("belt", "buckle")[:, None], -PULL * np.c_[np.sin(a), 0 * a, -np.cos(a)], drawn_in(V, G["ring"])) * of("front", "back", "lining", "flap", "button", "belt", "buckle")[:, None]
    for i in np.unique(G["piece"][of("button", "buckle")]):          # metal keeps its form
        d[G["piece"] == i] = d[G["piece"] == i].mean(0)
    low = np.abs(d).max(1) > 0
    if np.abs(G["p"] - V)[low].max() > 1e-6:
        raise SystemExit("the belt reaches up to where the standing figure is not in the file's pose")
    turn = lambda P, n: unit(n + vertex_normals(P + d, G["tri"], G["seam"]) - vertex_normals(P, G["tri"], G["seam"]))
    out = dict(G, stand=V + d, stand_n=turn(V, G["stand_n"]), p=G["p"] + d, n=turn(G["p"], G["n"]), shapes={s: (P + d, n.copy()) for s, (P, n) in G["shapes"].items()})
    let_out(out)
    normals_again(out)
    return out


def let_out(G, rounds=4):
    """On another build the coat's flat triangles bend along lines of their own, and its corners came through the belt. So there the belt is
    let out, evenly along its length, until it clears the coat everywhere; the buckle goes with it."""
    from occlusion import cast
    V, tri, name, r = G["stand"], G["tri"], np.array(G["names"])[G["piece"]].astype(str), G["rc"][:, 0]
    of = lambda *k: np.any([np.char.startswith(name, x) for x in k], 0)      # noqa: E731
    ours, coat = of("belt"), of("front", "back") & (V[:, 1] > LOW - 5) & (V[:, 1] < HIGH + 5)
    rows = np.unique(r[ours])
    face = tri[(ours & (r >= rows[2]) & (r <= rows[-3]))[tri].all(1)]      # without its turned edges
    T = tri[coat[tri].any(1) & of("front", "back")[tri].all(1)]
    B = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 7) for b in np.linspace(0, 1, 7) if a + b < 1 + 1e-9])      # places on a triangle
    on = lambda a: np.einsum("kj,tjc->tkc", B, a[T]).reshape(-1, 3)  # noqa: E731
    turn = lambda q: np.arctan2(q[:, 0], AXIS - q[:, 2])             # noqa: E731
    cell = np.floor((turn(on(V)) + np.pi) / (2 * np.pi) * 720).astype(int) % 720
    way = np.where(of("buckle"), 0, turn(V))
    out, moves = np.c_[np.sin(way), 0 * way, -np.cos(way)], (ours | of("buckle"))[:, None]
    for kind, (P, n) in G["shapes"].items():
        total, first = np.zeros(720), None
        for _ in range(rounds):
            Q, N = on(P), unit(on(n))
            high = cast(Q - N * 1.5, N, P, face, 4.0) - 1.5          # of the belt over each place on the coat
            need = np.zeros(720)
            np.maximum.at(need, cell, np.where(high < 2.4, np.clip(ROOM - high, 0, 1.0), 0))
            first = need.max() if first is None else first
            more = gaussian_filter1d(maximum_filter1d(need, 41, mode="wrap"), 7, mode="wrap")
            total += more
            P += np.interp(way, (np.arange(722) - 0.5) / 720 * 2 * np.pi - np.pi, np.r_[more[-1], more, more[0]])[:, None] * out * moves
        print("  belt on %s: the coat came up to %.2f cm through it; let out by %.2f to %.2f cm" % (kind, max(first - ROOM, 0), total.min(), total.max()))
