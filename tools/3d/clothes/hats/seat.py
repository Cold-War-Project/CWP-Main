"""How a hat follows the head: where it sits, which bones carry it, and what its blend shapes have to do.

    python3 seat.py [hat ...]               solves anew and writes seats.json (about a minute for each hat, after the heads of heads.py)
    python3 seat.py --without-own-hair      the same where the mod's own haircuts are missing; without that word it stops there

A hat must stay one stiff piece, so all its points share one set of weights; only the two bones at the sides of the skull take more
of the side they stand on, evenly from left to right, which makes the hat a wider size on a wider head and bends nothing. Vanilla's
bowler hangs on forehead_main alone; that bone turns by up to 24 degrees with the slope of the forehead, and the hat with it. Ours get
only a small share of it. A blend shape may only move the hat as a whole.

The amounts are found by trying some four hundred and fifty heads at once: skin that cuts through the hat costs most, then hair under it that
comes through (the styles the game gives together with a low hat), then a hat too low over the eyes or off the brow, a tilt, a bend.
"""
import json
import sys
import time

import numba as nb
import numpy as np
from scipy.spatial import cKDTree

import build
from hatview import accessories, chosen, find, first, read_mesh
from heads import Heads

STEP = 0.25
LO, HI = np.array([-13.0, 42.0, -14.5]), np.array([13.0, 68.0, 14.5])
SHAPES = ("head_bs_old_forehead_01", "head_bs_old_forehead_02", "head_bs_old_forehead_03", "head_bs_old_1", "head_bs_fat_head", "head_bs_gaunt_head", "head_bs_forehead_brow_forward_max")
# what a low hat leaves of the styles that lie close: vanilla's, and the mod's own
HAIR = ("male_hair_european_05", "male_hair_european_04", "male_hair_european_10", "cwp_male_hair_side_part_ivy_01", "cwp_male_hair_side_part_medium_01",
        "cwp_male_hair_swept_back_peak_01", "cwp_male_hair_wavy_short_01")


@nb.njit(parallel=True, cache=True, fastmath=True)
def look_up(G, lo, step, Q):
    """Values of a grid G (x, y, z) at the points Q (heads, points, 3); beyond it the last cell goes on straight."""
    h, m = Q.shape[:2]
    out = np.empty((h, m))
    nx, ny, nz = G.shape
    for a in nb.prange(h):
        for b in range(m):
            x, y, z = (Q[a, b, 0] - lo[0]) / step, (Q[a, b, 1] - lo[1]) / step, (Q[a, b, 2] - lo[2]) / step
            i, j, k = min(max(int(np.floor(x)), 0), nx - 2), min(max(int(np.floor(y)), 0), ny - 2), min(max(int(np.floor(z)), 0), nz - 2)
            u, v, w = x - i, y - j, z - k
            s = 0.0
            for di in (0, 1):
                for dj in (0, 1):
                    for dk in (0, 1):
                        s += G[i + di, j + dj, k + dk] * (u if di else 1 - u) * (v if dj else 1 - v) * (w if dk else 1 - w)
            out[a, b] = s
    return out


@nb.njit(parallel=True, cache=True, fastmath=True)
def _undone(P, B, w, side):
    """Points P (heads, points, 3) before the bones B (heads, 4, 3, 4: skull, its left and right side, one more) moved them with the shares w."""
    h, n = P.shape[:2]
    out = np.empty_like(P)
    for a in nb.prange(h):
        M = np.empty((3, 4))
        for b in range(n):
            p0, p1, p2 = P[a, b]
            x = p0
            for _ in range(3):                                       # the sides' share depends on the place itself
                l = min(max(0.5 + x / (2 * side), 0.0), 1.0)
                for i in range(3):
                    for j in range(4):
                        M[i, j] = w[0] * B[a, 0, i, j] + w[1] * (l * B[a, 1, i, j] + (1 - l) * B[a, 2, i, j]) + w[2] * B[a, 3, i, j]
                c00, c01, c02 = M[1, 1] * M[2, 2] - M[1, 2] * M[2, 1], M[1, 2] * M[2, 0] - M[1, 0] * M[2, 2], M[1, 0] * M[2, 1] - M[1, 1] * M[2, 0]
                k = 1 / (M[0, 0] * c00 + M[0, 1] * c01 + M[0, 2] * c02)
                q0, q1, q2 = p0 - M[0, 3], p1 - M[1, 3], p2 - M[2, 3]
                x = k * (c00 * q0 + (M[0, 2] * M[2, 1] - M[0, 1] * M[2, 2]) * q1 + (M[0, 1] * M[1, 2] - M[0, 2] * M[1, 1]) * q2)
                y = k * (c01 * q0 + (M[0, 0] * M[2, 2] - M[0, 2] * M[2, 0]) * q1 + (M[0, 2] * M[1, 0] - M[0, 0] * M[1, 2]) * q2)
                z = k * (c02 * q0 + (M[0, 1] * M[2, 0] - M[0, 0] * M[2, 1]) * q1 + (M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]) * q2)
            out[a, b, 0], out[a, b, 1], out[a, b, 2] = x, y, z
    return out


class Shell:
    """The room inside a hat on the plain head: how far a place is from its outside (+ under it, or in the free air under the brim)."""

    def __init__(self, crown, seat, under=None):
        """crown: a fine piece, its outside from the lower edge (first row) up to the middle of the top; under: the brim's lower side."""
        self.seat = seat
        P, n = crown.P[:, :-1], crown.n[:, :-1]
        t = np.arctan2(P[0, :, 0], -P[0, :, 2]) % (2 * np.pi)
        o = np.argsort(t)
        self.t, self.r, self.foot = t[o], np.hypot(P[0, :, 0], P[0, :, 2])[o], P[0, :, 1][o]
        self.P, self.n = P.reshape(-1, 3), n.reshape(-1, 3)
        self.tree = cKDTree(self.P)
        self.under = None if under is None else (np.hypot(under.P[:, :-1, 0], under.P[:, :-1, 2])[:, o], under.P[:, :-1, 1][:, o])

    def room(self, p):
        """p: places on the plain head."""
        q = build.lifted(p, self.seat)
        t, r = np.arctan2(q[..., 0], -q[..., 2]) % (2 * np.pi), np.hypot(q[..., 0], q[..., 2])
        at = lambda a: np.interp(t, self.t, a, period=2 * np.pi)
        up = q[..., 1] - at(self.foot)
        d, i = self.tree.query(q, workers=4)
        inside = np.where(up > 0, np.where(((q - self.P[i]) * self.n[i]).sum(-1) > 0, -d, d), at(self.r) - r)
        below = -up
        if self.under is not None:                                   # under the brim as far as it reaches
            ur, uy = self.under
            k = np.searchsorted(self.t, t) % len(self.t)
            f = np.clip((r - ur[0][k]) / np.maximum(ur[-1][k] - ur[0][k], 1e-3), 0, 1) * (len(ur) - 1)
            below = uy[np.round(f).astype(int), k] - q[..., 1]
        return build.S * np.maximum(inside, below)

    def grid(self):
        n = np.round((HI - LO) / STEP).astype(int) + 1
        g = np.stack(np.meshgrid(*[LO[i] + STEP * np.arange(n[i]) for i in range(3)], indexing="ij"), -1)
        return self.room(g).astype(np.float32)


def borne(h, p, ix, w, bones):
    """Points of a mesh that hangs on the head's bones, on every head (moved back like the skin)."""
    at = [h.bones.index(b.split(":")[-1]) if b.split(":")[-1] in h.bones else -1 for b in bones]
    out = np.zeros((len(h.names), len(p), 3))
    q = np.c_[p, np.ones(len(p))]
    for k in range(4):
        for b in np.unique(ix[:, k][ix[:, k] >= 0]):
            m = ix[:, k] == b
            A = h.bone[:, at[b]] if at[b] >= 0 else np.broadcast_to(np.eye(4), (len(h.names), 4, 4))
            out[:, m] += np.einsum("hij,nj->hni", A[:, :3], q[m]) * w[m, k][None, :, None]
    return out


def hair(h, shell, tags=("cap1",), n=300, low=0.0):
    """Points of the common haircuts that lie inside the hat or near its edge, on every head."""
    out = []
    for name in (n for n in HAIR if n in accessories()):             # main() has told which are missing
        folder, tree, ent = find(chosen(name, set(tags)))
        px = next(p for p in tree if p[0] == "pdxmesh" and first(p[1], "name") == first(ent, "pdxmesh"))[1]
        for m in read_mesh(str(folder / first(px, "file"))):
            up = build.lifted(m.p, shell.seat)[:, 1]
            k = np.nonzero(up > low + 0.3)[0]
            room = shell.room(m.p[k])
            k = k[(room > -0.35) & (room < 1.6)]                     # what comes through on the plain head already is not the fit's business
            k = k[np.random.default_rng(1).permutation(len(k))[:n]]
            w = np.where(m.ix[k] < 0, 0, m.w[k])
            out.append(borne(h, m.p[k], m.ix[k], w / w.sum(1, keepdims=True), m.bones))
    return np.concatenate(out, 1)


def solve(res, w, K, V, scale, weight, lam=0.3, cap=200.0, rounds=25, least=0.0):
    """Gauss-Newton for weights w (not negative, together 1) and amounts K (shapes, up/back/tilt); res(w, U) gives the faults of every head
    for its own U = V K. A fault counts up to `cap`: a head that cannot be helped does not spoil the rest. least: smallest weights."""
    n, (a, m) = len(w), K.shape
    scale = np.asarray(scale, float)
    keep = np.r_[np.zeros(n), np.full(a * m, lam)]
    full = lambda w, K: np.r_[w, (K / scale).ravel()]
    cost = lambda r, x: (weight * np.minimum(r ** 2, cap).sum(1)).sum() + (keep * x ** 2).sum()
    r = res(w, V @ K)
    c, mu = cost(r, full(w, K)), 1e-2
    for _ in range(rounds):
        U, h = V @ K, np.sqrt(weight[:, None] * (r ** 2 < cap))
        Jw = [(res(w + e, U) - r) / 0.02 for e in np.eye(n) * 0.02]
        Ju = np.stack([(res(w, U + e * scale) - r) / 0.3 for e in np.eye(m) * 0.3], -1)
        J = np.concatenate([np.stack(Jw, -1), (Ju[:, :, None, :] * V[:, None, :, None]).reshape(*r.shape, -1)], -1) * h[..., None]
        J, y = J.reshape(-1, n + a * m), (r * h).ravel()
        H, g, better = J.T @ J + np.diag(keep), J.T @ y + keep * full(w, K), False
        for _ in range(8):
            one = np.r_[np.ones(n), np.zeros(a * m)][:, None]
            x = np.linalg.solve(np.block([[H + mu * np.diag(np.diag(H) + 1e-6), one], [one.T, np.zeros((1, 1))]]), np.r_[-g, 0.0])[:-1]
            w1 = np.maximum(w + x[:n], least)
            free = w1 > least
            w1, K1 = np.where(free, w1 * (1 - w1[~free].sum()) / w1[free].sum(), w1), K + x[n:].reshape(a, m) * scale
            r1 = res(w1, V @ K1)
            c1 = cost(r1, full(w1, K1))
            if c1 < c:
                better, mu = True, max(mu / 5, 1e-6)
                break
            mu *= 6
        if not better:
            break
        gain, w, K, r, c = c - c1, w1, K1, r1, c1
        if gain < 2e-4 * c:
            break
    return w, K, c


def sides(x):
    """Share of the left and of the right bone in a point at x."""
    left = np.clip(0.5 + np.asarray(x, float) / (2 * build.SIDE), 0, 1)
    return left, 1 - left


class Fit:
    """One hat on all the heads."""

    def __init__(self, heads, shell, brow, thick=0.26, band=0.34, fourth="forehead_main", more_hair=True, margin=0.12):
        """thick, band: of the felt and of the leather in it. Skin may press into the leather; seen is only what comes through the felt.
        margin: how near it may come to the outside, for the mesh has fewer points than the shape and cuts its curves short."""
        self.margin = margin
        self.h, self.shell, self.fourth = heads, shell, fourth
        self.bone = heads.bone[:, [heads.bones.index("bn_h_" + b) for b in ("skull", "skull_l_side", "skull_r_side", fourth)]]
        rest = heads.rest
        near = (rest[:, 1] > 45.5) & (rest[:, 2] < 12)
        room = shell.room(rest)
        self.skin = np.nonzero(near & (room < 2.6))[0]
        self.hair = hair(heads, shell) if more_hair else np.zeros((len(heads.names), 0, 3))
        self.G, self.band = shell.grid(), (thick + band) * build.S
        s = heads.rest[self.skin]
        self.front = np.nonzero((np.abs(s[:, 0]) < 5.5) & (s[:, 2] < -6.5) & (build.lifted(s, shell.seat)[:, 1] > 0.0))[0]
        self.brow = np.asarray(brow, float)                          # the middle of the hat's lower edge in front, on the plain head
        t = np.linspace(0, 2 * np.pi, 13)[:-1]
        at = lambda r, y: np.stack([r * np.sin(t), np.full(12, y), -r * np.cos(t) * 1.15], -1)
        self.probe = build.seated(np.concatenate([at(13.0, 0.3), at(8.0, 9.0)]), shell.seat)
        self.weight = np.where(heads.kind == 2, 1.0, 0.35)

    def place(self, w, P):
        """Where points (n, 3) of the hat, or a set for every head, go: w = shares of skull, both sides together, the fourth bone."""
        P = np.broadcast_to(P, (len(self.bone),) + P.shape[-2:])
        l, r = sides(P[..., 0])
        W = np.stack([np.full(l.shape, w[0]), w[1] * l, w[1] * r, np.full(l.shape, w[2])], -1)
        Q = np.concatenate([P, np.ones(P.shape[:2] + (1,))], -1)
        return np.einsum("hnb,hbij,hnj->hni", W, self.bone[:, :, :3], Q)

    def undone(self, w, P):
        """The way back: where points of every head lie as the hat sees them on the plain head."""
        return _undone(np.ascontiguousarray(P), np.ascontiguousarray(self.bone[:, :, :3]), np.asarray(w, float), build.SIDE)

    def shifted(self, U, P, back=False):
        """The blend shapes' own movement, for every head."""
        c = np.array([0, self.shell.seat[0], self.shell.seat[1]])
        co, si = np.cos(np.radians(U[:, 2])), np.sin(np.radians(U[:, 2]))
        if back:
            d = P - c - np.stack([0 * U[:, 0], U[:, 0], U[:, 1]], -1)[:, None]
            return np.stack([d[..., 0], d[..., 1] * co[:, None] - d[..., 2] * si[:, None], d[..., 1] * si[:, None] + d[..., 2] * co[:, None]], -1) + c
        d = np.broadcast_to(P, (len(U),) + P.shape[-2:]) - c
        return np.stack([d[..., 0], d[..., 1] * co[:, None] + d[..., 2] * si[:, None] + U[:, :1], -d[..., 1] * si[:, None] + d[..., 2] * co[:, None] + U[:, 1:2]], -1) + c

    def look(self, w, U):
        skin = self.over(self.G, w, U, self.h.p[:, self.skin])
        hair = self.over(self.G, w, U, self.hair) if self.hair.shape[1] else np.ones((len(U), 1))
        X = self.place(w, self.shifted(U, np.vstack([self.probe, self.brow])))
        a, b = X[:, :-1] - X[:, :-1].mean(1, keepdims=True), self.probe - self.probe.mean(0)
        u, _, vt = np.linalg.svd(np.einsum("hni,nj->hij", a, b))
        R = self.turn(u, vt)                                         # the nearest stiff movement, and what is left over
        left = a - np.einsum("hij,nj->hni", R, b)
        left[..., 0] -= (left[..., 0] * b[:, 0]).sum(1, keepdims=True) / (b[:, 0] ** 2).sum() * b[:, 0]      # a wider size is no bend
        tilt = np.degrees(np.arctan2(R[:, 1, 2], R[:, 2, 2]))        # + front down
        return skin, hair, X[:, -1] - self.brow - (self.h.eye - self.h.eye[0]), tilt, np.sqrt((left ** 2).sum(-1).max(1))

    @staticmethod
    def turn(u, vt):
        d = np.ones((len(u), 3))
        d[:, 2] = np.linalg.det(u @ vt)
        return (u * d[:, None]) @ vt

    def over(self, G, w, U, P):
        return look_up(G, LO, STEP, np.ascontiguousarray(self.shifted(U, self.undone(w, P), True)))

    def res(self, w, U):
        skin, hair, off, tilt, bend = self.look(w, U)
        cut, through, near = np.minimum(skin - self.margin, 0), np.minimum(hair - 0.03, 0), skin[:, self.front].min(1) - self.band
        return np.stack([np.sqrt((cut ** 2).sum(1)) / 0.10, np.sqrt((through ** 2).sum(1)) / 0.2, np.maximum(near - 0.15, 0) / 0.40,
                         np.where(off[:, 1] < 0, off[:, 1] / 0.45, off[:, 1] / 0.9), tilt / 3.5, bend / 0.18], 1)

    def solve(self, shapes=SHAPES, sides=0.0):
        """The first row of K is what all heads want: it becomes part of the seat."""
        V = np.stack([np.ones(len(self.weight))] + [self.h.value[:, self.h.attr.index(a)] for a in shapes], -1)
        w0 = np.maximum([0.5, 0.45, 0.05], [0.0, sides, 0.0])
        w, K, c = solve(self.res, w0 / w0.sum(), np.zeros((V.shape[1], 3)), V, (0.1, 0.1, 1.0), self.weight, least=np.array([0.0, sides, 0.0]))
        self.w, self.K, self.V, self.cost, self.shapes = w, K, V, c, shapes
        return self

    def report(self, w=None, U=None):
        w, U = self.w if w is None else w, self.V @ self.K if U is None else U
        skin, hair, off, tilt, bend = self.look(w, U)
        for name, m in (("sliders", self.h.kind == 0), ("people", self.h.kind == 2)):
            q = lambda a, *p: " ".join("%.2f" % x for x in np.percentile(a[m], p))
            print("  %-8s skin cut most %.2f, in %2.0f%% over 1 mm | hair through 50/95/100%%: %s | brow gap 5/50/95/100%%: %s | over the eye 0/5/95/100%%: %s | tilt 5/95/100: %s | bend 95/100: %s"
                  % (name, max(0, -skin[m].min()), 100 * (skin[m].min(1) < -0.1).mean(), q(np.maximum(-hair.min(1), 0), 50, 95, 100),
                     q(skin[:, self.front].min(1) - self.band, 5, 50, 95, 100), q(off[:, 1], 0, 5, 95, 100), q(np.abs(tilt), 5, 95, 100), q(bend, 95, 100)))
        return skin, hair, off, tilt, bend


# the songkok has no brim to hide a strong brow that comes forward: it goes with it
OWN = {"songkok": ("head_bs_forehead_brow_forward_max",)}


def fitted(name, heads, fourth="head_mid", shapes=None, sides=0.5):
    """Settles one hat; build.WISH holds where it should sit by its looks, and the solver stays near that. sides: least share of the two
    side bones. Left alone the solver takes about 0.3, and then hair shows above the ears of the widest heads."""
    wish, shapes = build.WISH[name], OWN.get(name, ()) if shapes is None else shapes
    if name in build.BLOCKED:
        H = build.BLOCKED[name]["shape"]
        q = {p.name: p for p in build.blocked.pieces(H)}
        crown, under, walls = q["crown"], q["under"], dict(thick=H.thick)
    elif name == "songkok":
        crown, under = build.songkok.shell()
        walls = dict(thick=build.songkok.THICK, band=0.10, margin=0.24)      # no brim hides what comes near its edge
    else:                                                            # fur on a padded crown: the lining is what touches the head
        crown, under = build.ushanka.shell()
        walls = dict(thick=0.5, band=0.95)
    shell = Shell(crown, wish, under)
    f = Fit(heads, shell, build.seated(crown.P[0, 0], wish), fourth=fourth, **walls).solve(shapes, 0.0 if name == "ushanka" else sides)      # under thick fur no hair shows
    r = lambda a: np.round(np.asarray(a, float), 3).tolist()
    side = round(float(f.w[1]), 3)
    carry = {"skull": round(1 - side - round(float(f.w[2]), 3), 3), "sides": side, fourth: round(float(f.w[2]), 3)}
    return f, {"seat": r(np.array(wish) + f.K[0]), "carry": carry, "shapes": dict(zip(shapes, r(f.K[1:])))}


def main(args):
    missing = [n for n in HAIR if n not in accessories()]
    if missing:
        print("Not found: %s. The hats would sit a little differently than in seats.json. CWP_MORE can name other checkouts of the mod that have them." % ", ".join(missing))
        if "--without-own-hair" not in args:
            sys.exit(1)
    args = [a for a in args if a != "--without-own-hair"]
    store = json.loads(build.SEATS.read_text()) if build.SEATS.exists() else {}
    heads = Heads("train")
    for name in args or build.WISH:
        t = time.time()
        f, seat = fitted(name, heads)
        store[name] = seat
        build.SEATS.write_text(json.dumps(store, indent=1) + "\n", newline="\n")
        print("%s: foot %.2f high, middle at %.2f, tilt %.1f; %s (%.0f s)" % (name, *seat["seat"], ", ".join("%s %.2f" % x for x in seat["carry"].items()), time.time() - t))
        f.report()


if __name__ == "__main__":
    main(sys.argv[1:])
