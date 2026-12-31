"""Builds the hats: meshes, blend shapes, textures, .asset files, accessories, variations and gene.

    python3 build.py [hat ...] [--mesh]        writes gfx/models/portraits/cwp_hats/<hat>/ and the script files
                                               (needs the installed game for its head; --mesh leaves the textures alone)

blocked.py and the other shape files draw a hat in real centimetres, seats.json (written by seat.py) says where it sits and how the head
carries it, patterns.py makes what repeats over its surface. A second run writes the same files again. After a change of shape
run seat.py first, for the seat depends on the shape. fit.py measures how well the finished files sit.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

import blocked
import felt
import fur
import lowpoly
import patterns
import songkok
import straw
import ushanka
from hatview import MOD, read_mesh, sex_root
from export import tangents                                          # hatview has made the common tools importable
import pdxdata

FOLDER = "gfx/models/portraits/cwp_hats"
SEATS = Path(__file__).with_name("seats.json")
SIDE = 9.0                                                           # beyond this from the middle the brim keeps its width on a wider head
S = 1.07                                                             # cm of the game's head for a real one: 64 mm between his pupils
SHADER = "portrait_attachment_pattern"
STRANDS = SHADER + "_alpha_to_coverage"                              # for hair that stands off: its alpha is the share of a pixel it covers
HEADER = "# Original model of the Cold War Project (tools/3d/clothes/hats).\n"


# ---------------------------------------------------------------- where a hat sits
def turned(tilt):
    """Its front goes down by `tilt` degrees."""
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


def seated(P, seat, direction=False):
    """From the hat's own frame to the plain head. seat: height of its foot over the ears, place of its middle (both cm), tilt."""
    up, back, tilt = seat
    Q = np.asarray(P) @ turned(tilt).T
    return Q if direction else S * Q + [0, up, back]


def lifted(P, seat):
    """And back again."""
    up, back, tilt = seat
    return (np.asarray(P) - [0, up, back]) / S @ turned(tilt)


def moved(p, n, shape, seat):
    """A blend shape may only move the hat as one stiff piece: up, back (cm) and tilt (degrees) about the middle of its foot."""
    up, back, tilt = shape
    c = np.array([0, seat[0], seat[1]])
    R = turned(tilt)
    return (p - c) @ R.T + c + [0, up, back], n @ R.T


# ---------------------------------------------------------------- files
def mesh_node(name, stem, p, n, uv, uv1, tri, shader, skin=None):
    root = pdxdata.Node("").set("pdxasset", "i", [1, 0])
    m = root.add("object").add(name + "Shape")
    g = m.add("mesh")
    for key, kind, a in (("p", "f", p), ("n", "f", n), ("ta", "f", tangents(p, n, uv, tri)), ("u0", "f", uv), ("u1", "f", uv1), ("tri", "i", tri)):
        g.set(key, kind, np.asarray(a).ravel().tolist())
    lo, hi = p.min(0), p.max(0)
    c = (lo + hi) / 2
    g.set("boundingsphere", "f", [*c.tolist(), float(np.linalg.norm(p - c, axis=1).max())])
    g.add("aabb").set("min", "f", lo.tolist()).set("max", "f", hi.tolist())
    g.add("material").set("shader", "s", [shader]).set("diff", "s", [stem + "_diffuse.dds"]).set("n", "s", [stem + "_normal.dds"]).set("spec", "s", [stem + "_properties.dds"])
    if skin:
        ix, w, bones = skin
        g.add("skin").set("bones", "i", [4]).set("ix", "i", ix.ravel().tolist()).set("w", "f", w.ravel().tolist())
        sk = m.add("skeleton")
        for i, b in enumerate(bones):                                # names and rest places of the game's head, with the prefix that nearly all of vanilla's attachments have
            q = sk.add("male_head_rig_01:" + b.name.split(":")[-1]).set("ix", "i", [i])
            if "pa" in b.p:
                q.set("pa", "i", [int(b.p["pa"][0])])
            q.set("tx", "f", np.asarray(b.p["tx"]).ravel().tolist())
    root.add("locator")
    return pdxdata.serialise(root)


def weights(p, carry, number):
    """The bones of every point. All points have the same, except that the bones at the two sides of the skull share theirs from left to
    right: on a wider head the hat is a wider size, and stays stiff."""
    left = np.clip(0.5 + p[:, 0] / (2 * SIDE), 0, 1)
    rows = []
    for b, share in carry.items():
        if share > 0.004:
            rows += [("skull_l_side", share * left), ("skull_r_side", share * (1 - left))] if b == "sides" else [(b, np.full(len(p), share))]
    ix, w = np.full((len(p), 4), -1), np.zeros((len(p), 4))
    for k, (b, share) in enumerate(rows):
        ix[:, k], w[:, k] = np.where(share > 1e-4, number["bn_h_" + b], -1), np.where(share > 1e-4, share, 0)
    order = np.argsort(-w, axis=1, kind="stable")
    ix, w = np.take_along_axis(ix, order, 1), np.take_along_axis(w, order, 1)
    return w / w.sum(1, keepdims=True), ix


def meshes(m, seat, stem, out, shader=SHADER):
    """The mesh and its blend shapes; returns the names of the shapes."""
    bones = read_mesh(sex_root("male")[0] + ".mesh")[0].skeleton.c
    number = {b.name.split(":")[-1]: i for i, b in enumerate(bones)}
    p, n, uv1 = seated(m.p, seat["seat"]), seated(m.n, seat["seat"], True), m.grain / 54
    w, ix = weights(p, seat["carry"], number)
    size = (out / (stem + ".mesh")).write_bytes(mesh_node(stem, stem, p, n, m.uv, uv1, m.tri, shader, (ix, w, bones)))
    shapes = {}
    for a, k in sorted(seat["shapes"].items()):
        shapes[a] = stem + "_bs_" + a[8:]
        size += (out / (shapes[a] + ".mesh")).write_bytes(mesh_node(shapes[a], stem, *moved(p, n, k, seat["seat"]), m.uv, uv1, m.tri, shader))
    print("%s: %d points, %d triangles, %d blend shapes, %.0f KB" % (stem, len(p), len(m.tri), len(shapes), size / 1024))
    return shapes


def asset(stem, colours, shapes, out, shader=SHADER):
    """One mesh and entity for each colour; they differ only in the accessory variation, which holds the colours."""
    text = HEADER
    for colour in colours:
        own = "%s_%s" % (stem, colour)
        text += f'''
pdxmesh = {{
	name = "{own}_mesh"
	file = "{stem}.mesh"

''' + "".join(f'	blend_shape = {{ id = "{s}" type = "{s}.mesh" }}\n' for s in shapes.values()) + f'''
	meshsettings = {{
		name = "{stem}Shape"
		index = 0
		texture_diffuse = "{stem}_diffuse.dds"
		texture_normal = "{stem}_normal.dds"
		texture_specular = "{stem}_properties.dds"
		shader = "{shader}"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}}
}}

entity = {{
	name = "{own}_entity"
	pdxmesh = "{own}_mesh"

''' + "".join(f'	attribute = {{ name = "{a}" blend_shape = "{s}" }}\n' for a, s in shapes.items()) + f'''
	game_data = {{
		portrait_entity_user_data = {{
			portrait_accessory = {{
				pattern_mask = "{FOLDER}/{stem[8:]}/{stem}_masks.dds"
				variation = "{own}"
			}}
		}}
	}}
}}
'''
    (out / (stem + ".asset")).write_text(text, encoding="utf-8-sig", newline="\n")


# ---------------------------------------------------------------- the hats
BLOCKED = {"homburg": dict(shape=blocked.HOMBURG, soft_felt=0.6), "panama": dict(shape=blocked.PANAMA, soft_felt=0.5, rings=straw.RINGS),
           "fedora": dict(shape=blocked.FEDORA, soft_felt=1.0, outline=0.45, stitched=((0.45, "both"),), mesh=dict(crown=780, folds=True), packing=dict(seed=17, tries=200))}
COLOURS = {"homburg": ("black", "dark_grey"), "ushanka": ("dark_grey", "black", "brown"), "songkok": ("black",), "panama": ("natural",), "fedora": ("grey", "brown", "charcoal", "navy")}
# height of its foot, place of its middle, tilt, as it looks right; seat.py moves it a little
WISH = {"homburg": (49.25, 0.05, -4.0), "ushanka": (48.2, -0.2, -8.0), "songkok": (48.7, -0.10, -2.5), "panama": (49.25, 0.05, -4.5), "fedora": (49.25, 0.05, -4.5)}


def head_in(seat):
    """The plain head in the hat's frame, for the shadow it throws on the hat."""
    q = read_mesh(sex_root("male")[0] + ".mesh")[0]
    return lifted(q.p, seat["seat"]), np.asarray(q.tri)


def make(name, seat, textures=True, out=None, size=1024):
    stem = "cwp_hat_" + name
    out = Path(out or MOD / FOLDER / name)
    out.mkdir(parents=True, exist_ok=True)
    t = time.time()
    if name in OTHERS:
        return OTHERS[name](name, seat, stem, out)
    how = dict(BLOCKED[name])
    h = how.pop("shape")
    pieces, parts = (straw if "rings" in how else felt).low(h, **how.pop("mesh", {}))
    uvs, k = (lowpoly.upright if "rings" in how else lowpoly.pack)(parts, **how.pop("packing", {}))
    m = felt.paint.Mesh(parts, uvs)
    if textures:
        felt.hat(h, pieces, parts, uvs, out / stem, head_in(seat), S=size, **how)
    lowpoly.tucked(m, "under", 0.0, 0.05, next(q for q in pieces if q.name == "sweatband"))
    shapes = meshes(m, seat, stem, out)
    asset(stem, COLOURS[name], shapes, out)
    print("  %.1f texels to a real centimetre at %d; %.0f s" % (k * size, size, time.time() - t))
    return m, parts, uvs


# what a portrait modifier can ask for besides one kind (all its colours) or one colour, with the weights of what is in it
GROUPS = {"felt": ("Statesmen and officials about 1946 to 1965, before men went bareheaded", {"homburg_black": 3, "homburg_dark_grey": 2, "fedora_grey": 3, "fedora_brown": 2, "fedora_charcoal": 3, "fedora_navy": 2}),
          "sober": ("Dark ones only: ministers, funerals, state visits", {"homburg_black": 3, "homburg_dark_grey": 1, "fedora_charcoal": 2})}
# whole draws, bare heads included, in hundredths: a portrait_modifiers entry either wins or not, so the shares have to stand here. The game
# goes through a template in its order (vanilla cuts japanese_top_layer, 2 2 1 1, at 0.66). What two draws have in common therefore stands
# first and in the same order: whoever drew a fedora keeps it when he turns 40 or winter comes, if his number stays the same.
FEDORA, HOMBURG, USHANKA = {"fedora_grey": 5, "fedora_brown": 4, "fedora_charcoal": 5, "fedora_navy": 3}, {"homburg_black": 5, "homburg_dark_grey": 4}, {"ushanka_dark_grey": 6, "ushanka_black": 4, "ushanka_brown": 3}
DRAWS = {"draw_statesman": ("Draws: hats and bare heads in hundredths. The order matters, see build.py", FEDORA | HOMBURG),
         "draw_man": ("", FEDORA),
         "draw_tropics": ("", {"panama_natural": 15, "fedora_grey": 2, "fedora_brown": 3, "homburg_dark_grey": 3}),
         "draw_panama": ("", {"panama_natural": 15}),
         "draw_panama_late": ("", {"panama_natural": 5}),
         "draw_winter_statesman": ("", FEDORA | HOMBURG | USHANKA),
         "draw_winter_man": ("", FEDORA | USHANKA),
         "draw_winter": ("", USHANKA),
         "draw_songkok": ("", {"songkok_black": 70}),
         "draw_songkok_half": ("", {"songkok_black": 50})}
WEIGHTS = {"homburg": (3, 2), "ushanka": (3, 2, 2), "fedora": (3, 2, 3, 2)}

TAGS = {"songkok": "pope_cap1"}


def scripts():
    """The accessories and their gene. The tag swaps his hair: cap1 for the flattened cut vanilla keeps for low hats,
    pope_cap1 for a short one, for a cap without a brim."""
    text = "# Hats of the Cold War. Models: gfx/models/portraits/cwp_hats. Written by tools/3d/clothes/hats/build.py\n"
    for hat, colours in COLOURS.items():
        for c in colours:
            text += f'''
cwp_hat_{hat}_{c} = {{
	set_tags = "{TAGS.get(hat, "cap1")}"
	entity = {{ required_tags = "" shared_pose_entity = head entity = "cwp_hat_{hat}_{c}_entity" }}
}}
'''
    p = MOD / "gfx/portraits/accessories/cwp_hats.txt"
    p.write_text(text, encoding="utf-8-sig", newline="\n")
    there = {f"{h}_{c}" for h, cs in COLOURS.items() for c in cs}
    rows = []
    for hat, colours in COLOURS.items():
        w = WEIGHTS.get(hat, (1,) * len(colours))
        rows.append((hat, "", {f"{hat}_{c}": k for c, k in zip(colours, w)}))
        rows += [(f"{hat}_{c}", "", {f"{hat}_{c}": 1}) for c in colours if len(colours) > 1]
    rows += [(k, when, {n: w for n, w in g.items() if n in there}) for k, (when, g) in GROUPS.items()]
    rows += [(k, when, g | {None: 100 - sum(g.values())}) for k, (when, g) in DRAWS.items()]
    text = """# Own accessory gene for hats, so that no vanilla gene file is overwritten. Written by tools/3d/clothes/hats/build.py
# Index 0 is what every character without a modifier gets, so it must stay empty. Only men have these hats.
# Whoever gets one must get no_headgear in the vanilla gene headgear, or he wears two.
special_genes = {
	accessory_genes = {
		cwp_hats = {
			inheritable = no

			no_cwp_hat = {
				index = 0
				male = {
					1 = empty
				}
				female = male
				boy = male
				girl = male
			}
"""
    for i, (key, when, w) in enumerate(rows, 1):
        text += "\n" + (f"\t\t\t# {when}\n" if when else "") + f"\t\t\tcwp_hat_{key} = {{\n\t\t\t\tindex = {i}\n\t\t\t\tmale = {{\n"
        text += "".join(f"\t\t\t\t\t{k} = {'cwp_hat_' + n if n else 'empty'}\n" for n, k in w.items()) + "\t\t\t\t}\n\t\t\t\tfemale = {\n\t\t\t\t\t1 = empty\n\t\t\t\t}\n\t\t\t\tboy = female\n\t\t\t\tgirl = female\n\t\t\t}\n"
    (MOD / "common/genes/cwp_genes_hats.txt").write_text(text + "\t\t}\n\t}\n}\n", encoding="utf-8-sig", newline="\n")


def furred(name, seat, stem, out, size=1024):
    """The ushanka: a painted body and cards of strands on it, in one mesh."""
    t = time.time()
    pieces = ushanka.pieces()
    parts = fur.low(pieces)
    uvs, k = lowpoly.pack(parts)
    uvs = fur.places(uvs)
    m, tx, _, look = fur.paint_hat(pieces, parts, uvs, stem, head_in(seat), S=size)
    fur.save(tx, str(out / stem), look, size)
    near, texel = fur.cKDTree(m.p), fur.cKDTree(tx.P[::5])
    tone = look["shade"][::5] / fur.FELT
    p, n, uv, grain, tri = fur.cards(pieces, lambda P: m.grain[near.query(P)[1]], lambda P: tone[texel.query(P, 40)[1]].mean(1))
    fur.settled(m)
    fur.rooted(p, n, m)
    lowpoly.tucked(m, "flaps", 0.50, 0.06)
    print("  body %d points, %d triangles; hair %d points, %d triangles" % (len(m.p), len(m.tri), len(p), len(tri)))
    m.tri = np.r_[m.tri, tri + len(m.p)]
    m.p, m.n, m.uv, m.grain = np.r_[m.p, p], np.r_[m.n, n], np.r_[m.uv, uv], np.r_[m.grain, grain]
    shapes = meshes(m, seat, stem, out, STRANDS)
    asset(stem, COLOURS[name], shapes, out, STRANDS)
    print("  %.1f texels to a real centimetre at %d; %.0f s" % (k * (1 - fur.TOP - fur.RIM) * size, size, time.time() - t))
    return m, parts, uvs


def velvet(name, seat, stem, out, size=512):
    """The songkok. It is small and plain: half the texture of the others gives it nearly as many texels to a centimetre."""
    t = time.time()
    pieces, parts = songkok.low()
    uvs, k = lowpoly.pack(parts, tries=400)
    m, tx, _, look = songkok.paint_hat(pieces, parts, uvs, head_in(seat), S=size)
    songkok.save(tx, str(out / stem), look)
    lowpoly.tucked(m, "wall", 0.12, 0.10, texel=1 / size)
    shapes = meshes(m, seat, stem, out)
    asset(stem, COLOURS[name], shapes, out)
    print("  %.1f texels to a real centimetre at %d; %.0f s" % (k * size, size, time.time() - t))
    return m, parts, uvs


OTHERS = {"ushanka": furred, "songkok": velvet}


def main(args):
    seats, only = json.loads(SEATS.read_text()), [a for a in args if not a.startswith("--")]
    for name in COLOURS:
        if not only or name in only:
            make(name, seats[name], "--mesh" not in args)
    patterns.write(MOD)
    scripts()


if __name__ == "__main__":
    main(sys.argv[1:])
