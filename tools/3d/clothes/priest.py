"""A priest's cassock in matt black wool: python3 priest.py MOD_ROOT

The mesh and its textures stay the game's and are named, not copied. Its own properties texture says nothing (no metal, fully
rough), so all of the leather shine came from the silk pattern on the cloth. Written here: the entity, the accessory, the variation
and its palette."""
import struct
import sys
from pathlib import Path

NAME, GAME = "cwp_male_outfit_priest_01", "male_outfit_christian_priest_01"
FOLDER = "gfx/models/portraits/cwp_clothes/male_outfit_priest_01"
MASKS = "gfx/models/portraits/attachments/male_outfits/christian/priest_01/%s_masks.dds" % GAME
#           channel, what it is, pattern, layout, colour (sRGB)
CLOTH = [("r", "cassock and cape", "generic_wool_standard_plain_01", "cwp_tie_layout", (48, 48, 50)),
         ("g", "sash", "cwp_silk_rib", "cwp_tie_layout", (42, 41, 44)),
         ("b", "piping and buttons", "generic_wool_standard_plain_01", "cwp_tie_layout", (36, 36, 38)),
         ("a", "collar", "cwp_cotton_poplin", "cwp_tie_layout", (244, 242, 236))]


def files():
    shapes = "".join('\tattribute = { name = "body_bs_%s" blend_shape = "%s_bs_%s" }\n' % (s, GAME, s) for s in ("fat", "gaunt", "old", "infant", "thin", "thick"))
    yield FOLDER + "/%s.asset" % NAME, f'''# The game's cassock in matt wool. Mesh, blend shapes and masks are the game's own. Written by tools/3d/clothes/priest.py.
entity = {{
	name = "{NAME}_entity"
	pdxmesh = "{GAME}_mesh"

{shapes}
	game_data = {{
		portrait_entity_user_data = {{
			portrait_accessory = {{
				pattern_mask = "{MASKS}"
				variation = "{NAME}"
			}}
		}}
	}}
}}
'''
    yield "gfx/portraits/accessories/cwp_clothes_priest.txt", f'''\ufeff# The game's cassock in matt wool. Written by tools/3d/clothes/priest.py.

{NAME} = {{
	set_tags = "shrink_arms,shrink_legs,shrink_chest,shrink_belly"
	entity = {{ required_tags = "" shared_pose_entity = torso entity = "{NAME}_entity" }}
}}
'''
    rows = "".join('\t\t%s = { textures = "%s" layout = "%s" }\n' % (c, p, l) for c, _, p, l, _ in CLOTH)
    what = ", ".join("%s = %s" % x[:2] for x in CLOTH)
    yield "gfx/portraits/accessory_variations/cwp_clothes_priest.txt", f'''\ufeff# {what}. Patterns and layouts are in cwp_clothes.txt and the game's european.txt. Written by tools/3d/clothes/priest.py.

variation = {{
	name = "{NAME}"

	pattern = {{
		weight = 1

{rows}	}}

	color_palette = {{ weight = 1 texture = "{FOLDER}/{NAME}_palette.dds" }}
}}
'''


def palette():
    """One row of 16 colours, four for each channel, plain 32-bit like the game's."""
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, 1, 16, 64, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    return head + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + b"".join(bytes((*c[::-1], 255)) * 4 for *_, c in CLOTH)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    (root / FOLDER).mkdir(parents=True, exist_ok=True)
    for name, text in files():
        (root / name).write_bytes(text.encode("utf-8"))
    (root / FOLDER / (NAME + "_palette.dds")).write_bytes(palette())
