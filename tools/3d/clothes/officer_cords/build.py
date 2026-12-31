"""Builds the gold cords of a senior officer's right shoulder, worn over the western tunic: how they hang, game mesh, body shapes, texture
and the files the game loads.

    CWP_CLOTHES_WORK=... python3 build.py MOD_ROOT          (the work folder of officer_west, built as far as gamemesh)

Two plaited cords, two plain ones, a slide and two metal tips are one small mesh of their own, so one accessory puts them on. The texture
repeats along the cords: plait and rope are reckoned from their strands, once, and laid end to end.
"""
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:1] = [str(HERE), str(HERE.parent / "officer_shared"), str(HERE.parent), str(HERE.parent.parent)]

import numpy as np                                                   # noqa: E402
from scipy.ndimage import gaussian_filter, gaussian_filter1d         # noqa: E402
from scipy.spatial import cKDTree                                    # noqa: E402

import dds                                                           # noqa: E402
import export                                                        # noqa: E402
import hang                                                          # noqa: E402
import pdxdata                                                       # noqa: E402
from body import WORK                                                # noqa: E402
from gamemesh import back, four, onto                                # noqa: E402
from ride import glued, poses, sunk                                      # noqa: E402
from stand import blend, matrices                                    # noqa: E402
from suit_drape import FLEX                                          # noqa: E402
from surface import unit                                             # noqa: E402

NAME = "cwp_male_officer_cords_01"
FOLDER = "gfx/models/portraits/cwp_clothes/male_officer_cords_01"
SIZE, LONG = 512, 16.0                                               # texture, and how many cm of cord lie across it
GOLD = np.array([0.78, 0.61, 0.33])
# strips of the texture: first and last row of pixels
PLAIT, ROPE, TIP, SLIDE = (2, 194), (200, 286), (292, 390), (396, 508)
WIDE, HIGH, TURN = 1.02, 0.62, 3.2                                   # the plait: half its width and height, cm for one strand to come back to its place
THICK, LAY = 0.37, 1.6                                               # the plain cord: radius, one turn of its strands


class Strands:
    """Three strands round a middle line along y, as a distance."""

    def __init__(self, curve, radius, turn):
        t = np.linspace(-4 * np.pi, 4 * np.pi, 2400)
        self.C = np.concatenate([np.c_[curve(t, 2 * np.pi * k / 3)[0], turn * t / (2 * np.pi), curve(t, 2 * np.pi * k / 3)[1]] for k in range(3)])
        self.way = np.concatenate([unit(np.gradient(c, axis=0)) for c in np.split(self.C, 3)])
        self.at = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] for c in np.split(self.C, 3)])
        self.tree, self.r = cKDTree(self.C), radius

    def hit(self, p, d, far, steps=18):
        """How far a ray from p along d gets, and the strand's point there (index)."""
        s = np.zeros(len(p))
        for _ in range(steps):
            m, i = self.tree.query(p + d * s[:, None])
            s = np.minimum(s + np.maximum(m - self.r, 0), far)
        return s, i

    def seen(self, base, n, start=0.3, far=1.1, rays=28):
        """Looking in along -n at the smooth cord: depth under it, the strands' own way out, light that gets there, wire of the strand."""
        o = base + n * start
        s, i = self.hit(o, -n, far)
        p = o - n * s[:, None]
        m = unit(p - self.C[i])
        side = unit(np.cross(self.way[i], [0.3, 0.1, 1.0]))
        up = np.cross(self.way[i], side)
        turn = np.arctan2((m * up).sum(1), (m * side).sum(1))
        wire = 2 * np.pi * self.at[i] / 0.15 + 3 * turn               # fine wire wound round each strand
        m = unit(m + 0.13 * np.cos(wire)[:, None] * self.way[i])
        g = np.random.default_rng(3).normal(size=(rays, 3))
        light = np.zeros(len(p))
        for q in unit(g):
            w = unit(m + 0.98 * q)
            light += self.hit(p + m * 0.02, w, 0.7, 9)[0] > 0.65
        return s - start, m, light / rays, wire


def plait(t, k, x=WIDE - 0.335, z=HIGH - 0.335):
    return x * np.sin(t + k), z * np.sin(2 * (t + k))


def rope(t, k, r=THICK - 0.20):
    return r * np.cos(t + k), r * np.sin(t + k)


def oval(w, h, n=721):
    """Angle against the share of the way round, from the underside round over the side (+) and the top."""
    a = np.linspace(-np.pi / 2, 1.5 * np.pi, n)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.c_[w * np.cos(a), h * np.sin(a)], axis=0).T))]
    return a, s / s[-1]


def strip(strands, w, h, period, rows, fine=3):
    """One strip of the texture: normal along and across, shade, colour share; and its depth, for the mesh."""
    px = SIZE / LONG
    n, m = int(round(period * px * fine)), (rows[1] - rows[0]) * fine
    a, s = oval(w, h)
    q = np.interp((np.arange(m) + 0.5) / m, s, a)
    y, q = np.meshgrid((np.arange(n) + 0.5) / n * period, q)
    base = np.stack([w * np.cos(q), y, h * np.sin(q)], -1).reshape(-1, 3)
    out = unit(np.stack([np.cos(q) / w, 0 * y, np.sin(q) / h], -1).reshape(-1, 3))
    round_ = unit(np.stack([-w * np.sin(q), 0 * y, h * np.cos(q)], -1).reshape(-1, 3))
    deep, m_, light, wire = strands.seen(base, out)
    im = np.c_[m_[:, 1], (m_ * round_).sum(1), light, 0.5 + 0.5 * np.cos(wire), deep, out[:, 2]].reshape(m, n, -1)
    small = im.reshape(m // fine, fine, n // fine, fine, -1).mean((1, 3))
    return small, im[..., 4]


def paint():
    """The four strips: normal x (along u), normal y (along v), shade, metalness, roughness."""
    X, Y, shade, rough = np.zeros((SIZE, SIZE)), np.zeros((SIZE, SIZE)), np.ones((SIZE, SIZE)), np.full((SIZE, SIZE), 0.44)
    depth = {}
    for key, strands, w, h, turn, rows in (("plait", Strands(plait, 0.335, TURN), WIDE, HIGH, TURN, PLAIT), ("rope", Strands(rope, 0.20, LAY), THICK, THICK, LAY, ROPE)):
        period = turn / 3
        times = int(round(LONG / period))
        a, depth[key] = strip(strands, w, h, period, rows)
        wide = np.tile(a, (1, times, 1))
        i = np.clip(((np.arange(SIZE) + 0.5) / SIZE * wide.shape[1]).astype(int), 0, wide.shape[1] - 1)
        a = wide[:, i]
        r = slice(*rows)
        X[r], Y[r] = a[..., 0], a[..., 1]
        below = np.clip((a[..., 5] + 0.75) / 1.1, 0, 1)
        shade[r] = (0.20 + 0.80 * np.clip(a[..., 2] * 1.25, 0, 1) ** 1.2) * (0.86 + 0.14 * a[..., 3]) * (0.45 + 0.55 * below)
        rough[r] = 0.56
        for k, e in ((rows[0], -1), (rows[1] - 1, 1)):               # a little over the strip's edge, for the smaller sizes of the texture
            for j in range(1, 3):
                if 0 <= k + e * j < SIZE:
                    for M in (X, Y, shade, rough):
                        M[k + e * j] = M[k]
    # tips: pressed metal with flutes and rings
    r = slice(*TIP)
    v, u = np.meshgrid((np.arange(TIP[1] - TIP[0]) + 0.5) / (TIP[1] - TIP[0]), (np.arange(SIZE) + 0.5) / SIZE * LONG, indexing="ij")
    flute = 0.020 * np.cos(2 * np.pi * v * 10) * np.clip((u - 1.1) / 0.3, 0, 1) * np.clip((4.0 - u) / 0.5, 0, 1)
    rings = sum(0.035 * np.exp(-((u - c) / 0.07) ** 2) for c in (0.18, 0.52, 0.86, 4.25))
    high = flute + rings
    gu, gv = np.gradient(high, LONG / SIZE, axis=1), np.gradient(high, 2.1 / (TIP[1] - TIP[0]), axis=0)
    X[r], Y[r], rough[r] = -gu, -gv, 0.40
    shade[r] = np.clip(0.86 + 7.0 * (high - gaussian_filter(high, 4)), 0.4, 1.12)
    # slide: five windings of round cord
    r = slice(*SLIDE)
    v, u = np.meshgrid((np.arange(SLIDE[1] - SLIDE[0]) + 0.5) / (SLIDE[1] - SLIDE[0]), (np.arange(SIZE) + 0.5) / SIZE * LONG, indexing="ij")
    k = (v * 5 + u / LONG * 0) % 1 * 2 - 1
    X[r] = 0.16 * np.cos(2 * np.pi * (u / 0.18 + k))
    Y[r] = 0.86 * k
    shade[r] = 0.25 + 0.75 * np.sqrt(np.clip(1 - np.abs(k) ** 3, 0, 1)) - 0.08 * np.cos(2 * np.pi * (u / 0.18 + k))
    rough[r] = 0.56
    n = unit(np.stack([X, Y, np.sqrt(np.clip(1 - X ** 2 - Y ** 2, 0.04, 1))], -1))
    return n, np.clip(shade, 0, 1.15), rough, depth


def save(out, n, shade, rough):
    out.mkdir(parents=True, exist_ok=True)
    one = np.ones_like(shade)
    warm = np.stack([shade, shade ** 1.12, shade ** 1.35], -1)       # gold is redder in its depths
    dds.save(str(out / (NAME + "_diffuse.dds")), np.dstack([np.clip(GOLD * warm, 0, 1) * 255, 255 * one]), "DXT1")
    dds.save(str(out / (NAME + "_normal.dds")), (np.dstack([n[..., 0], n[..., 0], -one, -n[..., 1]]) * 0.5 + 0.5) * 255, "DXT5")
    dds.save(str(out / (NAME + "_properties.dds")), np.dstack([0 * one, 0.5 * one, 0.96 * one, rough]) * 255, "DXT5")


# ---------------------------------------------------------------- mesh
class Mesh:
    def __init__(self):
        self.P, self.N, self.uv, self.tri, self.ring, self.c, self.stiff, self.tip = [], [], [], [], [], [], [], []
        self.n = 0

    def tube(self, c, out, along, w, h, corners, u, rows, cut=None, stiff=False, tip=-1):
        """Rings round the middle line c: w and h half width and height (each ring), corners round, u in cm along the texture."""
        side = unit(np.cross(out, along))
        rings = len(c)
        a, s = oval(float(np.mean(w)), float(np.mean(h)))
        j = np.linspace(0, 1, corners + 1)
        q = np.interp((j + 0.5 / corners) % 1.0, s, a) if corners % 2 == 0 else np.interp(j, s, a)
        v = j + 0.5 / corners if corners % 2 == 0 else j
        w, h = np.broadcast_to(w, rings)[:, None], np.broadcast_to(h, rings)[:, None]
        x, z = w * np.cos(q), h * np.sin(q)
        nx, nz = np.cos(q) / np.maximum(w, 0.05), np.sin(q) / np.maximum(h, 0.05)
        m = np.hypot(nx, nz)
        if cut is not None:
            x, z = x - nx / m * cut, z - nz / m * cut
        P = c[:, None] + x[..., None] * side[:, None] + z[..., None] * out[:, None]
        N = unit((nx / m)[..., None] * side[:, None] + (nz / m)[..., None] * out[:, None])
        k = np.arange(rings * (corners + 1)).reshape(rings, -1) + self.n
        A, B, C, D = (x.ravel() for x in (k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]))
        T = np.r_[np.c_[A, B, C], np.c_[A, C, D]]
        P, N = P.reshape(-1, 3), N.reshape(-1, 3)
        e = T - self.n
        if (np.cross(P[e[:, 1]] - P[e[:, 0]], P[e[:, 2]] - P[e[:, 0]]) * N[e].mean(1)).sum() < 0:
            T = T[:, ::-1]
        self.P.append(P), self.N.append(N), self.tri.append(T)
        self.uv.append(np.stack(np.broadcast_arrays((np.asarray(u, float) / LONG)[:, None], (rows[0] + v * (rows[1] - rows[0])) / SIZE), -1).reshape(-1, 2))
        self.ring.append(np.repeat(np.arange(rings), corners + 1) + (self.ring[-1].max() + 1 if self.ring else 0))
        self.c.append(c)
        self.stiff.append(np.full(rings, len(self.stiff) if stiff else -1))
        self.tip.append(np.full(rings, tip))
        self.n += len(P)

    def all(self):
        return dict({k: np.concatenate(getattr(self, k)) for k in ("P", "N", "uv", "tri", "ring", "c", "stiff", "tip")})


def frames(S, X):
    along = unit(np.gradient(X, axis=0))
    n = gaussian_filter1d(S.out(X)[1], 1.5, axis=0, mode="nearest")
    return unit(n - (n * along).sum(1, keepdims=True) * along), along


def main(root):
    G = pickle.load(open(WORK + "/game.pkl", "rb"))
    S = hang.Skin(G)
    n, shade, rough, depth = paint()
    out = Path(root) / FOLDER
    save(out, n, shade, rough)
    M = Mesh()
    L = hang.cords(S)
    for key, (X, w, h) in L.items():
        fine, s = hang.dense(X, 0.05)
        if key in ("a", "c"):
            step = TURN / 6
            at = np.arange(0, s[-1], step)
            if key == "c":                                           # behind the arm only its outline counts
                at = np.r_[np.arange(0, s[-1] - 21, 4 * step), np.arange(np.ceil((s[-1] - 21) / step) * step, s[-1], step)]
            c = np.stack([np.interp(at, s, fine[:, i]) for i in range(3)], 1)
            o, t = frames(S, c)
            d = gaussian_filter1d(depth["plait"], 0.12 * depth["plait"].shape[1] / (TURN / 3), axis=1, mode="wrap")
            a, sh = oval(w, h)
            corner = ((np.arange(7) / 6 + 0.5 / 6) % 1.0 * d.shape[0]).astype(int) % d.shape[0]
            cut = d[corner][:, ((at / (TURN / 3)) % 1 * d.shape[1]).astype(int) % d.shape[1]].T
            M.tube(c, o, t, w * 1.05, h * 1.05, 6, at, PLAIT, cut)
        else:
            at = np.linspace(0, s[-1], int(s[-1] / 1.25) + 1)
            c = np.stack([np.interp(at, s, fine[:, i]) for i in range(3)], 1)
            o, t = frames(S, c)
            M.tube(c, o, t, w * 1.06, h * 1.06, 5, at, ROPE)
    meet = L["a"][0][-1]
    up = lambda q: unit(np.array([0, 1.0, 0]) - q[1] * q)            # noqa: E731
    o = S.out(meet[None])[1][0]
    # the slide
    k = np.array([-1.25, -1.2, -0.7, 0, 0.7, 1.2, 1.25])
    size = np.array([0.02, 0.80, 0.98, 1.0, 0.98, 0.80, 0.02])
    c = meet + up(o) * k[:, None]
    barrel(M, c, o, up(o), 1.02 * size, 0.76 * size, k)
    # two tips on short cords
    for i, (x, drop) in enumerate(((-0.55, 3.0), (0.85, 4.9))):
        y = np.linspace(meet[1] - 0.5, meet[1] - 1.0 - drop, 5)
        q = np.array([hang.on(S, meet[0] + x * min(1, (meet[1] - v) / 2.2), v, meet[2], o, 0.36) for v in y])
        fo, ft = frames(S, q)
        M.tube(q, fo, ft, THICK * 0.94, THICK * 0.94, 5, meet[1] - y, ROPE, tip=i)
        low = np.array([hang.on(S, meet[0] + x, v, meet[2], o, 0.36) for v in (y[-1], y[-1] - 5.0)])
        t = unit(low[1] - low[0])
        prof = np.array([(0, 0.02), (0.02, 0.36), (0.95, 0.42), (1.15, 0.32), (3.9, 0.37), (4.35, 0.28), (4.95, 0.03)])
        c = low[0] - t * 0.25 + t * prof[:, :1]
        fo = np.broadcast_to(unit(fo[-1] - (fo[-1] @ t) * t), c.shape)
        M.tube(c, fo, np.broadcast_to(t, c.shape), prof[:, 1], prof[:, 1], 8, prof[:, 0], TIP, stiff=True, tip=i)
    K = M.all()
    finish(G, S, K, out)


def barrel(M, c, o, up, w, h, k):
    """The slide stands across the texture: round it along u, its height along v."""
    corners = 8
    side = np.cross(up, o)
    q = np.linspace(0, 2 * np.pi, corners + 1)
    P = c[:, None] + (w[:, None] * np.cos(q))[..., None] * side + (h[:, None] * np.sin(q))[..., None] * o
    N = unit(np.cos(q)[:, None] * side / 0.92 + np.sin(q)[:, None] * o / 0.66)
    tilt = np.array([-3, -0.35, -0.12, 0, 0.12, 0.35, 3])[:, None, None] * up
    N = unit(N[None] + tilt)
    i = np.arange(P.shape[0] * (corners + 1)).reshape(P.shape[0], -1) + M.n
    A, B, C, D = (x.ravel() for x in (i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]))
    T = np.r_[np.c_[A, B, C], np.c_[A, C, D]]
    P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    e = T - M.n
    if (np.cross(P[e[:, 1]] - P[e[:, 0]], P[e[:, 2]] - P[e[:, 0]]) * N[e].mean(1)).sum() < 0:
        T = T[:, ::-1]
    v = (SLIDE[0] + 1 + (k - k[0]) / (k[-1] - k[0]) * (SLIDE[1] - SLIDE[0] - 2)) / SIZE
    u = q / (2 * np.pi) * 5.0 / LONG
    M.P.append(P), M.N.append(N), M.tri.append(T)
    M.uv.append(np.stack(np.broadcast_arrays(u[None], v[:, None]), -1).reshape(-1, 2))
    M.ring.append(np.repeat(np.arange(len(c)), corners + 1) + M.ring[-1].max() + 1)
    M.c.append(c)
    M.stiff.append(np.full(len(c), len(M.stiff)))
    M.tip.append(np.full(len(c), -2))
    M.n += len(P)


def finish(G, S, K, out):
    """Weights, bind pose, body shapes, files."""
    name = np.array(G["names"])[G["piece"]].astype(str)
    coat = np.any([np.char.startswith(name, k) for k in hang.TRUNK], 0)
    T = G["tri"][coat[G["tri"]].all(1)]
    V, W, A = G["stand"], G["W"], poses()
    foot = K["c"] - S.out(K["c"])[1] * np.maximum(S.out(K["c"])[0], 0)[:, None]
    t, b, _ = onto(foot, V, T)
    w = glued(A, K["c"], V, W, t, b)
    for i in np.unique(K["stiff"]):
        if i >= 0:
            w[K["stiff"] == i] = w[K["stiff"] == i].mean(0)
    ix, w4, D = four(w)
    q = sunk(A, K["c"], V, W, t, b, D)
    print("  over all poses the cords sink by up to %.2f cm, half of them by less than %.2f" % (q.max(), np.median(q)))
    r = K["ring"]
    E = matrices(**FLEX)
    B = np.linalg.inv(blend(D[r], E))
    H = dict(p=np.einsum("vij,vj->vi", B[:, :3, :3], K["P"]) + B[:, :3, 3], n=back(K["N"], D[r], E), ix=ix[r], w=w4[r], uv=K["uv"], uv1=K["uv"], tri=K["tri"], shapes={})
    B = np.linalg.inv(blend(D, E))
    mid = np.einsum("vij,vj->vi", B[:, :3, :3], K["c"]) + B[:, :3, 3]
    plain = hang.Skin(dict(G, stand=G["p"], stand_n=G["n"])).out(mid)[0]
    for kind, (P, n) in G["shapes"].items():
        d = ((P - G["p"])[t] * b[..., None]).sum(1)
        skin = hang.Skin(dict(G, stand=P, stand_n=n))
        for _ in range(6):                                           # as far over the cloth as on the plain build
            far, way = skin.out(mid + d)
            d += way * np.clip(plain - far, -0.02, 0.3)[:, None]
        slide = K["tip"] == -2
        d[slide] = d[slide].mean(0)
        for i in range(K["tip"].max() + 1):                          # a tip hangs from the slide in one straight line
            m = K["tip"] == i
            s = K["c"][m, 1].max() - K["c"][m, 1]
            slope = ((d[m] - d[slide][0]) * s[:, None]).sum(0) / (s ** 2).sum()
            d[m] = d[slide][0] + s[:, None] * slope
            far, way = skin.out(mid[m] + d[m])
            d[m] += unit(way.mean(0)) * np.maximum(plain[m] - far, 0).max() * (s / s.max())[:, None]
        H["shapes"][kind] = H["p"] + d[r], H["n"]
        print("  %-7s moves by up to %.1f cm, over the cloth by %.2f cm less than the plain build at worst" % (kind, np.linalg.norm(d, axis=1).max(), (plain - skin.out(mid + d)[0]).max()))
    export.NAME, export.FOLDER = NAME, FOLDER
    for tag, p, n, skinned in [("", H["p"], H["n"], True)] + [("_bs_" + k, p, n, False) for k, (p, n) in H["shapes"].items()]:
        f = out / (NAME + tag + ".mesh")
        export.write_mesh(f, NAME + tag + "Shape", H, p, n, skinned)
        root = pdxdata.parse(f.read_bytes())
        root.child("object").children[0].child("mesh").child("material").set("shader", "s", ["portrait_attachment"])
        f.write_bytes(pdxdata.serialise(root))
    (out / (NAME + ".asset")).write_text(asset(H["shapes"]), encoding="utf-8-sig", newline="\n")
    print("%d points, %d triangles, %d body shapes" % (len(H["p"]), len(H["tri"]), len(H["shapes"])))


def asset(shapes):
    lines = lambda f: "\n".join(f(s) for s in shapes)                # noqa: E731
    return f'''# Original model of the Cold War Project (tools/3d/clothes/officer_cords).

pdxmesh = {{
	name = "{NAME}_mesh"
	file = "{NAME}.mesh"

{lines(lambda s: f'	blend_shape = {{ id = "{NAME}_bs_{s}" type = "{NAME}_bs_{s}.mesh" }}')}

	meshsettings = {{
		name = "{NAME}Shape"
		index = 0
		texture_diffuse = "{NAME}_diffuse.dds"
		texture_normal = "{NAME}_normal.dds"
		texture_specular = "{NAME}_properties.dds"
		shader = "portrait_attachment"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}}
}}

entity = {{
	name = "{NAME}_entity"
	pdxmesh = "{NAME}_mesh"

{lines(lambda s: f'	attribute = {{ name = "body_bs_{s}" blend_shape = "{NAME}_bs_{s}" }}')}
}}
'''


if __name__ == "__main__":
    main(sys.argv[1])
