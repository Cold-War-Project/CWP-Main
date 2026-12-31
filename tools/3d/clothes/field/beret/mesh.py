"""The beret as a game mesh: the felt thinned out to triangles, the leather band, the badge, their places on the texture, their bones.
Step 2:  python3 mesh.py OUT_DIR

The felt is one round piece, so it lies on the texture as one round piece: s = cm from the middle along the felt, over the rim and
back in to the band; a = degrees round it (0 front, 90 the wearer's left). The band is a strip below it, the badge sits in a corner."""
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline, RectBivariateSpline
from scipy.optimize import nnls
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent), str(HERE.parent.parent.parent)]

import heads
import pdxdata
import thin
from body import WORK
from drape import RIM, TOP, direction
from export import tangents
from gameview import HEAD, inverse_bind
from occlusion import _cast, tree
from surface import unit

NAME = "cwp_male_beret_01"
FOLDER = "gfx/models/portraits/cwp_clothes/male_beret_01"
COLOURS = "black", "maroon", "green", "olive", "red"
STORE = str(Path(WORK).parent / "beret")
FELT = 3000                                                          # triangles of the felt
ROUND = 56                                                           # columns of the band
# the band across, from the inside under the edge up to where the felt comes out: cm outwards, cm up (1 = its height)
STRAP = np.array([(-0.17, 0.75), (-0.17, 0.12), (-0.06, -0.01), (0.09, 0.02), (0.17, 0.16), (0.18, 0.55), (0.15, 0.90), (0.06, 1.03), (-0.07, 0.98)])
ROWS = 0.0, 1.55, 2.6, 3.35, 5.0, 6.35, 7.0, 8.0                     # where the mesh has its rows on that line (index)
PIN = dict(a=23.0, up=2.55, r=1.62)                                  # the badge: where (degrees; cm above the band), how big
DISC = [(1.0, -0.08), (1.0, 0.13), (0.90, 0.19), (0.60, 0.15), (0.30, 0.20), (0.0, 0.225)]      # its rings: share of r, cm above the felt
TURNS = 24
HIDDEN = 0.9                                                         # cloth further than this from any that can be seen is left out, cm
SLIM = 3e-3                                                          # how much long triangles are avoided
CLOSE = 12.0                                                         # how much more a point counts where another layer lies close
# the texture: middle and radius of the felt, the band's strip, the badge's middle and half width (parts of the whole)
ROUND_UV, STRIP_UV, PIN_UV = ((0.434, 0.434), 0.429), (0.006, 0.994, 0.886, 0.992), ((0.902, 0.098), 0.092)
SPREAD = 0.8, 2.0, 4.0                                               # cm over which the skin's movement is evened out: at the band, higher up, from how high
STILL = ["bn_h_" + b for b in ("head", "head_mid", "skull", "skull_l_side", "skull_r_side", "forehead_main", "forehead_mid", "forehead_l_side", "forehead_r_side", "midhead_l_side", "midhead_r_side")]


class Felt:
    """The settled bag as a smooth surface over (s, a)."""

    def __init__(self, s, X, mid):
        n, m = X.shape[:2]
        back, ds = 8, s[0]
        self.end = float(s[-1])
        rows = [np.roll(X[k - 1], -(m // 2), 0) for k in range(back, 0, -1)] + [np.repeat(mid[None], m, 0)]      # on past the middle
        G = np.concatenate([np.stack(rows), X])
        G = np.concatenate([G[:, -back:], G, G[:, :back + 1]], 1)
        s, a = np.arange(-back, n + 1) * ds, np.arange(-back, m + back + 1) * 360 / m
        self.f = [RectBivariateSpline(s, a, G[..., i]) for i in range(3)]

    def __call__(self, s, a):
        s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float) % 360)
        ev = lambda s, **k: np.stack([f.ev(s, a, **k) for f in self.f], -1)
        t = np.maximum(s, 0.6)                                       # at the very middle the directions round it run together
        return ev(s), unit(np.cross(ev(t, dy=1), ev(t, dx=1)))


class Strap:
    """The leather band: q = place on STRAP's line, a as above."""

    def __init__(self, low, high):
        m = len(low)
        a = np.arange(m + 1) * 360 / m
        ring = lambda p: CubicSpline(a, np.r_[p, p[:1]], bc_type="periodic")
        self.low, self.up = ring(low), ring(high - low)
        self.line = CubicSpline(np.arange(len(STRAP)), STRAP)
        q = np.linspace(0, len(STRAP) - 1, 801)
        d = np.linalg.norm(np.diff(self.line(q) * [1, 1.35], axis=0), axis=1)
        self.q, self.cm = q, np.r_[0, np.cumsum(d)]                  # cm along the line

    def __call__(self, q, a):
        q, a = np.broadcast_arrays(np.asarray(q, float), np.asarray(a, float) % 360)
        up, along = self.up(a), self.low(a, 1)
        out = unit(np.cross(up, along))
        o, v = self.line(q)[..., :1], self.line(q)[..., 1:]
        do, dv = self.line(q, 1)[..., :1], self.line(q, 1)[..., 1:]
        return self.low(a) + v * up + o * out, unit(np.cross(do * out + dv * up, along))


class Pin:
    """The badge: a shallow dish that follows the felt below it. x, y = cm in its plane, y up."""

    def __init__(self, felt):
        s0 = felt.end - PIN["up"]
        p, n = (k[0] for k in felt([s0], [PIN["a"]]))
        up = unit(np.array([0, 1.0, 0]) - n * n[1])
        self.p, self.n, self.up, self.side = p, n, up, np.cross(up, n)
        s, a = np.meshgrid(np.linspace(s0 - 2.2, s0 + 2.2, 45), PIN["a"] + np.linspace(-14, 14, 45))
        q = felt(s, a)[0].reshape(-1, 3) - p
        x, y, h = q @ self.side, q @ self.up, q @ n
        k = np.hypot(x, y) < PIN["r"] + 0.2
        self.form = np.linalg.lstsq(self.terms(x, y)[k], h[k], rcond=None)[0]
        self.lift = np.percentile((h - self.terms(x, y) @ self.form)[k], 98)                  # nowhere may the felt come through
        r, h = np.array(DISC[1:])[::-1].T
        self.height = CubicSpline(r, h, bc_type=((1, 0.0), (2, 0.0)))

    def terms(self, x, y):
        return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)

    def __call__(self, x, y, h=None):
        r = np.hypot(x, y) / PIN["r"]
        f = lambda x, y: self.terms(x, y) @ self.form + self.lift + self.height(np.clip(np.hypot(x, y) / PIN["r"], 0, 1))
        e = 0.02
        gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e
        k = f(x, y) if h is None else self.terms(x, y) @ self.form + self.lift + h
        N = unit(self.n - gx[..., None] * self.side - gy[..., None] * self.up)
        return self.p + x[..., None] * self.side + y[..., None] * self.up + k[..., None] * self.n, N, r


def scalp_weights(P, spread):
    """Four bones for each point, chosen so that under every head shape it goes where the skin below it goes (evened out over `spread`
    cm). Only bones that hold still when the face moves."""
    p, t = HEAD.p, HEAD.tri
    area = np.zeros(len(p))
    np.add.at(area, t.ravel(), np.repeat(np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1) / 6, 3))
    use = (p[:, 1] > TOP - 14) & ~((np.abs(p[:, 0]) > 7.3) & (p[:, 1] < TOP - 9.0)) & ~((p[:, 1] < TOP - 10) & (p[:, 2] < 0))
    names = [b.split(":")[-1] for b in HEAD.bones]
    home = inverse_bind(HEAD.skeleton)
    q, k = p[use], None
    d = ((q[cKDTree(q).query(P)[1]][:, None] - q[None]) ** 2).sum(-1)
    k = area[use] * np.exp(-d / 2 / np.broadcast_to(spread, len(P))[:, None] ** 2)
    k /= k.sum(1, keepdims=True)
    A, D = [], []                                                    # what each bone does to the points, what the skin does
    for g in heads.GENES:
        for v in (0.15, 0.85):
            M = heads.bind({g: v})
            T = np.array([M[b] @ i for b, i in zip(names, home)])
            w = np.where(HEAD.ix[use] < 0, 0, HEAD.w[use])
            S = sum(w[:, c:c + 1] * (np.einsum("vij,vj->vi", T[HEAD.ix[use][:, c]][:, :3, :3], q) + T[HEAD.ix[use][:, c]][:, :3, 3]) for c in range(4))
            D.append(k @ (S - q))
            A.append(np.stack([P @ T[names.index(b)][:3, :3].T + T[names.index(b)][:3, 3] - P for b in STILL], -1))
    A, D = np.stack(A, 1).reshape(len(P), -1, len(STILL)), np.stack(D, 1).reshape(len(P), -1)
    ix, w, off = np.zeros((len(P), 4), int), np.zeros((len(P), 4)), np.zeros(len(P))
    for i, (a, d) in enumerate(zip(A, D)):
        a1, d1 = np.r_[a, np.full((1, len(STILL)), 30.0), 0.05 * np.eye(len(STILL))], np.r_[d, 30.0, np.zeros(len(STILL))]
        best = np.argsort(-nnls(a1, d1)[0])[:4]
        x = nnls(a1[:, best], d1)[0]
        ix[i], w[i] = [names.index(STILL[b]) for b in best], x / x.sum()
        off[i] = np.abs(a[:, best] @ w[i] - d).max()
    return ix, w, off


def seen(P, N, V, T):
    """Which points can be looked at at all, from any side and from a little below to well above."""
    out, around = np.zeros(len(P), bool), tree(V, T)
    for up in np.radians([-20, 0, 20, 45, 75]):
        for a in np.arange(0, 360, 15.0) + 40 * up:
            d = np.array([np.sin(np.radians(a)) * np.cos(up), np.sin(up), -np.cos(np.radians(a)) * np.cos(up)])
            i = np.nonzero(~out & (N @ d > 0.02))[0]
            out[i] = _cast(P[i] + 0.03 * N[i], np.repeat(d[None], len(i), 0), *around, 40.0) > 40
    return out


def visible(felt, strap):
    """Functions that say how far (cm) a point of the felt or the band lies from what can be seen."""
    s, a, q, b = np.linspace(0.3, felt.end, 110), np.arange(0, 361, 1.5), np.linspace(0, len(STRAP) - 1, 25), np.arange(0, 361, 2.5)
    (F, Fn), (B, Bn) = felt(s[:, None], a[None]), strap(q[:, None], b[None])
    parts = [(F.reshape(-1, 3), grid(*F.shape[:2])), (B.reshape(-1, 3), grid(*B.shape[:2])), (HEAD.p, HEAD.tri)]
    n = np.cumsum([0] + [len(v) for v, _ in parts])
    V, T = np.concatenate([v for v, _ in parts]), np.concatenate([t + k for (_, t), k in zip(parts, n)])
    out = []
    for P, N, rows, cols in ((F, Fn, s, a), (B, Bn, q, b)):
        k = seen(P.reshape(-1, 3), N.reshape(-1, 3), V, T)
        near, nor = cKDTree(P.reshape(-1, 3)[k]), N.reshape(-1, 3)[k]

        def away(p, n, near=near, nor=nor):
            d, i = near.query(p, 24)
            return np.where((nor[i] * n[:, None]).sum(-1) > 0.3, d, d + 0.6).min(1)         # a layer above or below is not the same cloth
        out.append(away)
    return out


def felt_mesh(felt, away):
    """(s, a) of the felt's points and its triangles. What lies hidden under the flap is left out."""
    R, C = 96, 288
    s, a = np.linspace(1.4, felt.end, R), np.arange(C) * 360 / C
    P, N = (k.reshape(-1, 3) for k in felt(s[:, None], a[None]))
    g = np.arange(R * C).reshape(R, C)
    r = np.roll(g, -1, 1)
    tri = np.stack([g[:-1], g[1:], r[1:], g[:-1], r[1:], r[:-1]], -1).reshape(-1, 3)
    near = away(P, N) < HIDDEN
    tri = tri[near[tri].any(1)]
    e = np.sort(np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 1)
    e, n = np.unique(e, axis=0, return_counts=True)
    edge = np.unique(e[n == 1])                                      # its borders: middle, band, and where the hidden cloth was
    mask, fixed = np.zeros(R * C, np.int64), np.zeros(R * C, bool)
    mask[edge] = 8
    mask[g[0]], mask[g[-1]] = 2, 4
    fixed[g[0, ::36]] = True
    fixed[g[-1, ::6]] = True
    ends = edge[(mask[edge] == 4)]
    c = np.isin(g[-1], ends)
    fixed[g[-1][c & (~np.roll(c, 1) | ~np.roll(c, -1))]] = True      # where the border leaves the band
    # where two layers lie close together, each must keep to its place
    used = np.unique(tri)
    d, i = cKDTree(P[used]).query(P[used], 160, distance_upper_bound=1.4)
    i = np.minimum(i, len(used) - 1)
    other = ((N[used][i] * N[used][:, None]).sum(-1) < -0.2) & np.isfinite(d)
    gap = np.where(other, d, 9.0).min(1)
    weight = np.ones(R * C)
    weight[used] = 1 + CLOSE * np.exp(-(gap / 0.6) ** 2)
    rc = np.stack(np.meshgrid(np.arange(R), np.arange(C), indexing="ij"), -1).reshape(-1, 2).astype(float)
    T, left = thin.net(P, rc, C, tri, mask, fixed, weight, FELT - 8, SLIM)
    T = T[left]
    keep, T = np.unique(T, return_inverse=True)
    T = T.reshape(-1, 3)
    sa = np.r_[np.c_[s[keep // C], a[keep % C]], [[0.0, 0.0]]]
    ring = [int(np.nonzero(keep == k)[0][0]) for k in g[0, ::36]]
    return sa, np.r_[T, np.stack([np.full(8, len(keep)), ring, np.roll(ring, -1)], 1)]


def grid(rows, cols):
    g = np.arange(rows * cols).reshape(rows, cols)
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
    return np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]


def build():
    d = pickle.load(open(STORE + "/beret.pkl", "rb"))
    felt, strap = Felt(d["s"], d["x"], d["mid"]), Strap(d["low"], d["high"])
    pin = Pin(felt)
    p, n, uv, uv1, tri, piece, count = [], [], [], [], [], [], 0

    def put(i, P, N, U, V, T):
        nonlocal count
        k = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        back = (k * N[T].sum(1)).sum(1) * OUT < 0
        T = np.where(back[:, None], T[:, ::-1], T)
        for a, b in ((p, P), (n, N), (uv, U), (uv1, V), (tri, T + count), (piece, np.full(len(P), i))):
            a.append(b)
        count += len(P)

    away = visible(felt, strap)
    sa, T = felt_mesh(felt, away[0])
    P, N = felt(sa[:, 0], sa[:, 1])
    (mx, my), R = ROUND_UV
    way = direction(sa[:, 1])
    flat = np.where(sa[:, 0] > RIM, 2 * RIM - sa[:, 0], sa[:, 0])    # below the rim the cloth runs back in
    put(0, P, N, [mx, my] + way * (sa[:, :1] * R / felt.end), way * flat[:, None] / 54, T)
    q, a = np.array(ROWS), 180 + np.arange(ROUND + 1) * 360 / ROUND
    P, N = strap(q[:, None], a[None])
    u0, u1, v0, v1 = STRIP_UV
    cm = np.interp(q, strap.q, strap.cm)
    U = np.stack(np.broadcast_arrays(np.linspace(u0, u1, ROUND + 1)[None], (v1 - (v1 - v0) * cm / strap.cm[-1])[:, None]), -1)
    P, N, T = P.reshape(-1, 3), N.reshape(-1, 3), grid(len(q), ROUND + 1)
    put(1, P, N, U.reshape(-1, 2), U.reshape(-1, 2), T[(away[1](P, N) < HIDDEN)[T].any(1)])
    a = np.arange(TURNS + 1) * 2 * np.pi / TURNS
    r, h = np.array(DISC).T * [[PIN["r"]], [1]]
    x, y = r[:, None] * np.sin(a), r[:, None] * np.cos(a)
    P, N, _ = pin(x, y, np.broadcast_to(h[:, None], x.shape))
    side = np.sin(a)[:, None] * pin.side + np.cos(a)[:, None] * pin.up
    P, N, x, y = (np.concatenate([k[:2], k[1:]]) for k in (P, N, x, y))                       # a hard edge between wall and face
    N[:2] = side
    k, half = PIN_UV
    out = np.array([1.07, 1, 1, *np.ones(len(DISC) - 2)])[:, None]   # the wall gets a thin rim of its own on the texture
    U = np.stack([k[0] + x * out * half / PIN["r"] / 1.08, k[1] - y * out * half / PIN["r"] / 1.08], -1)
    T = grid(len(P), TURNS + 1)
    T = T[(T // (TURNS + 1)).min(1) != 1]                            # nothing between the doubled ring's two copies
    put(2, P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), U.reshape(-1, 2), T)
    p, n, uv, uv1, tri, piece = (np.concatenate(k) for k in (p, n, uv, uv1, tri, piece))
    k = np.linalg.norm(np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]), axis=1) > 1e-7
    tri = tri[k]
    keep, at = np.unique(tri, return_inverse=True)
    p, n, uv, uv1, piece, tri = p[keep], n[keep], uv[keep], uv1[keep], piece[keep], at.reshape(-1, 3)
    near, wide, high = SPREAD
    up = cKDTree(strap(5, np.arange(0, 360, 2.0))[0]).query(p)[0]
    ix, w, off = scalp_weights(p, np.where(piece == 1, near, near + (wide - near) * np.clip(up / high, 0, 1)))
    i = np.nonzero(piece == 2)[0]                                    # metal does not bend
    ix[i], w[i] = ix[i][:1], w[i][:1]
    print("bones: under any head shape within %.2f cm of the skin's own movement (95%% within %.2f)" % (off.max(), np.percentile(off, 95)))
    return dict(p=p, n=n, uv=uv, uv1=uv1, tri=tri, piece=piece, ix=ix, w=w), felt, strap, pin


def outwards():
    """Which way round the game's triangles run: +1 if their right-hand normal points out."""
    p, t = HEAD.p, HEAD.tri
    k = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    return np.sign((k * HEAD.n[t].sum(1)).sum())


OUT = outwards()


def write_mesh(path, G, shape):
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    m = root.add("object").add(shape)
    g = m.add("mesh")
    p = G["p"]
    for key, kind, a in (("p", "f", p), ("n", "f", G["n"]), ("ta", "f", tangents(p, G["n"], G["uv"], G["tri"])), ("u0", "f", G["uv"]), ("u1", "f", G["uv1"]), ("tri", "i", G["tri"])):
        g.set(key, kind, np.asarray(a).ravel().tolist())
    lo, hi = p.min(0), p.max(0)
    c = (lo + hi) / 2
    g.set("boundingsphere", "f", [*c.tolist(), float(np.linalg.norm(p - c, axis=1).max())])
    g.add("aabb").set("min", "f", lo.tolist()).set("max", "f", hi.tolist())
    g.add("material").set("shader", "s", ["portrait_attachment_pattern"]).set("diff", "s", [NAME + "_diffuse.dds"]).set("n", "s", [NAME + "_normal.dds"]).set("spec", "s", [NAME + "_properties.dds"])
    g.add("skin").set("bones", "i", [4]).set("ix", "i", G["ix"].ravel().tolist()).set("w", "f", G["w"].ravel().tolist())
    sk = m.add("skeleton")
    for i, b in enumerate(HEAD.skeleton.c):
        q = sk.add("male_head_rig_01:" + b.name.split(":")[-1]).set("ix", "i", [i])
        if "pa" in b.p:
            q.set("pa", "i", [int(b.p["pa"][0])])
        q.set("tx", "f", np.asarray(b.p["tx"]).ravel().tolist())
    root.add("locator")
    Path(path).write_bytes(pdxdata.serialise(root))


def asset():
    text = "# Original model of the Cold War Project (tools/3d/clothes/field/beret). One mesh, one entity for each colour.\n"
    for c in COLOURS:
        text += f'''
pdxmesh = {{
	name = "{NAME}_{c}_mesh"
	file = "{NAME}.mesh"

	meshsettings = {{
		name = "{NAME}Shape"
		index = 0
		texture_diffuse = "{NAME}_diffuse.dds"
		texture_normal = "{NAME}_normal.dds"
		texture_specular = "{NAME}_properties.dds"
		shader = "portrait_attachment_pattern"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}}
}}

entity = {{
	name = "{NAME}_{c}_entity"
	pdxmesh = "{NAME}_{c}_mesh"

	game_data = {{
		portrait_entity_user_data = {{
			portrait_accessory = {{
				pattern_mask = "{FOLDER}/{NAME}_masks.dds"
				variation = "cwp_beret_{c}"
			}}
		}}
	}}
}}
'''
    return text


if __name__ == "__main__":
    out = Path(sys.argv[1]) / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    G, *_ = build()
    pickle.dump(G, open(STORE + "/game.pkl", "wb"))
    write_mesh(out / (NAME + ".mesh"), G, NAME + "Shape")
    (out / (NAME + ".asset")).write_text(asset(), encoding="utf-8-sig", newline="\n")
    print("%d points, %d triangles (%s)" % (len(G["p"]), len(G["tri"]), ", ".join("%s %d" % (k, (G["piece"][G["tri"][:, 0]] == i).sum()) for i, k in enumerate(("felt", "band", "badge")))))
