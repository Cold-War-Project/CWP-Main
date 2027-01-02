"""A headwrap, a headscarf and a kerchief in cloths of our own: python3 headscarves.py MOD_ROOT

The game's African headwrap comes in plain cloth only, its draped headscarf only with
gold lace, its kerchief in the colours of the Slavic countryside. Mesh, textures and masks stay the
game's and are named, not copied. Written here for each: the entity, the accessory, the variation and its palette."""
import struct
import sys
from pathlib import Path

ATTACHMENTS = "gfx/models/portraits/attachments/female_headgear/"
COTTON = "generic_cotton_standard_fine_01"
# sRGB: ground, first and second colour of the print, thread
PRINTS = [((38, 44, 82), (196, 158, 72), (176, 92, 52), (214, 204, 180)),    # indigo, gold, rust
          ((120, 36, 32), (204, 164, 70), (40, 40, 52), (216, 200, 168)),    # dark red, gold, black
          ((36, 78, 58), (206, 176, 86), (150, 48, 38), (214, 206, 176)),    # green, gold, red
          ((168, 104, 44), (60, 38, 30), (206, 178, 112), (222, 206, 170)),  # ochre, brown, sand
          ((92, 46, 82), (200, 160, 96), (56, 84, 110), (218, 206, 190)),    # plum, sand, blue
          ((206, 196, 174), (44, 62, 104), (150, 60, 42), (120, 110, 92))]   # cream, blue, red
PLAIN = [(c,) * 4 for c in ((20, 25, 42), (32, 32, 35), (150, 134, 112), (68, 22, 30), (26, 46, 38), (206, 200, 188), (92, 108, 128))]
# navy, charcoal, beige, wine, bottle green, off-white, dusty blue
GARMENTS = [
    dict(name="cwp_female_headwrap_print_01", game="african_common_01", folder="african/common_01", fat=False, scale=0.5, rows=PRINTS,
         what="The game's headwrap in printed and woven cotton",
         patterns=("african_cotton_pattern_01", "african_cotton_pattern_02", "african_cotton_pattern_04")),  # strip weave, wheels, knots
    dict(name="cwp_female_headscarf_plain_01", game="arabic_common_03", folder="arabic/common_03", fat=True, scale=0.25, rows=PLAIN,
         what="The game's draped headscarf in plain cotton", patterns=(COTTON,)),
    dict(name="cwp_female_kerchief_white_01", game="slavic_common_01", folder="slavic/female_headgear_slavic_common_01", fat=False, scale=0.25,
         rows=[((214, 212, 206),) * 4], tag="slavic_common_01", what="The game's kerchief in white cotton", patterns=(COTTON,))]
BY = "Written by tools/3d/clothes/headscarves.py."


def home(g):
    return "gfx/models/portraits/cwp_clothes/" + g["name"][4:]


def files():
    accessories = variations = ""
    for g in GARMENTS:
        name, game = g["name"], "female_headgear_" + g["game"]
        shape = '\tattribute = { name = "head_bs_fat_head" blend_shape = "%s_bs_fat" }\n\n' % game if g["fat"] else ""
        yield home(g) + "/%s.asset" % name, f'''# {g["what"]}. Mesh, textures and masks are the game's own. {BY}
entity = {{
	name = "{name}_entity"
	pdxmesh = "{game}_mesh"

{shape}	game_data = {{
		portrait_entity_user_data = {{
			portrait_accessory = {{
				pattern_mask = "{ATTACHMENTS}{g["folder"]}/{game}_masks.dds"
				variation = "{name}"
			}}
		}}
	}}
}}
'''
        accessories += f'''
# {g["what"]}
{name} = {{
	set_tags = "{g.get("tag", "no_hair")}"
	entity = {{ required_tags = "" shared_pose_entity = head entity = "{name}_entity" }}
}}
'''
        patterns = "".join("\tpattern = {\n\t\tweight = 1\n\n%s\t}\n\n" % "".join(
            '\t\t%s = { textures = "%s" layout = "%s_layout" }\n' % (c, p, name) for c in "rgba") for p in g["patterns"])
        variations += f'''
# {g["what"]}
pattern_layout = {{
	name = "{name}_layout"
	scale = {{ min = {g["scale"]} max = {g["scale"]} }}
	rotation = {{ min = 0 max = 0 }}
	offset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}
}}

variation = {{
	name = "{name}"

{patterns}	color_palette = {{ weight = 1 texture = "{home(g)}/{name}_palette.dds" }}
}}
'''
    yield "gfx/portraits/accessories/cwp_headscarves.txt", "\ufeff# %s\n%s" % (BY, accessories)
    yield "gfx/portraits/accessory_variations/cwp_headscarves.txt", "\ufeff# The pattern textures are the game's (african.txt, generic.txt). %s\n%s" % (BY, variations)


def palette(rows):
    """Rows of 16 colours, four for each channel of the mask, plain 32-bit like the game's."""
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, len(rows), 16, 64, 1, 1)
    head += struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    return head + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + b"".join(b"".join(bytes((*c[::-1], 255)) for c in row) * 4 for row in rows)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for g in GARMENTS:
        (root / home(g)).mkdir(parents=True, exist_ok=True)
        (root / home(g) / (g["name"] + "_palette.dds")).write_bytes(palette(g["rows"]))
    for name, text in files():
        (root / name).write_bytes(text.encode("utf-8"))
