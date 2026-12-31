#!/usr/bin/env python3
"""Turn the five Great Lakes into sea and join them to the Atlantic: every map file in one run.

    python3 tools/great_lakes/build_map.py --vanilla DIR

DIR holds three files of the 1.15.3 install, unchanged: naval_network.txt (common/travel_network),
spline_network.splnet (gfx/map/spline_network) and generated_map_object_locators_port.txt
(gfx/map/map_object_data). The script writes the mod's own copies of them and edits map_data in place. It can be
run again: the three copies are always made from DIR, and map_data edits already there are left alone.

The method, the province ids and the crossings are Matti's (tested in game on 1.15.3, 5 December 2026), as are
splnet.py and routes.json. See docs/agents/areas/great-lakes.md. Needs numpy and Pillow.
"""
import argparse
import heapq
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
from splnet import NAVAL, T_COASTAL, T_NAVAL, Splnet, lookup_key  # noqa: E402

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
GULF_ID = 3045

# from, to, name in adjacencies.csv, start and stop (y from the bottom), comment, route in routes.json
CROSSINGS = [
    (ONTARIO, GULF, "canal_st_lawrence", (2369, 2599), (2481, 2666), "St. Lawrence Seaway", "st_lawrence"),
    (ERIE, ONTARIO, "canal_welland", (2286, 2554), (2286, 2563), "Welland Canal", "welland"),
    (SUPERIOR, HURON, "canal_st_marys", (2170, 2655), (2179, 2650), "St. Marys Falls Canal", "st_marys"),
    (HURON, ERIE, "canal_detroit_river", (2217, 2559), (2211, 2550), "Detroit River", "detroit_river"),
    # the "canal_" is the game's own way of naming natural straits here (canal_gibraltar)
    (MICHIGAN, HURON, "canal_mackinac", (2164, 2637), (2165, 2637), "Straits of Mackinac", None),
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

NODE_STEP = 8      # pixels between lane points, as in the game's file
STRIP_STEP = 24    # pixels between the points of a naval spline
LAND_COST = 40     # a path crosses land only where a lake is in pieces (Lake St. Clair)


def hexid(c):
    return "x%06X" % c


def read(path):
    return path.read_bytes().decode("utf-8-sig")


def write(path, text, bom=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(((BOM if bom else "") + text).encode("utf-8"))


def depth_of(mask, cap=8):
    """How many times each pixel survives shaving off the shore: 0 outside, 1 on the edge, up to cap."""
    d, cur = mask.astype(np.int16), np.pad(mask, 1)
    for k in range(2, cap + 1):
        e = cur.copy()
        e[1:-1, 1:-1] &= cur[:-2, 1:-1] & cur[2:, 1:-1] & cur[1:-1, :-2] & cur[1:-1, 2:]
        if not e.any():
            break
        d[e[1:-1, 1:-1]] = k
        cur = e
    return d


def line_px(a, b, per=1):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * per) + 1
    return [(round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n)) for k in range(n + 1)]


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

    def crop(self, provinces, pad=3):
        ys, xs = np.nonzero(np.isin(self.pm, list(provinces)))
        y0, x0 = max(0, ys.min() - pad), max(0, xs.min() - pad)
        return int(x0), int(y0), self.pm[y0:ys.max() + pad + 1, x0:xs.max() + pad + 1]

    def shore(self, water):
        """{neighbouring province: water pixels (x, y) beside it}"""
        x0, y0, c = self.crop([water])
        out = {}
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            near = np.roll(c, (-dy, -dx), (0, 1))
            for y, x in zip(*np.nonzero((c == water) & (near != water))):
                out.setdefault(int(near[y, x]), set()).add((int(x) + x0, int(y) + y0))
        return out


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
        for a, b, name, start, stop, comment, _ in CROSSINGS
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


# ---------- route points: common/travel_network/naval_network.txt ----------

def lanes(world, text, port_points=True):
    """Route points and links for the lakes, added at the end of both lists. Returns (text, hub points)."""
    old = re.findall(r"province=x(\w+)\s+x=\d+\s+y=\d+\s+type=(\w+)", text)
    harbours = {int(p, 16) for p, kind in old if kind == "harbor"}
    assert not {int(p, 16) for p, _ in old} & set(LAKES), "the lakes already have route points"
    nodes, links, hubs = [], [], {}
    skip = set() if port_points else {province for province, _ in PORTS.values()}
    for water in LAKES:
        x0, y0, c = world.crop([water])
        mask = c == water
        depth = depth_of(mask)
        cells = {}
        for cy in range(0, mask.shape[0], NODE_STEP):
            for cx in range(0, mask.shape[1], NODE_STEP):
                d = depth[cy:cy + NODE_STEP, cx:cx + NODE_STEP]
                if d.any():
                    yy, xx = np.nonzero(d == d.max())
                    k = int(np.argmin((yy - 3.5) ** 2 + (xx - 3.5) ** 2))
                    cells[cy // NODE_STEP, cx // NODE_STEP] = (int(cx + xx[k]), int(cy + yy[k]))
        index = {cell: len(nodes) + n for n, cell in enumerate(cells)}
        at = {index[cell]: xy for cell, xy in cells.items()}
        nodes += [(water, x + x0, y + y0, "sea") for x, y in cells.values()]
        group = {i: i for i in at}

        def find(i):
            while group[i] != i:
                i = group[i]
            return i

        def join(i, j):
            links.append((i, j))
            group[find(i)] = find(j)

        def wet(i, j):
            return all(mask[y, x] for x, y in line_px(at[i], at[j], 2))

        for (r, q), i in index.items():
            for dr, dq in ((0, 1), (1, 0), (1, 1), (1, -1)):
                j = index.get((r + dr, q + dq))
                if j is not None and wet(i, j):
                    join(i, j)
        while True:  # pieces that ended up apart: the shortest link over water, or else the shortest
            root = find(next(iter(at)))
            inside = [i for i in at if find(i) == root]
            outside = [i for i in at if find(i) != root]
            if not outside:
                break
            pairs = sorted((math.dist(at[i], at[j]), i, j) for i in inside for j in outside)
            _, i, j = next((p for p in pairs[:400] if wet(p[1], p[2])), pairs[0])
            if not wet(i, j):
                print("  %s: a link crosses %.0f px that are not water" % (LAKES[water][0], math.dist(at[i], at[j])))
            join(i, j)

        def nearest(xy, n):
            return sorted(at, key=lambda i: math.dist(at[i], xy))[:n]

        yy, xx = np.nonzero(depth == depth.max())
        k = int(np.argmin((yy - yy.mean()) ** 2 + (xx - xx.mean()) ** 2))
        hub = (int(xx[k]), int(yy[k]))
        hubs[water] = (hub[0] + x0, hub[1] + y0)
        links += [(i, len(nodes)) for i in nearest(hub, 2)]
        nodes.append((water, *hubs[water], "sea_from_spline"))
        for land, px in sorted(world.shore(water).items()):
            if land in harbours or land in LAKES or land not in world.state or land in skip:
                continue
            mid = (sum(p[0] for p in px) / len(px), sum(p[1] for p in px) / len(px))
            x, y = min(sorted(px), key=lambda p: math.dist(p, mid))
            links.append((nearest((x - x0, y - y0), 1)[0], len(nodes)))
            nodes.append((land, x, y, "harbor"))
            harbours.add(land)
        print("  %s: %d lane points" % (LAKES[water][0], len(at)))
    base = len(old)
    # the pixel row of a point is MAP_H - 1 - y in this file, one off from every other map file
    node_text = "".join(" {\nprovince=%s x=%d y=%d type=%s\t}" % (hexid(p), x, MAP_H - 1 - y, t) for p, x, y, t in nodes)
    link_text = "".join(" {\nfrom=%d to=%d \t}" % (a + base, b + base) for a, b in links)
    m = re.fullmatch(r"(\s*nodes=\{ .*\t\})( \}\s*connections=\{ .*\t\})( \}\s*)", text, re.S)
    assert m, "naval_network.txt is not laid out as in 1.15.3"
    print("  %d points and %d links added to %d" % (len(nodes), len(links), base))
    return m[1] + node_text + m[2] + link_text + m[3], hubs


# ---------- port pictures ----------

def port_pictures(world, text):
    """A port for each new port state, on the shore pixel nearest the middle of the port province."""
    spots, out = {}, ""
    for key, (province, lake) in PORTS.items():
        land = sorted({(x + dx, y + dy) for x, y in world.shore(lake)[province]
                       for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if world.pm[y + dy, x + dx] == province})
        ys, xs = np.nonzero(world.pm == province)
        x, y = min(land, key=lambda p: math.dist(p, (xs.mean(), ys.mean())))
        r = 10
        wy, wx = np.nonzero(world.pm[y - r:y + r + 1, x - r:x + r + 1] == lake)
        # the game's ports are turned a quarter turn anticlockwise from the direction of the water
        half = (math.atan2(-(wy.mean() - r), wx.mean() - r) + math.pi / 2) / 2
        spots[key] = (x + 0.5, y + 0.5)
        sid = world.state_id[key]
        assert not re.search(r"\bid=%d\n" % sid, text), key
        out += ("\t\t{\n\t\t\tid=%d\n\t\t\tposition={ %.6f 0.000000 %.6f }\n\t\t\trotation={ 0.000000 %.6f 0.000000 %.6f }\n"
                "\t\t\tscale={ 1.000000 1.000000 1.000000 }\n\t\t}\n") % (
                    sid, x + 0.5, MAP_H - (y + 0.5), math.sin(half), math.cos(half))
    at = text.rindex("\n\t}\n}") + 1
    return text[:at] + out + text[at:], spots


# ---------- naval splines: the lanes fleets sail along ----------

def cheapest(mask, start, end):
    """Path of pixels from start to end that keeps off the shore."""
    depth = depth_of(mask)
    cost = np.where(depth > 0, 1 + 4 / np.maximum(depth, 1), LAND_COST)
    h, w = mask.shape
    best, came, queue = {start: 0.0}, {}, [(0.0, start)]
    while queue:
        d, at = heapq.heappop(queue)
        if at == end:
            break
        if d > best[at]:
            continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                x, y = at[0] + dx, at[1] + dy
                if (dx or dy) and 0 <= x < w and 0 <= y < h:
                    nd = d + math.hypot(dx, dy) * float(cost[y, x])
                    if nd < best.get((x, y), math.inf):
                        best[x, y], came[x, y] = nd, at
                        heapq.heappush(queue, (nd, (x, y)))
    path = [end]
    while path[-1] != start:
        path.append(came[path[-1]])
    return path[::-1]


def spaced(path):
    """Smoothed points about STRIP_STEP apart, without the ends; at least one."""
    k = 4
    sm = [np.mean(path[max(0, i - k):i + k + 1], axis=0) for i in range(len(path))]
    walked = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(sm, sm[1:])])])
    n = max(1, round(walked[-1] / STRIP_STEP) - 1)
    want = np.arange(1, n + 1) * walked[-1] / (n + 1)
    return list(zip(np.interp(want, walked, [p[0] for p in sm]), np.interp(want, walked, [p[1] for p in sm])))


def splines(world, net, hubs, spots):
    routes = json.loads((HERE / "routes.json").read_text())

    def strip(kind, a, a_xy, b, b_xy, waters, dry=()):
        assert lookup_key(a, b, kind) not in net.lookup
        x0, y0, c = world.crop(waters)
        for x, y in [a_xy, b_xy, *dry]:  # room for ends and canals outside the water
            assert 1 <= x - x0 < c.shape[1] - 1 and 1 <= y - y0 < c.shape[0] - 1, (x, y)
        mask = np.isin(c, waters)
        for x, y in [a_xy, b_xy, *dry]:
            x, y = int(x) - x0, int(y) - y0
            mask[y - 1:y + 2, x - 1:x + 2] = True
        path = cheapest(mask, (int(a_xy[0]) - x0, int(a_xy[1]) - y0), (int(b_xy[0]) - x0, int(b_xy[1]) - y0))
        crossed = sum(not mask[y, x] for x, y in path)
        points = spaced(path)
        net.add_strip(kind, a, b, [(x + x0 + 0.5, MAP_H - (y + y0 + 0.5)) for x, y in points])
        return "%d points, %d px over land" % (len(points), crossed)

    anchor = {GULF: Splnet.naval_id(GULF_ID)}
    place = {}
    gx, gz = net.anchors[anchor[GULF]]
    place[GULF] = (gx, MAP_H - gz)
    for water, (x, y) in hubs.items():
        anchor[water] = Splnet.naval_id(LAKES[water][1])
        assert anchor[water] not in net.anchors
        # a hub lies on its sea_from_spline point, so it has that file's height
        net.anchors[anchor[water]] = (float(x), float(MAP_H - 1 - y))
        place[water] = (x, y)
    for a, b, name, start, stop, _, route in CROSSINGS:
        chain = [(start[0], MAP_H - start[1])] + routes.get(route, []) + [(stop[0], MAP_H - stop[1])]
        if route and math.dist(chain[0], chain[1]) > math.dist(chain[0], chain[-2]):
            chain[1:-1] = chain[-2:0:-1]
        dry = [p for q, r in zip(chain, chain[1:]) for p in line_px(q, r)]
        print("  %s: %s" % (name, strip(T_NAVAL, anchor[a], place[a], anchor[b], place[b], [a, b], dry)))
    for key, (_, lake) in PORTS.items():
        pid = Splnet.naval_id(world.state_id[key])
        assert pid not in net.anchors, key
        x, y = spots[key]
        net.anchors[pid] = (float(x), float(MAP_H - y))
        print("  %s: %s" % (key, strip(T_COASTAL, pid, (x, y), anchor[lake], place[lake], [lake])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vanilla", type=Path, required=True)
    ap.add_argument("--no-port-points", action="store_true",
                    help="give the seven new port provinces no harbor point, as vanilla's ports have none (untested)")
    args = ap.parse_args()
    van = args.vanilla
    raw = (van / "spline_network.splnet").read_bytes()
    net = Splnet(raw)
    assert net.dump() == raw, "splnet.py does not reproduce this file"

    edit_default_map()
    edit_terrain()
    edit_seas()
    edit_adjacencies()
    edit_ports()
    world = Map()
    for key, (province, lake) in PORTS.items():
        assert world.state[province] == key and world.exits[key] == LAKES[lake][1], key

    print("Route points")
    text, hubs = lanes(world, read(van / "naval_network.txt"), not args.no_port_points)
    write(MOD / "common/travel_network/naval_network.txt", text)
    text, spots = port_pictures(world, read(van / "generated_map_object_locators_port.txt"))
    write(MOD / "gfx/map/map_object_data/generated_map_object_locators_port.txt", text)
    print("Naval splines")
    splines(world, net, hubs, spots)
    out = MOD / "gfx/map/spline_network/spline_network.splnet"
    out.write_bytes(net.dump())
    Splnet(out.read_bytes())


if __name__ == "__main__":
    main()
