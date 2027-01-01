#!/usr/bin/env python3
"""Take the trees out of the canals of the Great Lakes, as vanilla's own tree files leave out the beds of its canals.

    python3 tools/great_lakes/build_trees.py --vanilla DIR

DIR is a copy of vanilla's gfx/map/map_object_data (1.15.3; the .bin files of trees and bushes are enough). Every tree has
a fixed place there: ten float32 a tree, x, y, z (from the bottom of the map), turn (4), size (3). The script writes a
same-name copy, without the trees that stand in a canal or its lock houses, of each file that has any, and removes our
copies of the others. It does not read the trees that vanilla lists in generated/*.txt (pine_sparse, bush_02, cypress):
none stood in a canal in 1.15.3, so look again when a route or the game changes. Run it again after build_models.py has changed a route and after a game update.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_models import CANALS, MAP_H, MOD, WIDTH, smooth  # noqa: E402

CLEAR = 1.5        # from the middle of the canal: bank at 0.85, and the crown of a tree
HOUSE, CLEAR_HOUSE = WIDTH / 2 + 0.9, 1.0
OUT = MOD / "gfx/map/map_object_data"
KINDS = ("oak_*.bin", "pine_*.bin", "bush_*.bin")


def cleared():
    """(centre line, lock houses) of each canal, in map units from the bottom left."""
    routes = json.loads((HERE / "routes.json").read_text())
    for name, locks in CANALS.items():
        line, _ = smooth(routes[name], 5 if len(routes[name]) > 10 else 1)
        line = np.stack([line[:, 0], MAP_H - line[:, 1]], 1)
        along = np.gradient(line, axis=0)
        along /= np.linalg.norm(along, axis=1)[:, None]
        at = [round((len(line) - 1) * (k + 1) / (locks + 1)) for k in range(locks)]
        houses = [line[i] + HOUSE * np.array([along[i][1], -along[i][0]]) for i in at]
        yield name, line, houses


def standing_in(p, line, houses):
    bad = np.zeros(len(p), bool)
    near = np.flatnonzero(((p > line.min(0) - 4) & (p < line.max(0) + 4)).all(1))
    q = p[near]
    for a, v in zip(line, np.diff(line, axis=0)):
        t = np.clip((q - a) @ v / (v @ v), 0, 1)
        bad[near] |= np.linalg.norm(q - a - t[:, None] * v, axis=1) < CLEAR
    for h in houses:
        bad[near] |= np.linalg.norm(q - h, axis=1) < CLEAR_HOUSE
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vanilla", type=Path, required=True)
    van = ap.parse_args().vanilla
    assert van.resolve() != OUT.resolve(), "DIR must be vanilla's folder, not the mod's"
    files = sorted(f for kind in KINDS for f in van.glob(kind))
    assert files, "no tree files in %s" % van
    canals, gone = list(cleared()), {}
    for f in files:
        trees = np.fromfile(f, "<f4").reshape(-1, 10)
        bad = np.zeros(len(trees), bool)
        for name, line, houses in canals:
            hit = standing_in(trees[:, [0, 2]].astype(float), line, houses)
            gone[name] = gone.get(name, 0) + int(hit.sum())
            bad |= hit
        if bad.any():
            trees[~bad].tofile(OUT / f.name)
            print("%s: %d of %d trees taken out" % (f.name, bad.sum(), len(trees)))
        else:
            (OUT / f.name).unlink(missing_ok=True)
    print(gone)


if __name__ == "__main__":
    main()
