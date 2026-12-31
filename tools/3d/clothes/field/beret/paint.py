"""Paints the beret's textures, the felt it is made of and its colours, and writes the accessory variations.
Step 3:  python3 paint.py MOD_ROOT [size] [again]           again: with the light worked out before

red mask = felt, green mask = the badge's metal (gilt or silver, by the row of the palette); the leather is painted as it is."""
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent), str(HERE.parent.parent.parent)]

import dds
import mesh
from common import common
from export import tangents
from gameview import HEAD
from mesh import COLOURS, FOLDER, NAME, PIN, PIN_UV, ROUND_UV, STORE, STRIP_UV
from occlusion import light
from surface import unit
from texels import Texels

suit = common("bake")
bump, smooth, noise, curvature = suit.bump, suit.smooth, suit.noise, suit.curvature
CLOTH = "gfx/models/portraits/cwp_clothes/cloths"
FELT, NAP, METAL = 0.80, 0.88, 0.86                                  # how light felt and metal are painted; mean of the felt's own shading
N = 512
lin = lambda c: np.asarray(c, float) ** 2.2
gam = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
# as they shall look: the black of tank crews, militias and guerrillas, the maroon of paratroopers, the green of commandos,
# olive, and the red of military police and revolutionaries; new, and after some summers
DYES = dict(black=((0.082, 0.082, 0.090), (0.130, 0.124, 0.122)), maroon=((0.315, 0.088, 0.125), (0.390, 0.150, 0.180)),
            green=((0.082, 0.182, 0.132), (0.140, 0.240, 0.180)), olive=((0.200, 0.195, 0.138), (0.262, 0.250, 0.182)),
            red=((0.480, 0.066, 0.076), (0.540, 0.135, 0.125)))
# gilt, silver, brass, dull, gilt, blackened; the gold is a deep one, or it turns white where the light falls on it from the side
METALS = (0.79, 0.60, 0.285), (0.74, 0.74, 0.73), (0.70, 0.52, 0.235), (0.60, 0.60, 0.60), (0.79, 0.60, 0.285), (0.36, 0.33, 0.28)


class Cap(Texels):
    """The beret's texels. Where each lies follows from the texture's own layout, not from the triangles."""

    def surface(self):
        G, S = self.G, self.S
        uv = np.stack([self.x + 0.5, self.y + 0.5], 1) / S
        self.P, self.N, self.at = np.zeros((len(uv), 3)), np.zeros((len(uv), 3)), np.zeros((len(uv), 2))
        felt, strap, pin = self.pieces
        m = self.piece == 0
        d = (uv[m] - ROUND_UV[0]) * felt.end / ROUND_UV[1]
        self.at[m] = np.c_[np.minimum(np.hypot(*d.T), felt.end), np.degrees(np.arctan2(d[:, 0], -d[:, 1]))]
        self.P[m], self.N[m] = felt(*self.at[m].T)
        m = self.piece == 1
        u0, u1, v0, v1 = STRIP_UV
        cm = np.clip((v1 - uv[m, 1]) / (v1 - v0), 0, 1) * strap.cm[-1]
        self.at[m] = np.c_[np.interp(cm, strap.cm, strap.q), 180 + 360 * (uv[m, 0] - u0) / (u1 - u0)]
        self.P[m], self.N[m] = strap(*self.at[m].T)
        m = self.piece == 2
        q = (uv[m] - PIN_UV[0]) * [1, -1] * PIN["r"] * 1.08 / PIN_UV[1]
        self.at[m] = q
        P, F, r = pin(*q.T)
        out = r > 1.0                                                # its wall: a thin rim round the face
        side = unit(q[:, :1] * pin.side + q[:, 1:] * pin.up)
        self.P[m], self.N[m] = P - np.where(out, 0.12, 0)[:, None] * pin.n, np.where(out[:, None], side, F)

    def frames(self):
        G, t = self.G, self.G["tri"]
        ta = tangents(G["p"], G["n"], G["uv"], t)
        B = np.cross(G["n"], ta[:, :3]) * ta[:, 3:]
        self.basis = np.stack([unit(self.mix(ta[:, :3])), unit(self.mix(B)), unit(self.mix(G["n"]))], 1)
        A = G["p"]
        e1, e2 = A[t[:, 1]] - A[t[:, 0]], A[t[:, 2]] - A[t[:, 0]]
        d1, d2 = (G["uv"][t[:, 1]] - G["uv"][t[:, 0]]) * self.S, (G["uv"][t[:, 2]] - G["uv"][t[:, 0]]) * self.S
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]
        Pu, Pv = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det, (e2 * d1[:, :1] - e1 * d2[:, :1]) / det
        self.Pu, self.Pv = ((k / np.maximum((k ** 2).sum(1, keepdims=True), 1e-9))[self.t] for k in (Pu, Pv))


def shade_from(tx, felt, strap):
    """Light from the sky: from afar and from close by. The head keeps it off from below."""
    g = lambda P: (P.reshape(-1, 3), mesh.grid(*P.shape[:2]))
    parts = [g(felt(np.linspace(0.02, felt.end, 90)[:, None], np.linspace(0, 360, 217)[None])[0]), g(strap(np.linspace(0, 8, 25)[:, None], np.linspace(0, 360, 145)[None])[0]),
             (tx.G["p"], tx.G["tri"][tx.G["piece"][tx.G["tri"][:, 0]] == 2]), (HEAD.p, HEAD.tri)]
    V, T, n = [], [], 0
    for v, t in parts:
        V.append(v), T.append(t + n)
        n += len(v)
    V, T = np.concatenate(V), np.concatenate(T)
    return np.stack([light(tx.P, tx.N, V, T, *a, at=(tx.x, tx.y)) for a in ((72, 1.0, 16.0, 0.05), (40, 0.12, 2.2, 0.03))])


def wreath(x, y):
    """The badge's face, drawn 3.24 cm across: two laurel branches round a plain boss, tied below. No country's, nobody's rank."""
    r, h = np.hypot(x, y), np.zeros_like(x)
    for side in (1, -1):
        for i, t in enumerate(np.linspace(168, 26, 10)):
            a = np.radians(t)
            mid, way, out = np.array([side * np.sin(a), np.cos(a)]), np.array([-side * np.cos(a), np.sin(a)]), 1
            for out in (1, -1):
                k = np.radians(27) * out
                d = way * np.cos(k) + mid * np.sin(k)
                p = np.stack([x, y], -1) - mid * (1.13 + 0.12 * out) - d * 0.10
                u, v = p @ d, p @ np.array([-d[1], d[0]])
                long, wide = 0.27, 0.105
                w = wide * np.sqrt(np.clip(1 - (u / long) ** 2, 1e-6, None)) * (1 - 0.25 * u / long)
                leaf = np.where(np.abs(u) < long, np.clip(1 - (v / w) ** 2, 0, 1) ** 0.6, 0)
                h = np.maximum(h, leaf * 0.060 - 0.016 * bump(v, 0.016) * (leaf > 0.2))
        a = np.arctan2(side * x, y)                                  # the twig
        h = np.maximum(h, 0.034 * bump(r - 1.13, 0.035) * smooth(np.radians(18), np.radians(26), a))
    tie = np.maximum(bump(np.abs(y + 1.14) + 0.35 * np.abs(x), 0.10), bump(np.abs(np.abs(x) - 0.55 * (-0.98 - y)), 0.05) * smooth(-0.98, -1.06, y) * smooth(-1.44, -1.38, y))
    h = np.maximum(h, 0.062 * tie)
    boss = np.where(r < 0.60, 0.030 + 0.070 * np.clip(1 - (r / 0.60) ** 2, 0, 1) ** 0.8, 0)
    h = np.maximum(h, np.maximum(boss, 0.045 * bump(r - 0.69, 0.045)))
    rim = smooth(1.40, 1.46, r)
    h = np.maximum(h, 0.030 * rim)
    return h + 0.012 * rim * np.cos(np.arctan2(x, y) * 72)


def main(root, size, again=False):
    out = Path(root) / FOLDER
    G, felt, strap, pin = mesh.build()
    G["flat"] = G["rc"] = G["uv"]
    tx = Cap(G, (felt, strap, pin), size)
    wool, leather, metal = (tx.piece == i for i in range(3))
    px, rng = size / 1024, np.random.default_rng(5)
    n_ = lambda s: noise(tx, rng, s * px)
    s, a = tx.at.T
    flat = np.where(s > mesh.RIM, 2 * mesh.RIM - s, s)[None] * mesh.direction(a).T / 54 * 1024

    def f_(cm):
        """Unevenness of the felt, as big as `cm` on the cloth itself: on the texture it would be drawn out towards the band."""
        k = gaussian_filter(rng.standard_normal((1024, 1024)), cm / 54 * 1024, mode="wrap")
        return map_coordinates(k / k.std(), flat, order=1, mode="grid-wrap")
    print("%d texels, the triangles lie up to %.2f cm off the felt" % (len(tx.t), np.linalg.norm(tx.mix(G["p"]) - tx.P, axis=1)[wool & tx.inside[tx.y, tx.x]].max()))
    # ---- relief
    up = felt.end - s                                                # cm of felt above the band
    turn = np.radians(a)
    w = sum(k * np.sin(m * turn + f) for m, k, f in ((31, 1.0, 0.4), (47, 0.8, 2.1), (68, 0.7, 4.0), (19, 0.6, 1.0)))
    tuck = 0.022 * w * smooth(0.0, 0.5, up) * smooth(2.6, 0.6, up)   # the felt was a little wider than the leather it is sewn into
    h = np.where(wool, 0.007 * f_(0.60) + 0.0040 * f_(0.28) + 0.0022 * f_(0.10) + tuck, 0)
    q = np.interp(s, strap.q, strap.cm)
    top = strap.cm[-1] - q
    cm = turn * 9.6
    seam = np.abs((a - 180 + 180) % 360 - 180) * np.radians(1) * 9.6 # cm from the join at the back
    e = np.abs(top - 0.62)
    stitch = bump(e, 0.055) * (0.62 + 0.38 * np.cos(cm * 2 * np.pi / 0.30))
    h = np.where(leather, 0.0030 * n_(1.6) + 0.0032 * n_(5) + 0.004 * n_(18) - 0.026 * stitch - 0.05 * bump(seam, 0.06), h)
    face = np.zeros(len(h))
    small = PIN["r"] / 1.62
    face[metal] = small * wreath(*tx.at[metal].T / small)
    h = np.where(metal, face, h)
    F = tx.bend(tx.N, h)
    n = tx.tangent(F)
    xy = np.clip(np.where(n[:, 2:] < 0.05, unit(np.c_[n[:, :2], np.zeros(len(n))])[:, :2], n[:, :2]), -0.97, 0.97)
    save = lambda kind, a, how="DXT5": dds.save(str(out / ("%s_%s.dds" % (NAME, kind))), tx.spread(tx.image(np.clip(a, 0, 1))) * 255, how)
    save("normal", np.c_[xy[:, 0], xy[:, 0], np.full(len(n), -1.0), -xy[:, 1]] * 0.5 + 0.5)
    # ---- shade
    store = STORE + "/light_%d.npy" % size
    ao = np.load(store) if again else shade_from(tx, felt, strap)
    np.save(store, ao)
    far, near = tx.blur(ao[0], 2.4 * px), tx.blur(ao[1], 1.0 * px)
    c1, c2, c3 = (curvature(tx, F, k * px) for k in (1.2, 5, 14))
    relief = tx.blur(F, 2.0 * px) - tx.blur(F, 40 * px)
    lit = np.clip(relief @ unit(np.array([0, 0.80, -0.60])), -0.6, 0.6)
    ridge = np.clip(c1 / 3.0, 0, 1) * 0.35 + np.clip(c2 / 0.8, 0, 1) * 0.45
    valley = np.clip(-c1 / 3.0, 0, 1) * 0.35 + np.clip(-c2 / 0.7, 0, 1) * 0.45 + np.clip(-c3 / 0.35, 0, 1) * 0.25
    sky = 0.5 + 0.5 * tx.N[:, 1]                                     # the crown catches the light, the underside does not
    hand = 1 + 0.016 * f_(1.2) + 0.012 * f_(0.38) + 0.010 * f_(0.10)
    v = FELT * (0.26 + 0.74 * far ** 1.15) * (0.44 + 0.56 * near) * (0.80 + 0.22 * sky) * (1 - 0.34 * np.clip(valley, 0, 1)) * (1 + 0.34 * lit) * hand + 0.13 * ridge * (0.4 + 0.6 * near)
    v = v * (1 - 0.30 * bump(np.clip(up - 0.05, 0, None), 0.35))     # where the felt goes into the leather
    dusk = (1 - np.clip(v / FELT, 0, 1))[:, None]
    col = v[:, None] * (1 + dusk * np.array([0.05, -0.03, 0.05]))
    hide = 0.115 * (0.45 + 0.55 * far) * (0.40 + 0.60 * near) * (1 + 0.10 * n_(6) + 0.05 * n_(2)) * (1 - 0.55 * stitch) * (1 - 0.6 * bump(seam, 0.07)) + 0.035 * ridge
    hide = hide + 0.03 * bump(top - 0.28, 0.14)                      # rubbed bright along its upper edge
    lip = np.where(leather, np.clip((np.interp(mesh.LIP, strap.q, strap.cm) - q) / 0.3, 0, 1), 0)
    hide = hide * (1 - 0.5 * lip)                                    # inside there is only shadow
    col = np.where(leather[:, None], hide[:, None] * np.array([1.02, 0.98, 0.95]), col)
    deep = np.clip((tx.blur(face, 5 * px) - face) / 0.030 / small, 0, 1)
    brass = METAL * (1 - 0.72 * deep) * (0.35 + 0.65 * near) * (1 - 0.25 * np.clip(-c1 / 6, 0, 1)) + 0.08 * np.clip(c1 / 6, 0, 1)
    col = np.where(metal[:, None], brass[:, None] * (1 + deep[:, None] * np.array([0.0, -0.05, -0.12])), col)
    save("diffuse", col, "DXT1")
    rough = np.select([wool, leather], [0.90, 0.54 + 0.05 * n_(4) + 0.08 * (1 - near)], 0.64)      # the metal: smoother, its face is a white mirror from the side
    save("properties", np.c_[np.zeros(len(n)), np.select([wool, leather], [0.0, 0.05 * (1 - lip)], 0.42), np.where(metal, 1.0, 0.0), rough])
    save("masks", np.c_[wool, metal, 0 * wool, 0 * wool].astype(float))


# ---------------------------------------------------------------- the felt itself, its colours
def felt_tile(size=13.5, seed=4):
    """Fulled wool: short fibres lie every way, matted, with a little nap standing off them."""
    rng = np.random.default_rng(seed)
    f = lambda s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
    hair = np.zeros((N, N))
    k, m = 15000, 26
    t = np.linspace(-0.5, 0.5, m)
    long, a, bow = rng.uniform(9, 24, k), rng.uniform(0, np.pi, k), rng.normal(0, 5.0, k)
    x = rng.uniform(0, N, k)[:, None] + long[:, None] * t * np.cos(a)[:, None] - bow[:, None] * (4 * t * t) * np.sin(a)[:, None]
    y = rng.uniform(0, N, k)[:, None] + long[:, None] * t * np.sin(a)[:, None] + bow[:, None] * (4 * t * t) * np.cos(a)[:, None]
    np.add.at(hair, (y.round().astype(int).ravel() % N, x.round().astype(int).ravel() % N), np.repeat(rng.choice([-0.6, 1.0], k) * rng.uniform(0.4, 1, k), m))
    hair = gaussian_filter(hair, 0.75, mode="wrap")
    hair = np.clip((hair - hair.mean()) / hair.std(), -2.5, 2.5)
    h = 0.0012 * hair + 0.0020 * f(3.0) + 0.0040 * f(8.0)
    shade = NAP + 0.030 * hair + 0.018 * f(3.2) + 0.020 * f(9)
    return h, np.stack([shade, 0.03 + 0 * h, 0 * h, 0.90 + 0.02 * f(2)], -1)


def plain_dds(path, a):
    a = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    path.write_bytes(head + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def cloths(root):
    out = root / CLOTH
    out.mkdir(parents=True, exist_ok=True)
    h, p = felt_tile()
    d = 2 * 13.5 / N
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / d
    k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    save = lambda name, a: dds.save(str(out / name), np.clip(a, 0, 1) * 255, "DXT5")
    save("cwp_wool_felt_normal.dds", np.stack([-gx * k, -gx * k, np.ones_like(h), gy * k], -1) * 0.5 + 0.5)
    save("cwp_wool_felt_properties.dds", p)
    one = np.ones((N, N, 4))                                         # one colour, but as large as all the others: the game puts its patterns into one array
    save("cwp_one_colour_masks.dds", one * [1, 0, 0, 0])
    save("cwp_badge_metal_normal.dds", one * [0.5, 0.5, 1, 0.5])
    save("cwp_badge_metal_properties.dds", one * [1.0, 0.42, 1.0, 0.64])
    for c in COLOURS:
        rows = []
        for i, m in enumerate(METALS):
            old = 0.5 + 0.5 * np.sin(2.4 * i + 1.7 * len(c))         # 0 new .. 1 after some summers
            row = np.ones((16, 3))
            row[:4] = gam((lin(DYES[c][0]) * (1 - old) + lin(DYES[c][1]) * old) / (lin(FELT) * NAP))
            row[4:8] = gam(lin(m) / lin(METAL))
            rows.append(row)
        plain_dds(out / ("cwp_beret_%s_palette.dds" % c), np.array(rows))
    p = root / "gfx/portraits/accessory_variations/cwp_berets.txt"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text(), encoding="utf-8-sig", newline="\n")


def text():
    t = "# Colours of the beret in gfx/models/portraits/cwp_clothes/male_beret_01. Written by tools/3d/clothes/field/beret/paint.py.\n"
    t += "# r = felt, g = the badge's metal; one row of the palette is one combination of both.\n"
    t += "# b and a are not on the beret, but the game logs \"Could not find pattern []\" for a channel that is not named.\n"
    for n, a, b in (("wool_felt", "one_colour", "wool_felt"), ("badge_metal", "one_colour", "badge_metal")):
        t += f'\npattern_textures = {{\n\tname = "cwp_{n}"\n\tcolormask = "{CLOTH}/cwp_{a}_masks.dds"\n\tnormal = "{CLOTH}/cwp_{b}_normal.dds"\n\tproperties = "{CLOTH}/cwp_{b}_properties.dds"\n}}\n'
    t += '\npattern_layout = {\n\tname = "cwp_felt_layout"\n\tscale = { min = 0.25 max = 0.25 }\n\trotation = { min = 0 max = 0 }\n\toffset = { x = { min = 0 max = 0 } y = { min = 0 max = 0 } }\n}\n'
    for c in COLOURS:
        t += f'\nvariation = {{\n\tname = "cwp_beret_{c}"\n\n\tpattern = {{\n\t\tweight = 1\n\n\t\tr = {{ textures = "cwp_wool_felt" layout = "cwp_felt_layout" }}\n\t\tg = {{ textures = "cwp_badge_metal" layout = "cwp_felt_layout" }}\n\t\tb = {{ textures = "cwp_wool_felt" layout = "cwp_felt_layout" }}\n\t\ta = {{ textures = "cwp_wool_felt" layout = "cwp_felt_layout" }}\n\t}}\n'
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{CLOTH}/cwp_beret_{c}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    cloths(root)
    size = next((int(k) for k in sys.argv[2:] if k.isdigit()), 1024)
    main(root, size, "again" in sys.argv)
