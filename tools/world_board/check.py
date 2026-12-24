#!/usr/bin/env python3
"""Draws the board from the finished .gui files and textures alone and compares it with the generator's preview.

    python3 tools/world_board/build.py --preview <folder>
    python3 tools/world_board/check.py <folder>

A wrong position, size, texture, colour or variable number shows up as a difference. Small ones (a few
steps of 255) come from the compression of the textures. The pictures drawn here are saved beside the previews.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import build


def parse(text):
    """A .gui file as nested lists of (words, value, body): `block "x" {}` has two words and a body, `a = b` a value."""
    tokens = re.findall(r'"[^"]*"|[{}=]|[^\s{}="]+', re.sub(r"#.*", "", text))
    position = 0

    def statements():
        nonlocal position
        found = []
        while position < len(tokens) and tokens[position] != "}":
            words, value, body = [tokens[position]], None, None
            position += 1
            while words[0] in ("type", "types", "template", "block", "blockoverride") and tokens[position] not in "={":
                words.append(tokens[position].strip('"'))
                position += 1
            if position < len(tokens) and tokens[position] == "=":
                position += 1
                if tokens[position] != "{":
                    value = tokens[position].strip('"')
                    position += 1
            if position < len(tokens) and tokens[position] == "{" and (value is None or words[0] == "type"):
                position += 1
                body = statements()
                position += 1
            found.append((words, value, body))
        return found

    return statements()


def properties(widget):
    """The plain settings of a widget: numbers of `{ a b }` lists as a tuple, everything else as text."""
    return {words[0]: value if numbers is None else tuple(float(number[0].rstrip("%")) for number, _, _ in numbers)
            for words, value, numbers in widget if words[0] in ("position", "size", "texture", "visible", "using", "color", "datacontext")}


def draw(picture, widget, tint):
    texture = np.asarray(Image.open(build.REPO / widget["texture"]).convert("RGBA")).astype(np.float32)
    x, y = (int(value) for value in widget["position"])
    width, height = (int(value) for value in widget["size"])
    texture = build.enlarge(texture, width, height) / 255
    part = picture[y * build.TEX:(y + height) * build.TEX, x * build.TEX:(x + width) * build.TEX]
    part += (texture[..., :3] * tint[:3] - part) * (texture[..., 3:] * tint[3])


def draw_board(board, shapes):
    """The board with the given (widget, tint) pairs in its block "world_areas"."""
    picture = np.zeros((build.BOARD_H * build.TEX, build.BOARD_W * build.TEX, 3), np.float32)
    whole_board = {"position": (0, 0), "size": (build.BOARD_W, build.BOARD_H)}
    for words, _, layer in board:
        if words == ["icon"]:
            draw(picture, properties(layer) | whole_board, (1, 1, 1, 1))
        elif words == ["widget"] and any(name == ["block", "world_areas"] for name, _, _ in layer):
            for widget, tint in shapes:
                draw(picture, widget, tint)
    return picture


def check_sizes():
    """The graphics card refuses a compressed texture whose size does not divide by four."""
    files = sorted(build.TEXTURES.rglob("*.dds"))
    for path in files:
        width, height = Image.open(path).size
        if width % 4 or height % 4:
            print(f"{path.name}: {width} x {height} does not divide by four")
    print(f"{len(files)} textures, {sum(path.stat().st_size for path in files) / 1e6:.1f} MB")


def lit_camps(types, templates):
    """The state shapes as the game would light them when the number of a state modulo 4 were the camp of its owner."""
    numbers = {row["state"]: int(row["number"]) for row in build.read_table(build.HERE / "states.tsv")}
    owner = re.compile(r"\[GetStateRegion\('(\w+)'\)\.GetLargestStateOwner\]")
    lit = []
    for _, _, group in (part for part in types["cwp_ui_world_camps"] if part[0] == ["widget"]):
        state = owner.fullmatch(properties(group)["datacontext"])[1]
        icons = [part for part in group if part[0][0].startswith("cwp_ui_world_state_")]
        assert {words[0] for words, _, _ in icons} == {f"cwp_ui_world_{state.lower()}"}, state
        assert len(icons) == len(build.CAMPS) + 1, state
        for value, (camp, _, _) in enumerate(build.CAMPS, 1):
            words, _, icon = icons[value - 1]
            assert properties(inside(icon, "block", f"camp_{camp}"))["using"] == f"cwp_ui_world_camp_{camp}", state
            if numbers[state] % 4 == value:
                color = inside(inside(icon, "blockoverride", "shape_color"), "block", f"camp_{camp}_color")
                tint = templates[properties(color)["using"]]["color"]
                lit.append((properties(types[words[0]]), (*tint[:3], build.CAMP_OPACITY)))
    return lit


def inside(widget, kind, name):
    """What stands in a block or an override of a block."""
    return next(content for words, _, content in widget if words == [kind, name])


def main(folder):
    check_sizes()
    types, templates = {}, {}
    for name in ("cwp_ui_world_types.gui", "cwp_ui_world_camps.gui", "cwp_ui_world_sites.gui"):
        for words, _, content in parse((build.REPO / "gui" / name).read_text(encoding="utf-8-sig")):
            if words[0] == "types":
                types.update({type_words[1]: widget for type_words, _, widget in content})
            else:
                templates[words[1]] = properties(content)

    regions = [(properties(types[f"cwp_ui_world_{region}"]), tint) for region, tint in build.example_regions().items()]
    for kind, shapes in (("region", regions), ("state", lit_camps(types, templates))):
        drawn = np.floor(draw_board(types["cwp_ui_world"], shapes) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(drawn).save(folder / f"board_{kind}_from_gui.png")
        wanted = np.asarray(Image.open(folder / f"board_{kind}.png"))
        difference = np.abs(drawn.astype(int) - wanted).max(2)
        print(f"{kind}: {len(shapes)} shapes, largest difference {difference.max()} of 255, "
              f"{(difference > 12).mean():.4%} of the pixels differ by more than 12")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
