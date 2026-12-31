"""Builds the glasses: meshes, blend shapes, textures, .asset files, accessories and gene.

    python3 build.py [pair ...] [--mesh]       writes gfx/models/portraits/cwp_glasses/<pair>/ and the two script files
                                               (needs the installed game for its heads; --mesh leaves the textures alone)

frames.py draws a pair in millimetres, seats.json (written by wear.py) says how the head carries it, paint.py colours it. A second run
writes the same files again. After a change of shape in frames.py run wear.py first, for the seat depends on the shape.
fit.py measures how well the finished files sit.
"""
import json
import sys
from pathlib import Path

import numpy as np

import frames
import paint
from skin import Plain, landmarks
from headview import MOD, read_mesh, sex_root
from solid import shade, unit
from wear import SEATS, hats, share
from export import tangents                                          # headview has made the common tools importable
import pdxdata

FOLDER = "gfx/models/portraits/cwp_glasses"
SHADER = "portrait_attachment_alpha_to_coverage"
SEXES = {"male": "", "female": "_female"}
HEADER = "# Original model of the Cold War Project (tools/3d/clothes/glasses).\n"


# ---------------------------------------------------------------- how a pair hangs on the head
def carried(q, seat):
    """Weights {bone: share of every point} of a part."""
    t = np.clip(q.along, 0, 1) if q.zone == "temple" else np.zeros(len(q.p))
    w = {b: k * (1 - t) for b, k in seat["carry"].items()}
    if q.zone == "temple":
        wide = share(q.along) @ np.array(seat["skull"])
        w["head_mid"] = w["head_mid"] + t - wide
        w["skull_%s_side" % ("l" if q.side > 0 else "r")] = wide
    return w


def loose(q, ear, bow, pad):
    """What the ear end and the middle of a temple, and a nose pad, move by themselves."""
    d = np.zeros((len(q.p), 3))
    if q.zone == "temple":
        d += np.clip(q.along, 0, 1)[:, None] * np.array(ear)
        d[:, 0] += hats(q.along) @ np.array(bow)
    elif q.zone == "pad":
        d += q.along[:, None] * q.info["slide"] * pad
    return d * [q.side, 1, 1]


def shaped(q, k, about):
    """Points and normals of a part in one blend shape at full strength."""
    t = np.clip(q.along, 0, 1)[:, None] if q.zone == "temple" else np.zeros((len(q.p), 1))
    c, s = np.cos(k["front"][2]), np.sin(k["front"][2])
    n = np.stack([q.n[:, 0], q.n[:, 1] * c - q.n[:, 2] * s, q.n[:, 1] * s + q.n[:, 2] * c], -1)
    return q.p + (frames.seated(q.p, k["front"], about) - q.p) * (1 - t) + loose(q, k["ear"], k["bow"], k["pad"]), unit(q.n * t + n * (1 - t))


def draw(make, sex, seats):
    """A pair on the plain head: its parts, both sides, with shading normals."""
    head = landmarks(sex)
    name = make(head)[0].name
    seat = seats[name][sex]
    head["seat"] = {name: seat["seat"]}
    f, parts = make(head)
    parts = frames.both(parts)
    for q in parts:
        q.p = q.p + loose(q, seat["ear"], seat["bow"], seat["pad"])
        if q.kind == "lens" and q.side < 0:
            q.chart = "lens_right"                                   # each lens has its own picture: reflections are not mirrored
    parts = shade(parts)
    for q in parts:
        q.true = q.n                                                 # the painter needs to know which side is which
        if "round" in q.info and "cap" not in q.chart:
            # Degrees outwards at the edges, and forwards at the hinge and at the ear. On a flat side one light would fill the whole
            # length, and from the front its gloss would mirror surroundings that the head really hides: black would look olive.
            up, *ahead = q.info["round"]
            q.n = unit(q.n + np.sign(q.draw[:, 1:2]) * [0, np.tan(np.radians(up)), 0] - np.tan(np.radians(np.interp(q.along, [0, 1], ahead)))[:, None] * [0, 0, 1])
    return f, parts, seat, frames.pivot(head)


# ---------------------------------------------------------------- files
def mesh_node(name, stem, p, n, uv, tri, skin=None):
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    m = root.add("object").add(name + "Shape")
    g = m.add("mesh")
    for key, kind, a in (("p", "f", p), ("n", "f", n), ("ta", "f", tangents(p, n, uv, tri)), ("u0", "f", uv), ("tri", "i", tri)):
        g.set(key, kind, np.asarray(a).ravel().tolist())
    lo, hi = p.min(0), p.max(0)
    c = (lo + hi) / 2
    g.set("boundingsphere", "f", [*c.tolist(), float(np.linalg.norm(p - c, axis=1).max())])
    g.add("aabb").set("min", "f", lo.tolist()).set("max", "f", hi.tolist())
    g.add("material").set("shader", "s", [SHADER]).set("diff", "s", [stem + "_diffuse.dds"]).set("n", "s", [stem + "_normal.dds"]).set("spec", "s", [stem + "_properties.dds"])
    if skin:
        ix, w, bones, rig = skin
        g.add("skin").set("bones", "i", [4]).set("ix", "i", ix.ravel().tolist()).set("w", "f", w.ravel().tolist())
        sk = m.add("skeleton")
        for i, b in enumerate(bones):                                # names and rest places of the game's head, with the prefix that nearly all of vanilla's attachments have
            q = sk.add(rig + b.name.split(":")[-1]).set("ix", "i", [i])
            if "pa" in b.p:
                q.set("pa", "i", [int(b.p["pa"][0])])
            q.set("tx", "f", np.asarray(b.p["tx"]).ravel().tolist())
    root.add("locator")
    return pdxdata.serialise(root)


def meshes(parts, seat, about, atlas, sex, stem, out):
    """The mesh of one sex and its blend shapes; returns the names of the shapes."""
    name = stem + SEXES[sex]
    bones = read_mesh(sex_root(sex)[0] + ".mesh")[0].skeleton.c
    number = {b.name.split(":")[-1]: i for i, b in enumerate(bones)}
    first = np.r_[0, np.cumsum([len(q.p) for q in parts])]
    p, n = (np.concatenate([getattr(q, k) for q in parts]) for k in ("p", "n"))
    uv, tri = np.concatenate([atlas.uv(q) for q in parts]), np.concatenate([q.tri + a for q, a in zip(parts, first)])
    W = np.zeros((len(p), len(bones)))
    for q, a in zip(parts, first):
        for b, w in carried(q, seat).items():
            W[a : a + len(q.p), number["bn_h_" + b]] += w
    ix = np.argsort(-W, axis=1, kind="stable")[:, :4]
    w = np.take_along_axis(W, ix, 1)
    ix, w = np.where(w > 1e-4, ix, -1), np.where(w > 1e-4, w, 0)
    w /= w.sum(1, keepdims=True)
    (out / (name + ".mesh")).write_bytes(mesh_node(name, stem, p, n, uv, tri, (ix, w, bones, sex + "_head_rig_01:")))
    shapes, size = {}, (out / (name + ".mesh")).stat().st_size
    for a, k in sorted(seat["shapes"].items()):
        s = [shaped(q, k, about) for q in parts]
        short = "bs_" + a[8:].removesuffix("_max").removesuffix("_min")
        shapes[a] = name + "_" + short
        size += (out / (name + "_" + short + ".mesh")).write_bytes(mesh_node(name, stem, np.concatenate([x[0] for x in s]), np.concatenate([x[1] for x in s]), uv, tri))
    print("%s, %s: %d points, %d triangles, %d blend shapes, %.0f KB" % (stem, sex, len(p), len(tri), len(shapes), size / 1024))
    return shapes


def asset(stem, colours, shapes, out):
    """One mesh and entity for each sex and colour; the colours differ only in the colour texture."""
    text = HEADER
    for sex, tail in SEXES.items():
        for colour in colours:
            name, own = stem + tail, stem + ("_" + colour if colour else "") + tail
            text += f'''
pdxmesh = {{
	name = "{own}_mesh"
	file = "{name}.mesh"

''' + "".join(f'	blend_shape = {{ id = "{s}" type = "{s}.mesh" }}\n' for s in shapes[sex].values()) + f'''
	meshsettings = {{
		name = "{name}Shape"
		index = 0
		texture_diffuse = "{stem}{"_" + colour if colour else ""}_diffuse.dds"
		texture_normal = "{stem}_normal.dds"
		texture_specular = "{stem}_properties.dds"
		shader = "{SHADER}"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}}
}}

entity = {{
	name = "{own}_entity"
	pdxmesh = "{own}_mesh"

''' + "".join(f'	attribute = {{ name = "{a}" blend_shape = "{s}" }}\n' for a, s in shapes[sex].items()) + "}\n"
    (out / (stem + ".asset")).write_text(text, encoding="utf-8-sig", newline="\n")


# ---------------------------------------------------------------- the script files
# How often a kind comes up in the groups that a portrait modifier can draw from; tortoiseshell is counted apart.
KINDS = {"horn_rimmed": {"horn_rimmed": 3, "horn_rimmed_tortoise": 1}, "browline": {"browline": 1}, "aviator_tinted": {"aviator_tinted": 1},
         "aviator_clear": {"aviator_clear": 1}, "large_square": {"large_square": 1}}
GROUPS = {"postwar": ("1946 to about 1965", {"browline": 3, "horn_rimmed": 3, "horn_rimmed_tortoise": 2}),
          "seventies": ("About 1966 to 1980", {"aviator_clear": 3, "horn_rimmed": 2, "horn_rimmed_tortoise": 1, "browline": 1}),
          "eighties": ("About 1981 to 2000", {"large_square": 3, "aviator_clear": 3})}


def scripts():
    """The accessories and their gene."""
    names = [f"cwp_glasses_{make.__name__}{'_' + c if c else ''}{tail}" for make in frames.FRAMES for tail in SEXES.values() for c in paint.COLOURS[make.__name__]]
    text = "# Glasses of the Cold War. Models: gfx/models/portraits/cwp_glasses. Written by tools/3d/clothes/glasses/build.py\n"
    text += "".join(f'''
{n} = {{
	entity = {{ required_tags = "" shared_pose_entity = head entity = "{n}_entity" }}
}}
''' for n in names)
    (MOD / "gfx/portraits/accessories/cwp_glasses.txt").write_text(text, encoding="utf-8-sig", newline="\n")
    text = """# Own accessory gene for glasses, so that no vanilla gene file is overwritten. Written by tools/3d/clothes/glasses/build.py
# Index 0 is what every character without a modifier gets, so it must stay empty. Children get none.
special_genes = {
	accessory_genes = {
		cwp_eyewear = {
			inheritable = no

			no_cwp_eyewear = {
				index = 0
				male = {
					1 = empty
				}
				female = male
				boy = male
				girl = male
			}
"""
    rows = [(k, "", w) for k, w in KINDS.items()] + [(k, *g) for k, g in GROUPS.items()]
    for i, (key, when, weights) in enumerate(rows, 1):
        text += "\n" + (f"\t\t\t# {when}\n" if when else "") + f"\t\t\tcwp_eyewear_{key} = {{\n\t\t\t\tindex = {i}\n"
        for sex, tail in SEXES.items():
            text += f"\t\t\t\t{sex} = {{\n" + "".join(f"\t\t\t\t\t{w} = cwp_glasses_{k}{tail}\n" for k, w in weights.items()) + "\t\t\t\t}\n"
        text += "".join(f"\t\t\t\t{child} = {{\n\t\t\t\t\t1 = empty\n\t\t\t\t}}\n" for child in ("boy", "girl")) + "\t\t\t}\n"
    (MOD / "common/genes/cwp_genes_glasses.txt").write_text(text + "\t\t}\n\t}\n}\n", encoding="utf-8-sig", newline="\n")


def main(args):
    seats, only = json.loads(SEATS.read_text()), [a for a in args if not a.startswith("--")]
    for make in frames.FRAMES:
        if only and make.__name__ not in only:
            continue
        drawn = {sex: draw(make, sex, seats) for sex in SEXES}
        f, his = drawn["male"][:2]
        own = [q for q in his if q.side > 0 or q.kind == "lens"]     # one side is painted, the other shares it
        atlas = paint.Atlas(own)
        out = MOD / FOLDER / f.name[len("cwp_glasses_"):]
        out.mkdir(parents=True, exist_ok=True)
        shapes = {sex: meshes(parts, seat, about, atlas, sex, f.name, out) for sex, (_, parts, seat, about) in drawn.items()}
        asset(f.name, paint.COLOURS[make.__name__], shapes, out)
        if "--mesh" not in args:
            paint.pair(make.__name__, f, his, own, atlas, Plain(), out / f.name)
    scripts()


if __name__ == "__main__":
    main(sys.argv[1:])
