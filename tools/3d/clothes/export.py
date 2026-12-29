"""Writes the files the game loads: the mesh, its six body shapes and the .asset with one entity for each cloth.
Step 5:  python3 export.py OUT_DIR
"""
import pickle
import sys
from pathlib import Path

import numpy as np

from body import WORK
from gameview import BODY                                            # (also makes tools/3d importable)
from surface import unit
import pdxdata

NAME = "cwp_male_suit_two_button_01"
FOLDER = "gfx/models/portraits/cwp_clothes/male_suit_two_button_01"
# cloth: the game's accessory variation (cloth pattern and dye) that goes on the wool, and the painted texture under it,
# which also holds shirt and tie. A new cloth on a painted texture that exists costs nothing but its lines in the .asset.
CLOTHS = dict(navy=("male_coat_vested_tailcoat_02_spanish", "navy"), charcoal=("male_civilian_coat_european_02_black", "charcoal"),
              grey_pinstripe=("male_civilian_coat_european_grey_01", "grey_pinstripe"), mid_grey=("male_coat_german_military", "charcoal"),
              brown=("male_coat_historical_mazzini_01", "grey_pinstripe"))
PAINTED = list(dict.fromkeys(paint for _, paint in CLOTHS.values()))


def tangents(p, n, uv, tri):
    """Tangent and handedness of every point."""
    a, b, c = (p[tri[:, i]] for i in range(3))
    d1, d2 = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    ok = np.abs(det) > 1e-12
    q = np.where(ok, det, 1)[:, None]
    tg = ((b - a) * d2[:, 1:] - (c - a) * d1[:, 1:]) / q
    bt = ((c - a) * d1[:, :1] - (b - a) * d2[:, :1]) / q
    tg[~ok], bt[~ok] = 0, 0
    X, Y = np.zeros_like(p), np.zeros_like(p)
    corner = np.stack([np.arccos(np.clip((unit(p[tri[:, (i + 1) % 3]] - p[tri[:, i]]) * unit(p[tri[:, (i + 2) % 3]] - p[tri[:, i]])).sum(1), -1, 1)) for i in range(3)], 1)
    for i in range(3):
        np.add.at(X, tri[:, i], unit(tg) * corner[:, i:i + 1])
        np.add.at(Y, tri[:, i], unit(bt) * corner[:, i:i + 1])
    X -= n * (X * n).sum(1, keepdims=True)
    lost = np.linalg.norm(X, axis=1) < 1e-5
    X[lost] = np.cross(n[lost], np.where(np.abs(n[lost][:, :1]) < 0.9, [[1, 0, 0]], [[0, 1, 0]]))
    s = np.sign((np.cross(n, X) * Y).sum(1))
    return np.c_[unit(X), np.where(s == 0, 1, s)]


def write_mesh(path, shape, G, p, n, skinned):
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    m = root.add("object").add(shape)
    g = m.add("mesh")
    for key, kind, a in (("p", "f", p), ("n", "f", n), ("ta", "f", tangents(p, n, G["uv"], G["tri"])), ("u0", "f", G["uv"]), ("u1", "f", G["uv1"]), ("tri", "i", G["tri"])):
        g.set(key, kind, np.asarray(a).ravel().tolist())
    lo, hi = p.min(0), p.max(0)
    c = (lo + hi) / 2
    g.set("boundingsphere", "f", [*c.tolist(), float(np.linalg.norm(p - c, axis=1).max())])
    g.add("aabb").set("min", "f", lo.tolist()).set("max", "f", hi.tolist())
    g.add("material").set("shader", "s", ["portrait_attachment_pattern"]).set("diff", "s", [NAME + "_navy_diffuse.dds"]).set("n", "s", [NAME + "_normal.dds"]).set("spec", "s", [NAME + "_properties.dds"])
    if skinned:
        g.add("skin").set("bones", "i", [4]).set("ix", "i", G["ix"].ravel().tolist()).set("w", "f", G["w"].ravel().tolist())
        sk = m.add("skeleton")
        for i, b in enumerate(BODY.skeleton.c):
            q = sk.add("male_body_rig_01:" + b.name.split(":")[-1]).set("ix", "i", [i])
            if "pa" in b.p:
                q.set("pa", "i", [int(b.p["pa"][0])])
            q.set("tx", "f", np.asarray(b.p["tx"]).ravel().tolist())
    root.add("locator")
    Path(path).write_bytes(pdxdata.serialise(root))


def asset(shapes):
    lines = lambda f: "\n".join(f(s) for s in shapes)
    text = "# Original model of the Cold War Project (tools/3d/clothes). One mesh, one entity for each cloth.\n"
    for cloth, (variation, paint) in CLOTHS.items():
        text += f'''
pdxmesh = {{
	name = "{NAME}_{cloth}_mesh"
	file = "{NAME}.mesh"

{lines(lambda s: f'	blend_shape = {{ id = "{NAME}_bs_{s}" type = "{NAME}_bs_{s}.mesh" }}')}

	meshsettings = {{
		name = "{NAME}Shape"
		index = 0
		texture_diffuse = "{NAME}_{paint}_diffuse.dds"
		texture_normal = "{NAME}_normal.dds"
		texture_specular = "{NAME}_properties.dds"
		shader = "portrait_attachment_pattern"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}}
}}

entity = {{
	name = "{NAME}_{cloth}_entity"
	pdxmesh = "{NAME}_{cloth}_mesh"

{lines(lambda s: f'	attribute = {{ name = "body_bs_{s}" blend_shape = "{NAME}_bs_{s}" }}')}

	game_data = {{
		portrait_entity_user_data = {{
			portrait_accessory = {{
				pattern_mask = "{FOLDER}/{NAME}_masks.dds"
				variation = "{variation}"
			}}
		}}
	}}
}}
'''
    return text


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    G = pickle.load(open(WORK + "/game.pkl", "rb"))
    write_mesh(out / (NAME + ".mesh"), NAME + "Shape", G, G["p"], G["n"], True)
    for s, (p, n) in G["shapes"].items():
        write_mesh(out / ("%s_bs_%s.mesh" % (NAME, s)), "%s_bs_%sShape" % (NAME, s), G, p, n, False)
    (out / (NAME + ".asset")).write_text(asset(G["shapes"]), encoding="utf-8-sig", newline="\n")
    print("%d points, %d triangles, %d body shapes, %d cloths" % (len(G["p"]), len(G["tri"]), len(G["shapes"]), len(CLOTHS)))
