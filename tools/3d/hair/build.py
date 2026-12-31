"""Builds a cut: mesh, textures, .asset.   python build.py CUT [MOD_ROOT]      (about ten seconds)"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from skull import HEAD, C, angles, normal, radius, surface, unit
from cap import SHARE as cap_share, cap
from hairform import Form
from kinds import shade as shade_of
from locks import strips, upright
from paint import BIG, SIZE, Sheet
from export import tangents
import dds as ddsfile
import pdxdata

MOD = Path(__file__).resolve().parents[3]
FOLDER = "gfx/models/portraits/cwp_hair"

# places on the texture, final pixels
CAPS = (174, 0, 512, 338)
ROWS = dict(long=[(1 + 43 * i, 1, 43 + 43 * i, 213) for i in range(4)],
            mid=[(1 + 43 * i, 217, 43 + 43 * i, 363) for i in range(4)],
            short=[(1 + 43 * i, 367, 43 + 43 * i, 511) for i in range(3)],
            wisp=[(130 + 22 * i, 367, 150 + 22 * i, 511) for i in range(2)],
            big=[(176 + 56 * i, 342, 231 + 56 * i, 511) for i in range(6)])


def weights(d):
    """Bones of the skin under the hair: the mean of the nearest points of the head, without the ears."""
    q = unit(HEAD.p - C)
    r = np.linalg.norm(HEAD.p - C, axis=1)
    ok = np.abs(r - radius(q)) < 0.35
    P, ix, w = HEAD.p[ok], HEAD.ix[ok], np.where(HEAD.ix[ok] < 0, 0, HEAD.w[ok])
    dist, near = cKDTree(P).query(surface(d), 6)
    full = np.zeros((len(P), len(HEAD.bones)))
    np.add.at(full, (np.arange(len(P))[:, None], np.clip(ix, 0, None)), w)
    k = 1 / (dist + 0.15) ** 2
    k /= k.sum(1, keepdims=True)
    W = (full[near] * k[..., None]).sum(1)
    top = np.argsort(-W, 1)[:, :4]
    v = np.take_along_axis(W, top, 1)
    v = np.where(v > 1e-4, v, 0)
    return np.where(v > 0, top, -1), v / v.sum(1, keepdims=True)


def write_mesh(path, shape, G, base=None, textures=None):
    """base: name of the mesh whose textures a shape file (no bones of its own) names"""
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    m = root.add("object").add(shape)
    g = m.add("mesh")
    for key, kind, a in (("p", "f", G["p"]), ("n", "f", G["n"]), ("ta", "f", tangents(G["p"], G["n"], G["uv"], G["tri"])), ("u0", "f", G["uv"]), ("tri", "i", G["tri"])):
        g.set(key, kind, np.asarray(a).ravel().tolist())
    lo, hi = G["p"].min(0), G["p"].max(0)
    c = (lo + hi) / 2
    g.set("boundingsphere", "f", [*c.tolist(), float(np.linalg.norm(G["p"] - c, axis=1).max())])
    g.add("aabb").set("min", "f", lo.tolist()).set("max", "f", hi.tolist())
    n = base or textures or shape[:-5]
    g.add("material").set("shader", "s", ["portrait_hair"]).set("diff", "s", [n + "_diffuse.dds"]).set("n", "s", [n + "_normal.dds"]).set("spec", "s", [n + "_properties.dds"])
    if base:
        root.add("locator")
        return Path(path).write_bytes(pdxdata.serialise(root))
    g.add("skin").set("bones", "i", [4]).set("ix", "i", G["ix"].ravel().tolist()).set("w", "f", G["w"].ravel().tolist())
    sk = m.add("skeleton")
    for i, b in enumerate(HEAD.skeleton.c):
        # as in most of vanilla's head attachments (docs/agents/areas/hair.md)
        q = sk.add("male_head_rig_01:" + b.name.split(":")[-1]).set("ix", "i", [i])
        if "pa" in b.p:
            q.set("pa", "i", [int(b.p["pa"][0])])
        q.set("tx", "f", np.asarray(b.p["tx"]).ravel().tolist())
    root.add("locator")
    Path(path).write_bytes(pdxdata.serialise(root))


# height above the skull that a low hat leaves: (elevation, cm)
HAT = [(-20, 9), (-8, 0.8), (0, 0.42), (10, 0.26), (22, 0.17), (90, 0.10)]


def under_hat(G, first, room=HAT):
    """The same hair pressed flat above the ears, for low hats (tag cap1). Locks right under the crown go; triangles before
    `first` are the closed cap and stay. Textures and bones as before."""
    d = unit(G["p"] - C)
    el = angles(d)[1]
    most = np.interp(el, *zip(*room))
    lock = np.arange(len(el)) >= G["tri"][:first].max() + 1
    most = most + 0.04 * lock                                 # locks stay above the cap
    h = np.linalg.norm(G["p"] - C, axis=1) - radius(d)
    new = np.minimum(h, most * (1 - 0.35 * np.exp(-np.maximum(h, 0) / most)))
    flat = np.clip((h - new) / 0.5, 0, 1)[:, None]
    p, n = G["p"] + d * (new - h)[:, None], unit(G["n"] * (1 - flat) + normal(d) * flat)
    t = G["tri"]
    keep = (np.arange(len(t)) < first) | (el[t].min(1) < 36)
    t = t[keep]
    used = np.unique(t)
    at = np.full(len(p), -1)
    at[used] = np.arange(len(used))
    t = at[t]
    a = {**{k: v[used] for k, v in G.items() if k != "tri"}, "p": p[used], "n": n[used]}
    face = np.cross(a["p"][t[:, 1]] - a["p"][t[:, 0]], a["p"][t[:, 2]] - a["p"][t[:, 0]])
    turned = (face * a["n"][t].mean(1)).sum(1) < 0            # a lock folded over by the pressing
    a["n"] = a["n"].copy()
    t[turned] = t[turned][:, ::-1]
    return {**a, "tri": t}


ASSET = '''# Original model of the Cold War Project (tools/3d/hair).
pdxmesh = {
	name = "%(n)s_mesh"
	file = "%(n)s.mesh"

	meshsettings = {
		name = "%(n)sShape"
		index = 0
		texture_diffuse = "%(n)s_diffuse.dds"
		texture_normal = "%(n)s_normal.dds"
		texture_specular = "%(n)s_properties.dds"
		shader = "portrait_hair"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}
}

entity = {
	name = "%(n)s_entity"
	pdxmesh = "%(n)s_mesh"

	game_data = {
		portrait_entity_user_data = {
			color_mask_remap_interval = {
				interval = { 0.0 1.0 }
			}
		}
	}
}
'''


def build(cut, mod=MOD):
    f = Form(cut)
    k = f.cut
    rng = np.random.default_rng(getattr(k, "SEED", 1))
    # ---- cap
    d, p, tri, q = cap(f)
    SHARE = getattr(k, "SHARE", cap_share)
    f._unroll(SHARE)
    e = f.unroll(q)
    lo, hi = e.min(0), e.max(0)
    own = getattr(k, "ROWS", {})                             # a cut with few locks gives the cap more of the texture
    CAP = getattr(k, "CAP", CAPS)
    x0, y0, x1, y1 = CAP
    scale = min((x1 - x0 - 4) / (hi[0] - lo[0]), (y1 - y0 - 4) / (hi[1] - lo[1]))
    mid = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    place = lambda a: (f.unroll(a) - (lo + hi) / 2) * [scale, -scale] + mid
    parts = [dict(p=p, n=f.shell_normal(d, SHARE), tri=tri, uv=place(q) / SIZE, d=d)]
    # ---- locks
    told = ["cap %d" % len(tri)]
    covered = []
    for kind in k.LOCKS:
        r = np.concatenate([w(f, rng) for w in kind["roots"]])
        r = r[f.inside(r) > (-99 if kind["row"] == "wisp" else 0.03)]
        s = (upright if kind.get("stand") else strips)(f, r, kind, rng)
        cells = np.array(own.get(kind["row"]) or ROWS[kind["row"]], float)
        c = cells[rng.integers(len(cells), size=s["count"])][s["lock"]]
        uv = np.stack([c[:, 0] + s["x"] * (c[:, 2] - c[:, 0]), c[:, 1] + s["y"] * (c[:, 3] - c[:, 1])], 1) / SIZE
        parts.append(dict(p=s["p"], n=s["n"], tri=s["tri"], uv=uv, d=s["d"]))
        told.append("%s %d (%d)" % (kind["name"], len(s["tri"]), s["count"]))
        covered.append(s["p"])
    o, T = 0, []
    for a in parts:
        T.append(a["tri"] + o)
        o += len(a["p"])
    G = {n: np.concatenate([a[n] for a in parts]) for n in ("p", "n", "uv", "d")}
    G["tri"] = np.concatenate(T)
    if getattr(k, "MIRROR", False):                          # drawn with the parting on his left, worn on his right
        for n in "pnd":
            G[n] = G[n] * [-1, 1, 1]
        G["tri"] = G["tri"][:, ::-1]
    G["ix"], G["w"] = weights(G["d"])
    # the shader turns the normal of a back face round: the wrong winding lights the hair from inside
    t = G["tri"]
    face = np.cross(G["p"][t[:, 1]] - G["p"][t[:, 0]], G["p"][t[:, 2]] - G["p"][t[:, 0]])
    wrong = ((face * G["n"][t].mean(1)).sum(1) < 0).mean()
    assert wrong < 0.02, "%.1f %% of the triangles are wound against their normals" % (100 * wrong)
    # ---- textures
    s = Sheet()
    for row in dict.fromkeys(a["row"] for a in k.LOCKS) if own else ROWS:
        cells = own.get(row) or ROWS[row]
        for i, c in enumerate(cells):                        # light and dark locks lie side by side
            s.lock(c, k.STRANDS[row], rng, 1 if row == "wisp" else getattr(k, "TONES", (1.10, 0.84, 1.0))[i % 3])
    s.comb(f, place, scale, CAP, shade_of(f), rng, getattr(k, "HAIRS", 12000))
    n = SIZE * BIG
    gy, gx = np.mgrid[CAP[1] * BIG:CAP[3] * BIG:2, CAP[0] * BIG:CAP[2] * BIG:2]
    plane = (np.stack([gx, gy], -1) / BIG - mid) * [1 / scale, -1 / scale] + (lo + hi) / 2
    dd = f.round(f.unroll(plane, True))
    ins = f.inside(dd)
    shade = shade_of(f)(dd) * getattr(k, "GROUND", 0.36)
    wob = np.random.default_rng(5).normal(size=ins.shape)
    from scipy.ndimage import gaussian_filter
    wob = gaussian_filter(wob, 3) * 6
    m = ins > (f.fringe(dd) if hasattr(k, "FRINGE") else 0.34) + 0.16 * wob
    if f.part is not None:
        r, _, past = f.parting(dd)
        m &= (r > k.PART_WIDE * (1.0 + 0.5 * wob)) | (past > 0)
    M, S = np.zeros((n, n), bool), np.zeros((n, n))
    up = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1)
    M[CAP[1] * BIG:CAP[3] * BIG, CAP[0] * BIG:CAP[2] * BIG] = up(m)
    S[CAP[1] * BIG:CAP[3] * BIG, CAP[0] * BIG:CAP[2] * BIG] = up(shade)
    s.fill(M, S)
    dif, nor, pro = s.finish(**getattr(k, "GLOSS", {}))
    # ---- files
    out = Path(mod) / FOLDER / f.name.removeprefix("cwp_")
    out.mkdir(parents=True, exist_ok=True)
    write_mesh(out / (f.name + ".mesh"), f.name + "Shape", G)
    for key, im in (("diffuse", dif), ("normal", nor), ("properties", pro)):
        ddsfile.save(out / ("%s_%s.dds" % (f.name, key)), im, "DXT5")
    H = under_hat(G, len(tri), getattr(k, "HAT", HAT))
    write_mesh(out / (f.name + "_cap1.mesh"), f.name + "_cap1Shape", H, textures=f.name)
    low = (ASSET % dict(n=f.name + "_cap1")).split("\n", 1)[1]
    for key in ("diffuse", "normal", "properties"):
        low = low.replace("_cap1_%s.dds" % key, "_%s.dds" % key)
    print("under low hats: %d triangles" % len(H["tri"]))
    (out / (f.name + ".asset")).write_text(ASSET % dict(n=f.name) + "\n" + low, encoding="utf-8-sig", newline="\n")
    print("%d points, %d triangles: %s" % (len(G["p"]), len(G["tri"]), ", ".join(told)))
    return G


if __name__ == "__main__":
    build(sys.argv[1], *(sys.argv[2:3]))
