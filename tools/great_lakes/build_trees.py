#!/usr/bin/env python3
"""Take the trees out of the canals of the Great Lakes, as vanilla's own tree files leave out the beds of its canals.

    python3 tools/great_lakes/build_trees.py --vanilla DIR

DIR is a copy of vanilla's gfx/map/map_object_data (1.15.3; the .bin files of trees and bushes are enough). Every tree has
a fixed place there: ten float32 a tree, x, y, z (from the bottom of the map), turn (4), size (3). The script writes a
same-name copy, without the trees that stand in a canal or its lock houses, of each file that has any, and removes our
copies of the others. It does not read the trees that vanilla lists in generated/*.txt (pine_sparse, bush_02, cypress):
none stood in a canal in 1.15.3, so look again when a route or the game changes. Run it again when
routes.py moves a route, a lock or a bridge, and after a game update.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from routes import CANALS, MOD, Route  # noqa: E402

CROWN = 0.65       # room for the crown of a tree beside the crest of a bank (at 0.82) or the works of a lock
OUT = MOD / "gfx/map/map_object_data"
KINDS = ("oak_*.bin", "pine_*.bin", "bush_*.bin")


def cleared():
    """The ground each canal takes: name and rows of (east, north, radius), a quarter of a map unit apart."""
    for name in CANALS:
        route, spots = Route(name), []
        landings = [(s, side) for s, kind, side in route.props if kind in ("landing", "silo", "ore")]
        for s in np.arange(route.start, route.end, 0.25):
            c, n = route.frame(s)
            spots.append((*c, 0.82 + CROWN))
            for side in (1, -1):
                edge = max(route.shore(s, side).back + route.shore(s, side).shift, *(site_edge(q, s, side) for q in route.sites), 0) if route.sites else 0.82
                if any(abs(s - t) < 1.1 and side == k for t, k in landings):
                    edge = max(edge, 1.30)
                if route.shore(s, side).crest - route.ground(*(c + n * side * (edge + 0.4))) > 0.2:
                    edge += 0.55  # a high embankment: its slope too
                if edge > 0.9:
                    spots += [(*(c + n * side * off), CROWN) for off in np.arange(0.5, edge + 0.01, 0.25)]
        for s, _, angle in route.bridges:
            a, c = np.radians(angle), route.at(s)[0]
            spots += [(c[0] + np.cos(a) * d, c[1] + np.sin(a) * d, 0.5) for d in np.arange(-3, 3.01, 0.25)]
        yield name, np.array(spots)


def site_edge(site, s, side):
    if abs(s - site.s) > site.half:
        return 0
    return (site.left if side * site.way > 0 else site.right).back


def standing_in(p, spots):
    bad = np.zeros(len(p), bool)
    near = np.flatnonzero(((p > spots[:, :2].min(0) - 4) & (p < spots[:, :2].max(0) + 4)).all(1))
    for i in near:
        bad[i] = (np.hypot(*(spots[:, :2] - p[i]).T) < spots[:, 2]).any()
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
        for name, spots in canals:
            hit = standing_in(trees[:, [0, 2]].astype(float), spots)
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
