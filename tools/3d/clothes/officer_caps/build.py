"""Builds an officer's cap from its shapes (forms.py): pieces, game mesh, texture layout, textures and the files the game loads.

    python3 build.py west MOD_ROOT [size]            west, soviet, kepi

A cap is one stiff thing on the head's bone, in the space of the head mesh; it has no body shapes, like the game's own. Pieces are
grids as in the suits' pieces.py, so layout and painting tools are the suits'. All versions of a cap (forms.py) share one texture sheet:
it holds the pieces of all of them, and each version's mesh takes those it needs.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:1] = [str(HERE), str(HERE.parent / "officer_shared"), str(HERE.parent), str(HERE.parent.parent)]

import numpy as np                                                   # noqa: E402
from scipy.spatial import cKDTree                                    # noqa: E402

import forms                                                         # noqa: E402
import paint                                                         # noqa: E402
import pdxdata                                                       # noqa: E402
from export import tangents                                          # noqa: E402
from gamemesh import CM_PER_REPEAT, charts, points                   # noqa: E402
from gameview import HEAD                                            # noqa: E402
from layout import packed, stretch, turned                           # noqa: E402
from officer_parts import dome                                       # noqa: E402
from pieces import Piece, lines                                      # noqa: E402
from surface import grid_normals, unit                               # noqa: E402

FOLDER = "gfx/models/portraits/cwp_clothes/%s"
SIDE = np.radians(97)                                                # where front and back half of band and crown meet: behind the strap's buttons
FRONT, BACK = np.linspace(0, 220, 19), np.linspace(0, 220, 14)       # columns of the game mesh in either half
STRIPE = dict(peak=1 / 8, leather=1 / 8, star=3 / 8, strap=5 / 8, metal=7 / 8, badge=7 / 8)      # where in the trimmings' pattern each lies (colours.py): its colour and stuff come from there
GAP = 4                                                              # cells between two pieces on the texture sheet, each 1/256 of its width: enough for the levels that the body-length cameras use
BONE = [b.name.split(":")[-1] for b in HEAD.skeleton.c].index("bn_h_head")
RIG = "male_head_rig_01:"                                            # before every bone's name, as in most of vanilla's headgear and nearly all of its hair


def around(front, n):
    """Angles of the front or the back half, from the wearer's right to the left (front) and on round the back."""
    return np.linspace(-SIDE, SIDE, n) if front else np.linspace(SIDE, 2 * np.pi - SIDE, n)


def sheet(name, kind, P, rows, cols, out=None, dense=1.0, **more):
    """A piece from a grid of points; out: a direction or a point's away-ness that says which side is seen."""
    ring = np.abs(P[:, 0] - P[:, -1]).max() < 1e-6                   # a disc closes: its first and last column are the same line
    n = grid_normals(np.concatenate([P[:, -3:-1], P, P[:, 1:3]], 1))[:, 2:-2] if ring else grid_normals(P)
    way = P - np.array([0, 52.0, 0]) if out is None else np.broadcast_to(np.asarray(out, float), P.shape)
    flip = 1 if np.nansum(n * way) > 0 else -1
    return Piece(name, kind, P, n * flip, None, rows, cols, K=1, flip=flip, side=0, dense=dense, **more)


def pieces(cap):
    out = []
    # band: from inside, where it leans in to the head, round its lower edge and up
    way = np.array([(-1.9, 1.9), (-0.95, 0.75), (-0.42, 0.10), (-0.30, 0.0), (-0.14, -0.05), (0.0, 0.03), (0.05, 0.16), (0.05, 0.40), (0.02, 2.2), (0.0, cap.band)])
    a = np.r_[0, np.cumsum(np.hypot(*np.diff(way, axis=0).T))]
    s = np.linspace(0, a[-1], 72)
    off, h = np.interp(s, a, way[:, 0]), np.interp(s, a, way[:, 1])
    row = lambda i: float(np.interp(np.interp(i, np.arange(len(a)), a), s, np.arange(72)))
    for front, tag in ((True, "front"), (False, "back")):
        t = around(front, 221)
        P = np.stack([cap.band_at(t, v / cap.band, o) for o, v in zip(off, h)])
        out.append(sheet("band_" + tag, "band", P, [0, row(1), row(2.6), row(5), row(7), 71], FRONT if front else BACK, dense=1.45 if cap.embroidered else 1.0, inside=row(4)))
    # crown: its side in two halves, its top; the welt between them stands out as a cord
    S, side = cap.profile()
    m = S.shape[1]
    cm = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=1), axis=2).mean(0))]
    rim = cm[side - 1]
    cord = cap.welt * np.sqrt(np.clip(1 - ((cm - rim) / (cap.welt * 1.15)) ** 2, 0, 1))
    seam = 0.10 * np.exp(-(cm / 0.35) ** 2)                          # over the band the cloth starts with a small roll
    edge = []
    for front, tag in ((True, "front"), (False, "back")):
        t = around(front, 221)
        i = np.interp(np.linspace(0, rim, 90), cm, np.arange(m))
        T, I = np.meshgrid(t, i)
        P = cap.on_sheet(T, I)
        n = grid_normals(P)
        n *= np.sign(np.nansum(n * (P - [0, 52, 0])))
        P = P + n * (np.interp(i, np.arange(m), cord + seam)[:, None] + cap.slack(T, np.linspace(0, 1, 90)[:, None], front))[..., None]
        P[0] = cap.band_at(t, 1.0, -0.06)
        edge.append(P[-1])
        at = lambda c: float(np.interp(c, np.linspace(0, rim, 90), np.arange(90)))
        out.append(sheet("side_" + tag, "crown", P, [0, at(0.28), at(0.40 * rim), at(0.77 * rim), at(rim - 0.45), 89], FRONT if front else BACK, dense=1.0))
    t = SIDE + np.linspace(0, 2 * np.pi, 257)
    far = cm[-1] - rim
    r = np.r_[np.linspace(0, 1.2, 14)[:-1], np.linspace(1.2, far, 70)]
    T, I = np.meshgrid(t, np.interp(rim + r, cm, np.arange(m)))
    P = cap.on_sheet(T, I)
    n = grid_normals(P)
    n *= np.sign(np.nansum(n * [0, 1, 0]))
    P = P + n * (np.interp(I[:, :1], np.arange(m), cord) + cap.slack_top(T, (r / far)[:, None]))[..., None]
    a = np.r_[around(False, 221), around(True, 221)[1:] + 2 * np.pi]
    E = np.concatenate([edge[1], edge[0][1:]])
    E = np.stack([np.interp(t, a, E[:, i]) for i in range(3)], -1)      # it begins where the side ends: the cord between them stands out along either's own normal, and on a kepi these are square to each other
    P = P + np.exp(-(r / 0.22) ** 2)[:, None, None] * (E - P[0])
    P[-1] = P[-1].mean(0)
    at = lambda c: len(r) - 1 - float(np.interp(c, r, np.arange(len(r))))      # rings count from the middle outwards
    spokes = np.r_[(2 * np.pi - 2 * SIDE) * BACK / 220, 2 * np.pi - 2 * SIDE + 2 * SIDE * FRONT[1:] / 220] / (2 * np.pi) * 256      # where the side has its columns, so that nothing gapes
    out.append(sheet("top", "crown", P[::-1], [0, *(at(c) for c in cap.rings), len(r) - 1], spokes, out=[0, 1, 0], dense=0.62, disc=np.array([0, 1.0, 0])))
    # peak: the upper side goes round its edge, the underside is a piece of its own
    u = np.linspace(-1, 1, 161)
    u = np.sign(u) * (1 - (1 - np.abs(u)) ** 1.25)                   # closer together at the ends, where its edge turns
    v = np.linspace(0, 1, 46)
    U, V = np.meshgrid(u, v)
    bead = 0.05 * np.exp(-((1 - V) * cap.peak[1] / 0.30) ** 4)       # the bound edge
    P = cap.peak_at(U, V, -bead)
    thick = 0.26
    edge = [cap.peak_at(u, 1.0 + 0.06 * np.sin(q) / cap.peak[1], -0.05 + (thick + 0.05) * (1 - np.cos(q)) / 2 * 1.0) for q in np.radians([40, 90, 140, 180])]
    P = np.concatenate([P, np.array(edge)])
    cols = np.r_[0, 5, 14, 28, 44, 62, 80, 98, 116, 132, 146, 155, 160]
    out.append(sheet("peak", "peak", P, [0, 18, 40, 45, 47, 49], cols, out=[0, 1, -0.3], dense=1.05))
    P = cap.peak_at(*np.meshgrid(u, np.linspace(1, 0, 30)), thick)
    out.append(sheet("peak_under", "leather", P, [0, 14, 29], cols, out=[0, -1, 0], dense=0.45))
    # strap over the peak, with a round back
    w = np.linspace(-1, 1, 21)
    u = np.linspace(-1, 1, 201)
    a, low, wide, thick = cap.strap
    P = np.stack([cap.strap_at(u, 0.5 + 0.5 * k, 0.10 + thick * np.sqrt(max(1 - k * k, 0)) ** 0.7 - 0.10 * (abs(k) == 1)) for k in w])
    out.append(sheet("strap", "strap", P, [0, 2, 10, 18, 20], np.linspace(0, 200, 14), dense=1.45 if cap.corded or cap.embroidered else 1.0))
    for s, k in ((1, "l"), (-1, "r")):
        q = np.radians(a) * s
        c = cap.strap_at(np.array([float(s)]), 0.5, thick + 0.02)[0]
        P = dome(c, unit(np.array([np.sin(q), 0.04, -np.cos(q)])), cap.button, 0.42 * cap.button / 0.82)
        out.append(sheet("button_" + k, "metal", P, [0, 8, 11, 12], np.linspace(0, 32, 11), out=[np.sin(q), 0, -np.cos(q)], dense=1.9, disc=np.array([0, 0, 1.0])))
    out += cap.badges(sheet)
    return out


def plan(p, rc):
    """The top laid flat: every point at its true way from the middle, in the direction it lies in seen from above."""
    way = np.cumsum(np.linalg.norm(np.diff(p.P, axis=0, prepend=p.P[:1]), axis=2), 0)
    to = unit((p.P[-1] - p.P[0])[:, [0, 2]])
    return p.at(way[..., None] * to[None], *rc.T)


def named(cap):
    """A cap's pieces by name."""
    return {p.name: p for p in pieces(cap)}


def sewn(ps, piece, P, rc):
    """Puts the points of the top's edge exactly on those of the side: a hair's breadth between them lets the light through."""
    side = np.isin(piece, [i for i, p in enumerate(ps) if p.name.startswith("side_")])
    rows = np.array([len(p.P) - 1 for p in ps])[piece]
    top = np.isin(piece, [i for i, p in enumerate(ps) if p.name == "top"])
    rim = P[side & (rc[:, 0] == rows)]
    m = np.nonzero(top & (rc[:, 0] == rows))[0]
    far, i = cKDTree(rim).query(P[m])
    assert far.max() < 0.02, "the top's edge does not meet the side"
    P[m] = rim[i]


def pressed(p, rc):
    """A badge laid flat as it lies on its plate; its turned edge goes on outwards."""
    rings = len(p.xy[0])
    xy = p.at(np.stack([np.pad(a, ((0, len(p.P) - rings), (0, 0)), mode="edge") for a in p.xy], -1), *rc.T)
    return xy + unit(xy) * 0.11 * np.clip(rc[:, :1] - rings + 1, 0, None)


def build(cap, seeds=range(3), tries=160):
    """The pieces of all versions, everything the painting needs of them, and the meshes: (version or None, mesh)."""
    ps = pieces(cap)
    forms_of = [named(v.form) for v in cap.versions]
    for p in ps:
        p.cap, p.of = cap, None
    for v, own in zip(cap.versions, forms_of):
        for n in v.own:
            p = own[n]
            p.cap, p.of = v.form, v
            ps.append(p)
    for p in ps:
        if p.name.startswith(("button", "badge", "wings", "top")):
            p.kind, p.stuff = "button", p.kind                       # laid flat as discs
        else:
            p.stuff = p.kind
    parts = [points(p) for p in ps]
    for d, p in zip(parts, ps):
        if p.name == "top":
            d["start"] = plan(p, d["rc"])
        elif p.stuff == "badge":
            d["start"] = pressed(p, d["rc"])
    parts = charts(parts, ps)
    dens = [p.dense for p in ps]
    C, F = [d["flat"] * k for d, k in zip(parts, dens)], [d["tri"] for d in parts]
    scale, place = max((packed(C, F, s, cells=256, gap=GAP, tries=tries) for s in seeds), key=lambda a: a[0])
    n0 = np.cumsum([0] + [len(d["P"]) for d in parts])
    uv, uv1 = [], []
    for d, p, k, (q, o) in zip(parts, ps, dens, place):
        uv.append(turned(d["flat"] * k, q) * scale + o)
        cm = d["flat"] - (d["flat"].min(0) + d["flat"].max(0)) / 2
        stripe = getattr(p, "stripe", p.stuff)
        assert stripe not in STRIPE or abs(cm[:, 1]).max() < CM_PER_REPEAT / 8 - 1, p.name + " does not fit into its stripe of the trimmings"
        uv1.append((cm + [0, STRIPE.get(stripe, STRIPE["strap" if cap.embroidered else "peak"]) * CM_PER_REPEAT]) / CM_PER_REPEAT)      # gold on cloth takes its colour from the strap's stripe
        d["px"] = scale * k * 2048
    G = dict(p=np.concatenate([d["P"] for d in parts]), n=np.concatenate([d["N"] for d in parts]), uv=np.concatenate(uv), uv1=np.concatenate(uv1),
             tri=np.concatenate([d["tri"] + o for d, o in zip(parts, n0)]), piece=np.repeat(np.arange(len(parts)), np.diff(n0)), rc=np.concatenate([d["rc"] for d in parts]),
             px=[d["px"] for d in parts], names=[p.name for p in ps], flat=np.concatenate([d["flat"] for d in parts]))
    sewn(ps, G["piece"], G["p"], G["rc"])
    G["stand"], G["stand_n"] = G["p"], G["n"]
    meshes = [(None, part(G, ps, lambda p: p.of is None))]
    for v, own in zip(cap.versions, forms_of):
        g = part(G, ps, lambda p: p.of is v or p.of is None and p.name not in v.instead)
        for i, p in enumerate(ps):                                   # the same points on the version's own form
            m = g["piece"] == i
            if p.of is None and m.any():
                q = own[p.name]
                g["p"][m], g["n"][m] = q.at(q.P, *g["rc"][m].T), unit(q.at(q.n, *g["rc"][m].T))
        sewn(ps, g["piece"], g["p"], g["rc"])
        meshes.append((v, g))
    return ps, G, meshes


def part(G, ps, wanted):
    """The mesh of some of the pieces."""
    keep = np.array([bool(wanted(p)) for p in ps])[G["piece"]]
    new = np.cumsum(keep) - 1
    return dict({k: G[k][keep].copy() for k in ("p", "n", "uv", "uv1", "rc", "piece")}, tri=new[G["tri"][keep[G["tri"][:, 0]]]])


def report(ps, G, meshes, size):
    for v, g in meshes:
        print("%-6s %d points, %d triangles" % (v.tag if v else "", len(g["p"]), len(g["tri"])), "x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % tuple(np.stack([g["p"].min(0), g["p"].max(0)], 1).ravel()))
    for i, p in enumerate(ps):
        t = G["tri"][G["piece"][G["tri"][:, 0]] == i]
        a, b, area = stretch(G["p"], t, G["flat"])
        print("  %-12s %4d points %4d triangles %5.0f cm2 %5.1f px/cm  stretch %.2f..%.2f" % (p.name, (G["piece"] == i).sum(), len(t), area.sum(), G["px"][i] * size / 2048, np.percentile(b, 3), np.percentile(a, 97)))


def write_mesh(path, name, sheet, G):
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    m = root.add("object").add(name + "Shape")
    g = m.add("mesh")
    p, n = G["p"], G["n"]
    for key, kind, a in (("p", "f", p), ("n", "f", n), ("ta", "f", tangents(p, n, G["uv"], G["tri"])), ("u0", "f", G["uv"]), ("u1", "f", G["uv1"]), ("tri", "i", G["tri"])):
        g.set(key, kind, np.asarray(a).ravel().tolist())
    lo, hi = p.min(0), p.max(0)
    c = (lo + hi) / 2
    g.set("boundingsphere", "f", [*c.tolist(), float(np.linalg.norm(p - c, axis=1).max())])
    g.add("aabb").set("min", "f", lo.tolist()).set("max", "f", hi.tolist())
    g.add("material").set("shader", "s", ["portrait_attachment_pattern"]).set("diff", "s", [sheet + "_diffuse.dds"]).set("n", "s", [sheet + "_normal.dds"]).set("spec", "s", [sheet + "_properties.dds"])
    k = len(p)
    g.add("skin").set("bones", "i", [4]).set("ix", "i", [BONE, -1, -1, -1] * k).set("w", "f", [1.0, 0.0, 0.0, 0.0] * k)
    sk = m.add("skeleton")
    for i, b in enumerate(HEAD.skeleton.c):
        q = sk.add(RIG + b.name.split(":")[-1]).set("ix", "i", [i])
        if "pa" in b.p:
            q.set("pa", "i", [int(b.p["pa"][0])])
        q.set("tx", "f", np.asarray(b.p["tx"]).ravel().tolist())
    root.add("locator")
    path.write_bytes(pdxdata.serialise(root))


def asset(cap):
    n, folder = cap.name, FOLDER % cap.name[4:]
    t = "# Original model of the Cold War Project (tools/3d/clothes/officer_caps). One mesh%s, one entity for each colouring.\n" % (" for each version, all on the same textures" if cap.versions else "")
    versions = [(n, cap.cloths), *((f"{n}_{v.tag}", v.cloths) for v in cap.versions)]
    for m, _ in versions:
        t += f'''
pdxmesh = {{
	name = "{m}_mesh"
	file = "{m}.mesh"

	meshsettings = {{
		name = "{m}Shape"
		index = 0
		texture_diffuse = "{n}_diffuse.dds"
		texture_normal = "{n}_normal.dds"
		texture_specular = "{n}_properties.dds"
		shader = "portrait_attachment_pattern"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}}
}}
'''
    for m, c in ((m, c) for m, cloths in versions for c in cloths):
        t += f'''
entity = {{
	name = "{n}_{c}_entity"
	pdxmesh = "{m}_mesh"

	game_data = {{
		portrait_entity_user_data = {{
			portrait_accessory = {{
				pattern_mask = "{folder}/{n}_masks.dds"
				variation = "cwp_officer_cap_{cap.key}_{c}"
			}}
		}}
	}}
}}
'''
    return t


def main(key, root, size=512):
    cap = forms.CAPS[key]
    out = Path(root) / (FOLDER % cap.name[4:])
    out.mkdir(parents=True, exist_ok=True)
    ps, G, meshes = build(cap)
    report(ps, G, meshes, size)
    for v, g in meshes:
        name = cap.name + ("_" + v.tag if v else "")
        write_mesh(out / (name + ".mesh"), name, cap.name, g)
    (out / (cap.name + ".asset")).write_text(asset(cap), encoding="utf-8-sig", newline="\n")
    paint.main(cap, ps, G, size, out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:4]))
