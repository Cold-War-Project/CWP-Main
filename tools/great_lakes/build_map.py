#!/usr/bin/env python3
"""Turn the five Great Lakes into sea and join them to the Atlantic: every map file in one run.

    python3 tools/great_lakes/build_map.py --vanilla DIR

DIR holds three files of the 1.15.3 install, unchanged: naval_network.txt (common/travel_network),
spline_network.splnet (gfx/map/spline_network) and generated_map_object_locators_port.txt
(gfx/map/map_object_data). The script writes the mod's own copies of them and edits map_data in place. It can be
run again: the three copies are always made from DIR, and map_data edits already there are left alone.

The method, the province ids, the crossings, splnet.py and network.json (route points, sailing lanes and port places) are
Matti's, tested in game on 1.15.3 (5 December 2026). The one change to that network: the lanes past Sault Ste.
Marie and Detroit follow the canal models there (THROUGH). See docs/agents/areas/great-lakes.md. Needs numpy and Pillow.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1]
sys.path.insert(0, str(HERE))
from splnet import Splnet, lookup_key  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
MAP_H = 3616
BOM = "\ufeff"

LAKES = {  # province: (sea state, id)
    0x1ACBFD: ("STATE_LAKE_ONTARIO", 3160),
    0x1BDFFD: ("STATE_LAKE_ERIE", 3161),
    0x1CFDFD: ("STATE_LAKE_HURON", 3162),
    0x1DCBCB: ("STATE_LAKE_MICHIGAN", 3163),
    0x1ECBFD: ("STATE_LAKE_SUPERIOR", 3164),
}
ONTARIO, ERIE, HURON, MICHIGAN, SUPERIOR = LAKES
GULF = 0x74FBFB

# lanes led through the model of their canal: ends, route in routes.json
THROUGH = {(ERIE, HURON): "detroit_river", (HURON, SUPERIOR): "st_marys"}

# from, to, name in adjacencies.csv, start and stop (y from the bottom), comment
CROSSINGS = [
    (ONTARIO, GULF, "canal_st_lawrence", (2369, 2599), (2481, 2666), "St. Lawrence Seaway"),
    (ERIE, ONTARIO, "canal_welland", (2286, 2554), (2286, 2563), "Welland Canal"),
    (SUPERIOR, HURON, "canal_st_marys", (2170, 2655), (2179, 2650), "St. Marys Falls Canal"),
    (HURON, ERIE, "canal_detroit_river", (2217, 2559), (2211, 2550), "Detroit River"),
    # the "canal_" is the game's own way of naming natural straits here (canal_gibraltar)
    (MICHIGAN, HURON, "canal_mackinac", (2164, 2637), (2165, 2637), "Straits of Mackinac"),
]

PORTS = {  # state: (port province, lake)
    "STATE_MINNESOTA": (0x373F2F, SUPERIOR),
    "STATE_WISCONSIN": (0xD0C040, MICHIGAN),
    "STATE_ILLINOIS": (0xF68D89, MICHIGAN),
    "STATE_INDIANA": (0xE236DD, MICHIGAN),
    "STATE_MICHIGAN": (0x6486DD, ERIE),
    "STATE_OHIO": (0x8B892B, ERIE),
    "STATE_PENNSYLVANIA": (0xC4DED4, ERIE),
}


def hexid(c):
    return "x%06X" % c


def read(path):
    return path.read_bytes().decode("utf-8-sig")


def write(path, text, bom=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(((BOM if bom else "") + text).encode("utf-8"))


class Map:
    def __init__(self):
        im = np.asarray(Image.open(MOD / "map_data/provinces.png").convert("RGB")).astype(np.uint32)
        assert im.shape[0] == MAP_H, "provinces.png is not 3616 rows high"
        self.pm = im[..., 0] << 16 | im[..., 1] << 8 | im[..., 2]
        self.state, self.state_id, self.exits = {}, {}, {}
        for f in sorted((MOD / "map_data/state_regions").glob("*.txt")):
            for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", read(f), re.M | re.S):
                self.state_id[m[1]] = int(re.search(r"\bid\s*=\s*(\d+)", m[2])[1])
                for p in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", m[2])[1]):
                    self.state[int(p, 16)] = m[1]
                e = re.search(r"\bnaval_exit_id\s*=\s*(\d+)", m[2])
                if e:
                    self.exits[m[1]] = int(e[1])


# ---------- text files in map_data ----------

def edit_default_map():
    path = MOD / "map_data/default.map"
    text = path.read_text(encoding="ascii")
    ids = [hexid(p) for p in LAKES]
    seas = re.search(r"sea_starts = \{([^}]*)\}", text)
    lakes = re.search(r"lakes = \{([^}]*)\}", text)
    new_lakes = lakes[1]
    for i in ids:
        new_lakes = re.sub(r" ?\b%s\b" % i, "", new_lakes)
    have = seas[1].split()
    new_seas = seas[1].rstrip() + "".join(" " + i for i in ids if i not in have) + "\n"
    text = text.replace(lakes[1], new_lakes).replace(seas[1], new_seas)
    path.write_bytes(text.encode("ascii"))


def edit_terrain():
    path = MOD / "map_data/province_terrains.txt"
    text = path.read_bytes().decode("ascii")
    for p in LAKES:
        text, n = re.subn(r'^%s="(lakes|ocean)"' % hexid(p), '%s="ocean"' % hexid(p), text, flags=re.M)
        assert n == 1, hexid(p)
    path.write_bytes(text.encode("ascii"))


def edit_seas():
    path = MOD / "map_data/state_regions/99_seas.txt"
    text = read(path)
    for p, (key, sid) in LAKES.items():
        if key not in text:
            text = text.rstrip("\n") + '\n\n%s = {\n    id = %d\n    provinces = { "%s" }\n}\n' % (key, sid, hexid(p))
    write(path, text)


def edit_adjacencies():
    path = MOD / "map_data/adjacencies.csv"
    text = path.read_bytes().decode("ascii")
    rows = [
        "%s;%s;%s;-1;%d;%d;%d;%d;;%s\n" % (hexid(a), hexid(b), name, *start, *stop, comment)
        for a, b, name, start, stop, comment in CROSSINGS
        if ";%s;" % name not in text
    ]
    if rows:
        end = re.search(r"^-1;-1.*\Z", text, re.M | re.S)  # the closing row, if the file has one
        at = end.start() if end else len(text)
        head = text[:at]
        text = head + ("" if head.endswith("\n") else "\n") + "".join(rows) + text[at:]
        path.write_bytes(text.encode("ascii"))


def edit_ports():
    path = MOD / "map_data/state_regions/05_north_america.txt"
    text = read(path)
    for key, (province, lake) in PORTS.items():
        m = re.search(r"^%s\s*=\s*\{.*?^\}" % key, text, re.M | re.S)
        block = m[0]
        if "naval_exit_id" in block:
            continue
        assert not re.search(r"^\s*port\s*=", block, re.M), key
        block = re.sub(r'^(\s*)(city\s*=\s*"\w+"\n)', r'\1\2\1port = "%s"\n' % hexid(province), block, count=1, flags=re.M)
        block = block[:-1] + "    naval_exit_id = %d\n}" % LAKES[lake][1]
        assert "port = " in block, key
        text = text[: m.start()] + block + text[m.end():]
    write(path, text)


# ---------- the network: route points, port pictures, sailing lanes ----------

def header(name):
    return ("# Cold War Project: same-name overwrite of vanilla 1.15.3's %s, unchanged but for the Great Lakes.\n"
            "# Made by tools/great_lakes/build_map.py\n" % name)


def route_points(world, net, text, port_points=True):
    """Adds the points and links of the lakes at the end of both lists of naval_network.txt."""
    base = len(re.findall(r"province=x\w+\s+x=\d+\s+y=\d+\s+type=\w+", text))
    skip = set() if port_points else {hexid(province)[1:] for province, _ in PORTS.values()}
    kept, points = {}, ""
    for i, (province, x, y, kind) in enumerate(net["points"]):
        # the pixel row of a point is MAP_H - 1 - y in this file, one off from every other map file
        under = int(world.pm[MAP_H - 1 - y, x])
        assert under in LAKES and (kind == "harbor" or hexid(under)[1:] == province), (province, x, y)
        if province not in skip:
            kept[i] = base + len(kept)
            points += " {\nprovince=x%s x=%d y=%d type=%s\t}" % (province, x, y, kind)
    links = "".join(" {\nfrom=%d to=%d \t}" % (kept[a], kept[b]) for a, b in net["links"] if a in kept and b in kept)
    m = re.fullmatch(r"(\s*nodes=\{ .*\t\})( \}\s*connections=\{ .*\t\})( \}\s*)", text, re.S)
    assert m, "naval_network.txt is not laid out as in 1.15.3"
    print("%d route points added to %d" % (len(kept), base))
    return header("naval_network.txt") + m[1] + points + m[2] + links + m[3]


def port_pictures(world, net, text):
    out = ""
    for key, (province, _) in PORTS.items():
        sid = world.state_id[key]
        place, turn = net["ports"][str(sid)]
        x, _, z = map(float, place.split())
        assert world.pm[int(MAP_H - z), int(x)] == province and not re.search(r"\bid=%d\n" % sid, text), key
        assert net["ends"][str(Splnet.naval_id(sid))] == [x, z], key
        out += ("\t\t{\n\t\t\tid=%d\n\t\t\tposition={ %s }\n\t\t\trotation={ %s }\n"
                "\t\t\tscale={ 1.000000 1.000000 1.000000 }\n\t\t}\n") % (sid, place, turn)
    at = text.rindex("\n\t}\n}") + 1
    return header("generated_map_object_locators_port.txt") + text[:at] + out + text[at:]


def lanes(net, spl, through=THROUGH):
    """Adds the naval splines, the lanes fleets sail along."""
    for anchor, place in net["ends"].items():
        assert int(anchor) not in spl.anchors, anchor
        spl.anchors[int(anchor)] = tuple(place)
    routes = json.loads((HERE / "routes.json").read_text())
    by_ends = {tuple(Splnet.naval_id(LAKES[p][1]) for p in ends): name for ends, name in through.items()}
    for kind, a, b, points in net["lanes"]:
        assert lookup_key(a, b, kind) not in spl.lookup
        if (a, b) in by_ends:
            canal = [(x, MAP_H - y) for x, y in routes[by_ends.pop((a, b))]]
            start = net["ends"][str(a)]
            if math.dist(start, canal[0]) > math.dist(start, canal[-1]):
                canal.reverse()
            near = [min(math.dist(p, q) for q in canal) for p in points]
            at = near.index(min(near))
            assert near[at] < 6 and sorted(near)[1] > 6, "one point of the lane gives way to the canal"
            points = points[:at] + canal + points[at + 1:]
        spl.add_strip(kind, a, b, points)
    assert not by_ends, by_ends
    print("%d lanes added" % len(net["lanes"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vanilla", type=Path, required=True)
    ap.add_argument("--no-port-points", action="store_true",
                    help="give the seven new port provinces no harbor point, as vanilla's ports have none (untested)")
    args = ap.parse_args()
    van = args.vanilla
    raw = (van / "spline_network.splnet").read_bytes()
    spl = Splnet(raw)
    assert spl.dump() == raw, "splnet.py does not reproduce this file"

    edit_default_map()
    edit_terrain()
    edit_seas()
    edit_adjacencies()
    edit_ports()
    world = Map()
    for key, (province, lake) in PORTS.items():
        assert world.state[province] == key and world.exits[key] == LAKES[lake][1], key

    net = json.loads((HERE / "network.json").read_text())
    write(MOD / "common/travel_network/naval_network.txt",
          route_points(world, net, read(van / "naval_network.txt"), not args.no_port_points))
    write(MOD / "gfx/map/map_object_data/generated_map_object_locators_port.txt",
          port_pictures(world, net, read(van / "generated_map_object_locators_port.txt")))
    lanes(net, spl)
    out = MOD / "gfx/map/spline_network/spline_network.splnet"
    out.write_bytes(spl.dump())
    Splnet(out.read_bytes())


if __name__ == "__main__":
    main()
