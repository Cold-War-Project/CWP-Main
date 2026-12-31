"""Textures of a cap: seams and stitches, light, colours, and the masks for its cloth, band, piping and strap.

Masks: red = crown, green = band, blue = piping, alpha = strap or cord, buttons and badge, whose metal follows the uniform's, and the
black peak. Only enamel has colours of its own. Red is full everywhere else, under the other slots too: a texture's small levels are
packed in blocks of 4 x 4 with colours on one line, so cloth, piping and something without red in one block took a quarter of the dye
out of the cloth, and in the body-length cameras pale flecks lay along the piping.
"""
import numpy as np

import dds
from bake import Paint, Sheet, bump, curvature, noise, smooth
from dyes import WOOL
from embroidery import embroider
from export import tangents
from gameview import HEAD
from occlusion import light
from surface import unit
from patches import Apart
from texels import Texels

BRASS = np.array([0.80, 0.61, 0.29])                                 # only between enamel
RED, CREAM = np.array([0.50, 0.030, 0.030]), np.array([0.80, 0.77, 0.68])
GILT, ENAMELLED = np.array([0.86, 0.66, 0.34]), np.array([0.66, 0.040, 0.040])      # of the plain star


class CapTexels(Apart, Texels):
    """The cap's texels; it is never bent, so the shader's basis is the mesh's own."""

    def surface(self):
        """On a badge a texel's ring and spoke are found from its place on the plate: between the corners of a triangle at the middle
        the spokes run together, and a star came out as a whirl."""
        for i, p in enumerate(self.pieces):
            if p.stuff == "badge":
                m = np.nonzero(self.piece == i)[0]
                rings, spokes = p.xy[0].shape
                full = [np.pad(a, ((0, len(p.P) - rings), (0, 0)), mode="edge")[..., None] for a in p.xy]
                x, y = (self.mix(p.at(a, *self.G["rc"].T) * 1.0)[m, 0] for a in full)
                X, Y = p.xy[0][-1], p.xy[1][-1]                      # the outline, one point for each spoke
                a = np.unwrap(np.arctan2(Y, X))
                t = np.mod(np.arctan2(y, x) - a[0], 2 * np.pi) + a[0]
                c = np.interp(t, a, np.arange(spokes))
                r = np.hypot(x, y) / np.interp(t, a, np.hypot(X, Y)) * (rings - 1)
                self.rc[m] = np.where((self.rc[m, 0] < rings - 1.5)[:, None], np.c_[np.minimum(r, rings - 1), c], self.rc[m])
        super().surface()

    def frames(self):
        G = self.G
        ta = tangents(G["p"], G["n"], G["uv"], G["tri"])
        B = np.cross(G["n"], ta[:, :3]) * ta[:, 3:]
        self.basis = np.stack([unit(self.mix(a)) for a in (ta[:, :3], B, G["n"])], 1)
        t, A = G["tri"], G["p"]
        e1, e2 = A[t[:, 1]] - A[t[:, 0]], A[t[:, 2]] - A[t[:, 0]]
        d1, d2 = (G["uv"][t[:, 1]] - G["uv"][t[:, 0]]) * self.S, (G["uv"][t[:, 2]] - G["uv"][t[:, 0]]) * self.S
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]
        Pu, Pv = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det, (e2 * d1[:, :1] - e1 * d2[:, :1]) / det
        self.Pu = (Pu / np.maximum((Pu ** 2).sum(1, keepdims=True), 1e-9))[self.t]
        self.Pv = (Pv / np.maximum((Pv ** 2).sum(1, keepdims=True), 1e-9))[self.t]


def row(p, r):
    """A line along one row of a piece."""
    n = p.P.shape[1]
    return np.stack([np.full(n // 3 + 1, float(r)), np.linspace(0, n - 1, n // 3 + 1)], 1)


def column(p, c):
    n = p.P.shape[0]
    return np.stack([np.linspace(0, n - 1, n), np.full(n, float(c))], 1)


def sew(P, cap):
    """Seams, stitches, piping, the strap's keepers and the cord's twist."""
    n = len(P.tx.t)
    P.piping, P.inner, P.gold = np.zeros(n), np.zeros(n), np.zeros(n)
    w = cap.welt
    for tag in ("front", "back"):
        s = P.sheet["side_" + tag]
        last = len(s.p.P) - 1
        for c in () if cap.embroidered else (0, s.p.P.shape[1] - 1):      # a kepi's seams lie under its braid
            P.groove(s, column(s.p, c), 0.08, 0.05, 0.30)
        d = s.line(row(s.p, last))[0]
        P.dark[s.m] += 0.55 * bump(d - w * 1.25, 0.09)
        P.h[s.m] -= 0.05 * bump(d - w * 1.25, 0.09)
        for gap in () if cap.embroidered else (0.62, 1.15):
            P.stitches(s, row(s.p, last), gap, 0.35, 0.022)
        P.piping[s.m] = smooth(w * 1.25, w * 0.95, d) if cap.piped else 0
        d = s.line(row(s.p, 0))[0]
        P.dark[s.m] += 0.40 * bump(d, 0.10)
        s = P.sheet["band_" + tag]
        for c in () if cap.embroidered else (0, s.p.P.shape[1] - 1):
            P.groove(s, column(s.p, c), 0.08, 0.05, 0.30)
        last = len(s.p.P) - 1
        P.inner[s.m] = smooth(s.p.inside + 0.8, s.p.inside - 0.8, s.r)
        for r in (last, s.p.inside + 6):                             # the band's upper and lower edge: a cord on piped caps, else a turned edge
            d = s.line(row(s.p, r))[0]
            if cap.piped:
                P.piping[s.m] = np.maximum(P.piping[s.m], smooth(0.24, 0.17, d))
                P.h[s.m] += 0.12 * np.sqrt(np.clip(1 - (d / 0.22) ** 2, 0, 1))
                P.dark[s.m] += 0.45 * bump(d - 0.25, 0.06)
            elif not cap.embroidered:
                P.stitches(s, row(s.p, r), 0.30, 0.30, 0.018)
    s = P.sheet["top"]
    d = s.line(row(s.p, len(s.p.P) - 1), big=9.0)[0]
    P.dark[s.m] += 0.55 * bump(d - w * 1.25, 0.09)
    P.h[s.m] -= 0.05 * bump(d - w * 1.25, 0.09)
    if not cap.embroidered:
        P.stitches(s, row(s.p, len(s.p.P) - 1), 0.62, 0.35, 0.022)
    P.piping[s.m] = smooth(w * 1.25, w * 0.95, d) if cap.piped else 0
    s = P.sheet["peak"]
    d = s.line(row(s.p, 45))[0]
    P.h[s.m] -= 0.03 * bump(d - 0.42, 0.06)
    P.dark[s.m] += 0.25 * bump(d - 0.42, 0.05)
    for i in (i for i, p in enumerate(P.tx.pieces) if p.stuff == "strap"):
        s = Sheet(P.tx, i)
        u, v = s.c / (s.p.P.shape[1] - 1) * 2 - 1, s.r / (s.p.P.shape[0] - 1) * 2 - 1
        long = s.p.cap.half * np.radians(s.p.cap.strap[0])
        if s.p.cap.corded:                                           # two twisted cords side by side
            k = np.abs(v) * 2 - 1
            P.h[s.m] += 0.10 * np.sqrt(np.clip(1 - k * k, 0, 1)) + 0.030 * np.cos(2 * np.pi * (u * long / 0.36 + 0.5 * k * np.sign(v)))
            P.dark[s.m] += 0.55 * bump(v, 0.10) + 0.22 * (0.5 - 0.5 * np.cos(2 * np.pi * (u * long / 0.36 + 0.5 * k * np.sign(v)))) ** 2
        else:                                                        # flat, its edges raised; two keepers
            P.h[s.m] += 0.03 * bump(np.abs(v) - 0.78, 0.09)
            for at in (-0.62, 0.62):
                q = np.abs(u - at) * long
                P.h[s.m] += 0.09 * smooth(0.34, 0.26, q)
                P.dark[s.m] += 0.45 * bump(q - 0.38, 0.06)
    for k in "lr":
        s = P.sheet["button_" + k]
        d = np.hypot(*(s.q - s.place([[0, 0]])[0]).T) / cap.button
        P.h[s.m] += 0.02 * bump(d - 0.80, 0.04) + 0.03 * smooth(0.55, 0.35, d)
        P.dark[s.m] += 0.30 * bump(d - 0.86, 0.05)
    if cap.embroidered:
        embroider(P, cap, column, row)


def shading(tx, ps, versions):
    """Light from the whole sky, from afar and from close by. Pieces that a version changes for others see their own mesh about them. What
    all versions share does not see them, but for the strap, which always lies in the same place: another badge would leave its shade."""
    far, near = np.zeros((2, len(tx.t)))
    changed = {n for v in versions for n in v.instead}
    first = [p for p in ps if p.of is None]
    for own, about in ((lambda p: p.of is None and p.name not in changed, [p for p in first if p.name not in changed or p.stuff == "strap"]),
                       (lambda p: p.of is None and p.name in changed, first),
                       *((lambda p, v=v: p.of is v, [p for p in ps if p.of is v or p.of is None and p.name not in v.instead]) for v in versions)):
        m = np.isin(tx.piece, [i for i, p in enumerate(ps) if own(p)])
        if m.any():
            far[m], near[m] = around(tx, m, about)
    return far, near


def around(tx, m, ps):
    """The same for some texels, with the head and these pieces about them."""
    V, T, n = [HEAD.p], [HEAD.tri], len(HEAD.p)
    for p in ps:
        g = p.P[::3, ::4] if min(p.P.shape[:2]) > 24 else p.P
        r, c = g.shape[:2]
        i = np.arange(r * c).reshape(r, c) + n
        q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        V.append(g.reshape(-1, 3)), T.append(np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        n += r * c
    V, T = np.concatenate(V), np.concatenate(T)
    at = tx.x[m], tx.y[m]
    return light(tx.P[m], tx.N[m], V, T, at=at), light(tx.P[m], tx.N[m], V, T, 80, 0.25, 2.6, 0.05, at)


def main(cap, ps, G, size, out):
    tx = CapTexels(G, ps, size)
    px = size / 512
    stuff = np.array([p.stuff for p in ps])[tx.piece]
    P = Paint(tx)
    sew(P, cap)
    crown, band, peak, leather, strap, metal, badge = (stuff == k for k in ("crown", "band", "peak", "leather", "strap", "metal", "badge"))
    rng = np.random.default_rng(11)
    nap = np.where(crown | band, np.where(np.array([p.name == "top" for p in ps])[tx.piece], 0.5, 1.0), 0)      # the top lies in raking light from behind: there it soon looks grainy
    P.h += nap * (0.005 * noise(tx, rng, 3 * px) + 0.008 * noise(tx, rng, 8 * px) + 0.016 * noise(tx, rng, 22 * px))
    N = tx.bend(tx.N, P.h)
    t = tx.tangent(N)
    far, near = shading(tx, ps, cap.versions)
    far, near = tx.blur(far, 1.2 * px), tx.blur(near, 0.6 * px)
    xy = np.clip(np.where(t[:, 2:] < 0.05, unit(np.c_[t[:, :2], np.zeros(len(t))])[:, :2], t[:, :2]), -0.97, 0.97)
    save = lambda name, a, kind: dds.save(str(out / (cap.name + "_%s.dds" % name)), tx.spread(tx.image(np.clip(a, 0, 1))) * 255, kind)
    dds.save(str(out / (cap.name + "_normal.dds")), (tx.spread(tx.image(np.c_[xy[:, 0], xy[:, 0], np.full(len(t), -1.0), -xy[:, 1]])) * 0.5 + 0.5) * 255, "DXT5")
    # painted shade, as on the uniforms
    c1, c2, c3 = (curvature(tx, N, k * px) for k in (0.8, 2.5, 7))
    ridge = np.clip(c1 / 3.0, 0, 1) * 0.55 + np.clip(c2 / 0.7, 0, 1) * 0.45
    valley = np.clip(-c1 / 3.0, 0, 1) * 0.40 + np.clip(-c2 / 0.7, 0, 1) * 0.35 + np.clip(-c3 / 0.35, 0, 1) * 0.30
    relief = tx.blur(N, 1.2 * px) - tx.blur(N, 16 * px)
    lit = np.clip(relief @ unit(np.array([0, 0.80, -0.60])), -0.6, 0.6)
    dark = 1 - np.clip(P.dark, 0, 0.85)
    hand = 1 + 0.018 * noise(tx, rng, 9 * px) + 0.014 * noise(tx, rng, 2.5 * px)
    shade = (0.16 + 0.84 * far ** 1.25) * (0.42 + 0.58 * near ** 1.1) * (1 - 0.42 * np.clip(valley, 0, 1)) * (1 + 0.42 * lit) * dark * hand
    v = np.clip(WOOL * shade + 0.16 * ridge * (0.35 + 0.65 * near), 0.02, 0.98)
    dusk = (1 - np.clip(v / WOOL, 0, 1))[:, None]
    col = v[:, None] * (1 + dusk * np.array([0.05, -0.05, 0.08]))
    soft = ((0.35 + 0.65 * far) * (0.45 + 0.55 * near) * dark)[:, None]
    gilt = np.clip((0.30 + 0.70 * near) * (0.60 + 0.40 * far) * (1 - 0.50 * valley) * dark + 0.18 * ridge, 0.02, 1.1)[:, None]
    worn = np.clip(ridge, 0, 1)[:, None]
    col = np.where((peak | leather)[:, None], 0.55 * (0.45 + 0.55 * soft) + 0.39 * worn, col)      # its black comes from the palette
    inner = (P.inner * band)[:, None]
    col = col * (1 - inner) + 0.35 * soft * inner                    # the lining: the band's colour, much darker
    col = np.where((strap | metal)[:, None], np.clip(0.86 * gilt, 0, 1), col)
    metalness, rough, spec = (metal | badge).astype(float), np.select([crown | band, peak, leather, strap, metal | badge], [0.80, 0.13, 0.45, 0.42, 0.36]), np.select([peak, leather, strap, metal | badge], [0.24, 0.30, 0.5, 0.5])      # patent leather: black, its reflections faint but sharp, as on vanilla's
    dyed = (strap | metal | peak | leather).astype(float)
    gold = P.gold                                                    # wire, a little rougher than metal
    col = col + (np.clip(0.86 * gilt, 0, 1) - col) * gold[:, None]
    metalness, rough, spec, dyed = metalness + (1 - metalness) * gold, rough + (0.42 - rough) * gold, spec + (0.5 - spec) * gold, np.maximum(dyed, gold)
    cloth = np.ones(len(t))
    for i in (i for i, q in enumerate(ps) if q.stuff == "badge"):     # metal, with enamel where the badge's maker says so
        p, m = ps[i], np.nonzero(tx.piece == i)[0]
        x, y, z = (p.at(np.pad(a, ((0, 2), (0, 0)), mode="edge")[..., None], *tx.rc[m].T)[..., 0] for a in (*p.xy, p.relief))
        gilt[m] *= 0.60 + 0.40 * smooth(0.05, 0.17, z)[:, None]      # the ground between the raised parts has darkened
        if hasattr(p, "lines"):                                      # so have the lines pressed into it
            gilt[m] *= p.at(np.pad(p.lines, ((0, 2), (0, 0)), mode="edge")[..., None], *tx.rc[m].T)
        if getattr(p, "stripe", "") == "star":                       # so small that brass and enamel have to blend: all its colours are painted, its stripe of the palette is white
            col[m] = np.clip((GILT + (ENAMELLED - GILT) * star(p.cap, x, y)[:, None]) * gilt[m], 0, 1)
            dyed[m] = 1
            continue
        dye = np.full((len(m), 3), 0.86)
        enamel = np.zeros(len(m))
        for colour, on in ENAMEL.get(getattr(p, "enamel", ""), lambda *a: ())(p.cap, x, y):
            dye = dye * (1 - on[:, None]) + np.array(colour) * on[:, None]
            enamel = np.maximum(enamel, np.clip(2 * on - 1, 0, 1))      # the metal reaches a little under the colour, or a pale line runs between them
        col[m], dyed[m], cloth[m] = np.clip(dye * gilt[m], 0, 1), 1 - enamel, 1 - enamel
        metalness[m], rough[m], spec[m] = 1 - enamel, rough[m] - 0.12 * enamel, spec[m] - 0.34 * enamel      # glass: a small sharp gleam, the colour stays clear
    save("diffuse", col, "DXT1")
    save("properties", np.c_[0 * rough, spec, metalness, rough], "DXT5")
    pipe = P.piping * (crown | band) * (1 - inner[:, 0])
    save("masks", np.c_[cloth, band, pipe, dyed], "DXT5")            # the shader lays the slots over each other in this order: each stays whole under the next
    print("painted at %d" % size)


def cockade(cap, x, y):
    from forms import star_form
    _, wide, high = cap.badge
    q = np.hypot(x / wide, y / high)
    e, _ = star_form(x, y - 0.02, 0.98 * wide * 0.62)
    return (CREAM, smooth(0.60, 0.55, q)), (BRASS, smooth(-0.09, -0.05, e)), (RED, smooth(0.0, 0.03, e))


def star(cap, x, y):
    """The plain star's share of enamel."""
    from forms import star_form, tools
    e, _ = star_form(x, y, cap.badge[1])
    return smooth(0.07, 0.14, e) * smooth(0.35, 0.05, tools(x, y + 0.05, 0.38))


ENAMEL = dict(cockade=cockade)
