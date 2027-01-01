"""The padded suit's mesh, with lapels that run straight to the button on a wide chest too, and without the triangles that sewing in the
sleeves leaves without an area."""
from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

from form import BREAK_Y
from occlusion import cast
from own import last, like
from stand import step

# the armholes sit further out than on the other suits, the skin behind the armpit where it always is: what goes with the arm there reaches inwards
like(globals(), PIT=((-0.7, -0.6, 0), (3.8, 4.4, 3.4)))
_build, _seated, _tie_back, _settle, _elbows, _join, _weights = build, seated, tie_back, settle, elbows, join, weights
# The lapel's roll on a wide chest: by this share it goes along where the chest pushes it further out than the neck does; over so many cm below
# the gorge that begins. Up to so many cm above the break it is as the common file has it, and from there on it takes so many to get straight.
ROLL = 0.33, 9.0, (1.5, 10.0)
# On a stout neck the collar's roll goes along in one even bow, and so many columns outside it with it. It stays so many cm outside the shirt's collar:
# where the two only touched, the line between them was ragged.
STOUT, BOW, CLEAR_OF = ("fat",), 14, 0.16
# How far outside the band in the shirt's collar the jacket's collar stays on a build: its inner side, the cloth sewn to it (few and long triangles), its
# roll. On the others the inner side stays close: further off, one looked in between the two collars at bare skin.
OFF_BAND, CLOSE = dict(fat=(0.53, 1.25, 0.62), infant=(0.34, 0, 0)), (0.20, 0, 0)

# By this share the left front lies closer to the right one beside the lower button on the other builds than on the plain one.
CLOSER = 0.45
# The seam at the trousers' seat, always under the jacket, runs further in: with the legs apart it came out through the back. Height, how far.
SEAT = 84.5, 1.4
# The lower button: so many cm above its middle it hangs on the cloth, and so much further out than it was sewn.
HANGS = 0.3, 0.10
# In front of the armpit the skin belongs to the chest alone. The cloth there goes with the chest too, or a heavy chest comes out of the jacket when
# the arm moves. The middle of the place, its reach. Not the sleeve: with an arm raised to the hat the skin under it came out then.
PEC = (16.4, 125.5, -8.6), (2.4, 4.5, 3.2)
_pull = pull
# The armhole's front corner goes more with the sleeve than with the front. Half and half, as elsewhere along the seam, it hung down as a point with a dark
# nook behind it when the arm was raised. The front beside it goes along, less and less over a few centimetres: when it stayed behind with the chest, a stout
# man with his hand on the hip had a sharp notch below the armpit. And the sleeve stays behind as much in a narrow strip beside the seam: it went wholly with
# the arm from the first centimetre on, and the tuck in between stood open, a dark pit. Not further out, or the skin of a raised arm comes out. The middle
# of the place, its reach along the seam, the sleeve's share there, the reach on the front, the reach on the sleeve (sideways, up and down, to the back).
CORNER, HOLES = ((17.8, 125.5, -7.5), 7.0, 0.66, 2.2, (0.9, 6.0, 3.0)), {}


def pull(q, s, on_arm):
    """The arm's share as in the common file, none of it on the jacket in front of the armpit."""
    at, reach = PEC
    return _pull(q, s, on_arm) * (1 - np.exp(-(((q - np.multiply(at, [s, 1, 1])) / reach) ** 2).sum(1)) * ~on_arm)


# On these builds the cloth round the armpit stands further off: with both arms before the body the upper arm came out beside the seam on the one,
# and the chest under the arm on the other. How far, the middle of the place, its reach, which way.
MORE = dict(infant=(0.9, (21.0, 130.0, -7.5), (3.5, 5.0, 4.5), (-0.6, 0, -0.8)), fat=(1.6, (18.2, 118.5, -4.5), (3.2, 6.0, 4.5), (0.95, 0, 0.3)))


def straight(G, pieces):
    """The common file carries the lapel's roll as far out as the chest under it goes, but the shirt's collar holds it back above: on a stout
    build there was a step of two centimetres in between, and half the shirt's front lay bare. Here the roll keeps the run that it has on the
    plain build, wider as a whole, and the outer edge stays on the chest: the lapel gets wider with the man."""
    names, share, over, (low, soon) = np.array(G["names"])[G["piece"]], *ROLL
    for i, p in enumerate(pieces):
        if not p.name.startswith("lapel"):
            continue
        m = np.where(G["piece"] == i)[0]
        r, c = G["rc"][m].T
        rows = np.array([a for a in np.unique(r) if (c[r == a] == p.c0).any()])
        edge = np.array([m[(r == a) & (c == p.c0)][0] for a in rows])      # the roll, row by row
        x, y = G["stand"][edge, 0] * p.side, G["stand"][edge, 1]
        inner = 1 - step((c - p.c0) / 52)                                    # all of it on the roll, nothing on the outer edge
        base = G["tri"][np.isin(names[G["tri"][:, 0]], ("front" + p.name[-2:],))]
        for s, (P, _) in G["shapes"].items():
            way = (P[edge, 0] - G["p"][edge, 0]) * p.side
            wide = way[-1] / x[-1] * x
            rest = np.convolve(np.pad(way - wide, 2, mode="edge"), (0.1, 0.2, 0.4, 0.2, 0.1), "valid")
            want = np.where(y < BREAK_Y + low, way, wide + share * rest * step((y[-1] - y) / over))
            free = (y > BREAK_Y + low) & (y < BREAK_Y + low + soon)
            want[free] = np.interp(y[free], y[~free], want[~free])
            for _ in range(2):
                want[free] = np.convolve(np.pad(want, 1, mode="edge"), (0.25, 0.5, 0.25), "valid")[free]
            move = np.interp(r, rows, want - way) * inner * p.side
            deep = lambda q: cast(q - [0, 0, 6.0], np.tile([0, 0, 1.0], (len(q), 1)), P, base, 14.0)
            was, now = deep(P[m]), deep(P[m] + move[:, None] * [1, 0, 0])
            P[m, 0] += move
            P[m, 2] += np.where((was < 13.9) & (now < 13.9), now - was, 0)      # as far before the chest as it lay


def even_edge(G):
    """A stout build drew the free edge of the left front inwards just below the roll's end and no longer at the next point: two corners between the
    buttons. There it runs on evenly. Further down it stood a centimetre off the right front, and its shadow and the lower button's were one dark
    smudge: on every build it lies CLOSER there than on the plain one. The cloth beside the edge, the facing behind it and the button on it go along."""
    names, q = np.array(G["names"])[G["piece"]], G["stand"]
    edge = np.where((names == "front_l") & (G["rc"][:, 1] == 0) & (q[:, 1] < BREAK_Y + 1) & (q[:, 1] > BREAK_Y - 24))[0]
    edge = edge[np.argsort(q[edge, 1])]
    y, hole, right = q[edge, 1], names == "button_0", G["tri"][names[G["tri"][:, 0]] == "front_r"]
    at = np.where(hole[:, None], q[hole].mean(0), q)                     # the button as one
    near = np.isin(names, ("front_l", "facing_l", "button_0")) * (1 - step((at[:, 0] - np.interp(at[:, 1], y, q[edge, 0])) / 7))
    off = lambda P: cast(P[edge] + [0.6, 0, -4], np.tile([0, 0, 1.0], (len(edge), 1)), P, right, 12.0) - 4      # 8 where the fronts have parted
    run, want = y > BREAK_Y - 8, off(G["p"])
    both, want = want < 7.9, want * (1 - CLOSER * step((BREAK_Y - 1 - y) / 4))
    for s, (P, _) in G["shapes"].items():
        way = (P[edge, 0] - G["p"][edge, 0])[run]
        P[:, 0] += near * np.interp(at[:, 1], y[run], np.interp(y[run], y[run][[0, -1]], way[[0, -1]]) - way, left=0, right=0)
        now = off(P)
        P[:, 2] += near * np.interp(at[:, 1], y, np.where(both & (now < 7.9), np.clip(now - want, 0, 1), 0))


def seated(G, pieces):
    """The body shapes once more, the lapels straightened first: what lies on them or in them follows in the common file. Round a stout neck the two
    collars lie so close that the jacket's came out on the inside of the shirt's, a black speck beside the throat: it keeps its distance."""
    names = np.array(G["names"])[G["piece"]]
    for s, (far, at, reach, way) in MORE.items():
        for side in (1, -1):
            near = np.exp(-(((G["stand"] - np.multiply(at, [side, 1, 1])) / reach) ** 2).sum(1)) * np.isin(names, ("front_l", "front_r", "back", "sleeve_l", "sleeve_r"))
            G["shapes"][s][0][:] += far * near[:, None] * np.multiply(way, [side, 1, 1])
    even_edge(G)
    straight(G, pieces)
    _seated(G, pieces)
    i = [p.name for p in pieces].index("collar")
    m, (x, y, _), past = np.where(G["piece"] == i)[0], G["stand"].T, G["rc"][:, 1] - pieces[i].c0
    near = np.isin(names, ("front_l", "front_r", "back", "lining")) & (y > 143) & (np.abs(x) < 11)
    zone = np.where(names == "collar", np.where(past < 0, 0, np.where(past < 10, 2, 3)), np.where(near, 1, 3))
    wall = np.where(zone < 3)[0]
    lines = [m[G["rc"][m, 1] == c] for c in np.unique(G["rc"][m, 1])]
    lines = [a[np.argsort(G["rc"][a, 0])] for a in lines]
    tri, key, rims = G["tri"], seams(G), []
    band, fold = tri[names[tri[:, 0]] == "stand"], tri[np.char.startswith(names.astype(str), "shirt_collar")[tri[:, 0]]]
    for k, under in (("lapel_l", ("front_l",)), ("lapel_r", ("front_r",)), ("collar", ("front_l", "front_r", "back"))):
        a = np.where(names == k)[0]
        c = np.unique(G["rc"][a, 1])
        rim, edge = (a[G["rc"][a, 1] == c[j]] for j in (-1, -3))
        edge = edge[np.abs(G["rc"][edge, 0][None] - G["rc"][rim, 0][:, None]).argmin(1)]
        rims.append((rim, edge, tri[np.isin(names[tri[:, 0]], under)]))
    for s, (P, _) in G["shapes"].items():
        for a in lines if s in STOUT else ():                        # from the nape to the gorge the roll goes along in one even bow; the outer edge stays on the jacket
            d = P[a] - G["p"][a]
            soft = d.copy()
            for _ in range(3):
                soft[2:-2] = (soft[1:-3] + 2 * soft[2:-2] + soft[3:-1]) / 4
            P[a] += (soft - d) * (1 - step((G["rc"][a[0], 1] - pieces[i].c0) / BOW))
        way = unit((P[wall] - [0, 0, -3.5]) * [1, 0, 1])
        out = 8 - cast(P[wall] - 8 * way, way, P, band, 14.0)        # so far outside the band; where there is none, far below 0
        least = np.array(OFF_BAND.get(s, CLOSE))[zone[wall]]
        push = np.zeros(len(P))
        push[wall] = np.where(out > -2, np.clip(least - out, 0, 0.8), 0)
        if s in STOUT:
            out = cast(P[wall] + 8 * way, -way, P, fold, 14.0) - 8
            push[wall] = np.maximum(push[wall], np.where((zone[wall] == 2) & (np.abs(out) < 1.5), np.clip(CLEAR_OF - out, 0, 0.5), 0))
        for a in lines:                                              # its neighbours along the roll go with a point, or the roll gets bumps
            for _ in range(4):
                push[a] = np.maximum(push[a], np.convolve(np.pad(push[a], 1, mode="edge"), (0.25, 0.5, 0.25), "valid")) * (zone[a] < 3)
        P[wall] += way * push[wall, None]
        for rim, edge, jacket in rims:                               # their turned edges end in the jacket on every build (pieces.py)
            n = vertex_normals(P, tri, key)[edge]
            high = cast(P[rim] + n, -n, P, jacket, 4.0) - 1
            P[rim] -= n * np.where(high < 1.6, np.clip(high + 0.15, 0, None), 0)[:, None]


def join(parts, pieces, reach=0.30):
    """The common one for front and back; a sleeve is sewn to them at its armhole alone, which is the first row of its grid. The common file sews whatever
    comes so near: the full left sleeve hung so close to the side that one of its points was sewn to the side seam, six centimetres below the armpit, and
    with the arm away from the body the side was drawn out into a beak."""
    body, sleeves = ([(d, p) for d, p in zip(parts, pieces) if p.name.startswith(k)] for k in (("front", "back"), "sleeve"))
    _join(*zip(*body), reach)
    P = np.concatenate([d["P"] for d, _ in body])
    for d, p in sleeves:
        top = d["rc"][:, 0] == 0
        far, at = cKDTree(P).query(d["P"][top])
        assert far.max() < reach, "%s: %.2f cm between its armhole and the jacket's" % (p.name, far.max())
        hole = P[np.unique(at)]
        far, at = cKDTree(hole).query(d["P"])
        near = top | (far < reach)                                   # what lies right beside one of these points falls together with it
        d["P"][near] = hole[at[near]]
    return parts


def weights(q, p):
    """As in the common file, but round an armhole's front corner the front has some of the sleeve's and the sleeve some of the front's, and along the whole
    armhole both sides of the seam have the same: see CORNER."""
    W = _weights(q, p)
    at, reach, most, beside, within = CORNER
    far = {s: np.linalg.norm(q - np.multiply(at, [s, 1, 1]), axis=1) for s in (1, -1)}
    some = lambda name, s, m: _weights(q[m], SimpleNamespace(name=name, side=s))
    if not p.name.startswith(("sleeve", "cuff", "trousers")):
        for s in (1, -1):
            k = most * np.exp(-(far[s] / beside) ** 2)[:, None]
            m = k[:, 0] > 1e-3
            W[m] = (1 - k[m]) * W[m] + k[m] * some("sleeve", s, m)
    elif p.name.startswith("sleeve"):
        k = (1 - most) * np.exp(-(((q - np.multiply(at, [p.side, 1, 1])) / within) ** 2).sum(1))[:, None]
        m = k[:, 0] > 1e-3
        W[m] = (1 - k[m]) * W[m] + k[m] * some("front", p.side, m)
    if p.name.startswith(("front", "back", "sleeve")):
        for s, hole in HOLES.items():
            m = cKDTree(hole).query(q)[0] < 2e-3
            k = 0.5 + (most - 0.5) * np.exp(-(far[s][m] / reach) ** 2)[:, None]
            W[m] = (1 - k) * some("front", s, m) + k * some("sleeve", s, m)
    return W


def settle(parts, pieces, **how):
    """The common one, but the lower corner of each front keeps its place. There all rows of the grid meet in one point, and with nothing to hold
    them the pass pushed them out over the hem: a tooth of half a centimetre. Then the seat."""
    was = [d["P"].copy() for d in parts]
    _settle(parts, pieces, **how)
    for d, p, P in zip(parts, pieces, was):
        if p.name.startswith(("front", "facing")):
            m = np.linalg.norm(P - cloth(p)[0][0, 0], axis=1) < 0.6
            d["P"][m] = P[m]
        elif p.name.startswith("trousers"):
            x, y, z = d["P"].T
            z -= SEAT[1] * np.exp(-(x / 2.5) ** 2 - ((y - SEAT[0]) / 4.0) ** 2) * (z > 3)
        elif p.name.startswith("sleeve"):
            HOLES[p.side] = d["P"][d["rc"][:, 0] == 0]
            # in the tuck beside the seam the normal of a point showed away from its own triangles: the light turned over between it and the next one
            flat = vertex_normals(d["P"], d["tri"], np.arange(len(d["P"])))
            odd = (flat * d["N"]).sum(1) < 0
            d["N"][odd] = flat[odd]
            print("%s: %d normals turned to their triangles" % (p.name, odd.sum()))
    return parts


def elbows(G, pieces):
    """After the common step: the lower button stays stiff, but goes with the front's cloth a little above its middle. By the common file's weights it
    sank in by half where a stout man bends forward, and with the cloth's own weights from its top down a raised thigh pressed it to an oval."""
    _elbows(G, pieces)
    part, (up, out) = np.array(G["names"])[G["piece"]], HANGS
    m = np.where(part == "button_1")[0]
    q = G["stand"][m]
    t, b, _ = onto(q.mean(0, keepdims=True) + [0, up, 0], G["stand"], G["tri"][part[G["tri"][:, 0]] == "front_r"])
    G["ix"][m], G["w"][m], G["W"][m] = four((G["W"][t] * b[..., None]).sum(1))
    M = matrices(**FLEX)
    B = np.linalg.inv(blend(G["W"][m], M))
    G["p"][m] = np.einsum("vij,vj->vi", B[:, :3, :3], q - [0, 0, out]) + B[:, :3, 3]
    G["n"][m] = back(G["stand_n"][m], G["W"][m], M)


def tie_back(G):
    """The common file moves the tie back where it would come out through the fronts. So long a shirt goes with it: at the tip of the opening of
    a stout build it came through the tie's end."""
    part = np.array(G["names"])[G["piece"]].astype(str)
    blade, shirt = (np.where(part == n)[0] for n in ("tie_blade", "shirt_front"))
    was = {s: P[blade, 2].copy() for s, (P, _) in G["shapes"].items()}
    _tie_back(G)
    tri, key = G["tri"], seams(G)
    N0 = vertex_normals(G["p"], tri, key)
    for s, (P, _) in G["shapes"].items():
        o = blade[np.argsort(P[blade, 1])]
        moved = (P[blade, 2] - was[s])[np.argsort(P[blade, 1])]
        P[shirt, 2] += np.interp(P[shirt, 1], P[o, 1], moved) * (1 - step((np.abs(G["p"][shirt, 0]) - 5) / 3.5))
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))


def build(pieces, J, X):
    """The common mesh. Where a sleeve meets the jacket, some of its triangles have two corners on one spot, and two lay back to back, a fin on the sleeve:
    they go."""
    G = _build(pieces, J, X)
    a, b, c = np.moveaxis(G["seam"][G["tri"]], 1, 0)
    tri = G["tri"][(a != b) & (b != c) & (c != a)]
    _, same, times = np.unique(np.sort(G["seam"][tri], 1), axis=0, return_inverse=True, return_counts=True)
    fin = (times[same.ravel()] == 2) & np.char.startswith(np.array(G["names"]), "sleeve")[G["piece"][tri[:, 0]]]
    tri = tri[~fin]
    used = np.isin(np.arange(len(G["p"])), tri)
    new = np.cumsum(used) - 1
    print("%d triangles without an area left out, and %d points with them" % (len(G["tri"]) - len(tri), (~used).sum()))
    out = dict(G, tri=new[tri], shapes={s: (p[used], n[used]) for s, (p, n) in G["shapes"].items()}, made={k: v[used] for k, v in G["made"].items()})
    out.update({k: v[used] for k, v in G.items() if isinstance(v, np.ndarray) and len(v) == len(used) and k != "tri"})
    return out


last(globals())
