"""Measure every new building mesh and write gfx/map/building_config/cwp_buildings.txt.

    <python with numpy> tools/3d/building_config.py
"""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/3d"))
import pdxdata


def walk(node, path=""):
    yield path, node
    for child in getattr(node, "children", []):
        yield from walk(child, path + "/" + child.name)


out = ["# Cold War Project: grid size, scaffolding and particles for the models in gfx/models/buildings/cwp_*.",
       "# Added to vanilla's default.txt, which has the same entries for its own meshes. size is the width in grid cells.", ""]
for f in sorted((ROOT / "gfx/models/buildings").glob("cwp_*/*.mesh")):
    if "port_" in f.name and "airport" not in f.name:
        continue  # vanilla has no entry for port pieces either
    text = f.with_suffix(".asset").read_text("utf-8")
    data = pdxdata.parse(f.read_bytes())
    low, high = np.full(3, 9e9), np.full(3, -9e9)
    for path, node in walk(data):
        if "LOD_0_mesh" in path and node.get("p") is not None:
            p = np.array(node.get("p")).reshape(-1, 3)
            low, high = np.minimum(low, p.min(0)), np.maximum(high, p.max(0))
    if not np.isfinite(low).all() or (high < low).any():
        continue  # no plain mesh: the buoy, which is no building
    reach = max(abs(low[0]), abs(high[0]), abs(low[2]), abs(high[2]))
    print(f.stem, "x %.2f..%.2f  z %.2f..%.2f  top %.2f" % (low[0], high[0], low[2], high[2], high[1]))
    size = 1 if reach <= 0.56 else 2 if reach <= 1 else 3 if reach <= 1.6 else 4
    parts = []
    for name in ("locator_chimney_3", "locator_chimney_2", "locator_chimney", "locator"):
        if "{ %s = " % name in text:
            parts.append('\t\t"%s" = "%s"' % (name, "particle_skyscraper_light" if name == "locator" else "infrastructure/factory_smoke"))
    build = "skyscraper" if "centre_tower" in f.name else {1: "2x2", 2: "4x4", 3: "6x6", 4: "6x6"}[size]
    if "farm_" in f.name:
        build = "3x3"  # as vanilla: scaffolding round the farmyard, not over the fields
    out.append("%s_mesh = {\n\tsize = %d" % (f.stem, size))
    if parts:
        out.append("\tparticles = {\n" + "\n".join(sorted(parts)) + "\n\t}")
    out.append('\tconstruction_entity = "building_construction_%s_entity"\n}\n' % build)
target = ROOT / "gfx/map/building_config/cwp_buildings.txt"
target.parent.mkdir(exist_ok=True)
target.write_bytes(b"\xef\xbb\xbf" + "\n".join(out).encode("utf-8"))
