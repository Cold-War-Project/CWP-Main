"""What stands along the shore: the town side of every port, lighthouses, a buoy, coastal batteries and treaty ports.

    blender --background --factory-startup -t 5 --python-exit-code 1 --python tools/3d/waterfront.py -- [OUT_DIR] [mesh names]

Original models on the port sheet cwp_port_01, which docks.py paints. A model file that does not exist yet is skipped.
Port centres stand at the landward end of the finger piers of docks.py: their edge is at -y, their quay 0.08 high.
Like the piers, and unlike houses, they do not follow the terrain, so everything needs walls down to docks.DEEP.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import docks
import kit
import pdxdata

# mesh: (file in models/, argument of its build() or None, triangles)
CENTRE, SMALL = (4500, 1600, 500), (2200, 800, 250)
MODELS = {"cwp_port_centre_%s_%02d" % (region, i): ("port_centre_" + region, i, CENTRE if i == 1 else SMALL)
          for region in ("europe", "latin", "asia", "arab", "africa") for i in (1, 2)}
MODELS.update({
    "cwp_lighthouse_01": ("lighthouse", 1, (1200, 500, 200)),
    "cwp_lighthouse_02": ("lighthouse", 2, (1200, 500, 200)),
    "cwp_buoy_01": ("buoy", None, (700, 300, 100)),
    "cwp_strait_battery_01": ("strait_battery", None, (2800, 900, 250)),
    "cwp_treaty_port_01": ("treaty_port", None, (5000, 1800, 600)),
})


def walk(node, path=""):
    yield path, node
    for child in getattr(node, "children", []):
        yield from walk(child, path + "/" + child.name)


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_port"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = docks.paint()
    sheet.save(out, docks.TEXTURE)
    for name, (file, variant, limit) in MODELS.items():
        if not kit.wanted(name):
            continue
        if not (HERE / "models" / (file + ".py")).exists():
            print("SKIPPED %s: no models/%s.py yet" % (name, file), flush=True)
            continue
        build = kit.model(file)
        if variant:
            build = build(variant)
        docks.publish(out, name, [build(sheet, i) for i in range(3)])
        if file in ("lighthouse", "buoy", "strait_battery"):  # stand alone on the map, with no building behind them to ask
            asset = out / (name + ".asset")
            asset.write_text(asset.read_text("utf-8").replace(' "EMISSIVE_NIGHT_RANDOM" "SOL_VISUALS" "HUB_BUILDING"', ""), "utf-8", newline="\n")
        count, spots = [0, 0, 0], []
        for path, node in walk(pdxdata.parse((out / (name + ".mesh")).read_bytes())):
            if node.get("tri") is not None and "_LOD_" in path:
                level = int(path.split("_LOD_")[1][0])
                count[level] += len(node.get("tri")) // 3
                spots += [np.array(node.get("p")).reshape(-1, 3)] if level == 0 else []
        spots = np.concatenate(spots)  # the game's axes: y is up
        print("BUILT %s %s x %.2f..%.2f z %.2f..%.2f top %.2f%s" % (
            name, count, *(m(spots[:, i]) for i in (0, 2) for m in (min, max)), spots[:, 1].max(),
            "" if all(a <= b for a, b in zip(count, limit)) else "  OVER BUDGET %s" % (limit,)), flush=True)


if __name__ == "__main__":
    main()
