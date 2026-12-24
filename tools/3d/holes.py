"""List the faces of built models that are seen from behind, where the game draws nothing.

    blender --background --factory-startup --python tools/3d/holes.py -- FOLDER_OR_MESH [...] [--all]

Rays fall on each level of each mesh from ten directions above the horizon. A ray that meets the back of a face
first has found a face wound inside out, or an open shell. Prints the share of such rays and where most of them are
(x to port, y to the stern, z up, as in the model scripts). Without --all, only levels above 0.4 % are listed.
Thin rails and wires always give a few hits.
"""
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import pdxblender

VIEWS = [(math.cos(a), math.sin(a), h) for h, n in ((1.2, 6), (0.45, 4)) for a in (2 * math.pi * (k + 0.5) / n for k in range(n))]
FINE = 170  # rays along the longer side of the picture


def shares(tree, points):
    seen, backs, spots = 0, 0, Counter()
    for view in VIEWS:
        look = Vector(view).normalized()
        side = Vector((0, 0, 1)).cross(look).normalized()
        up = look.cross(side)
        flat = [(p.dot(side), p.dot(up)) for p in points]
        (a, b), (c, d) = (min(v) for v in zip(*flat)), (max(v) for v in zip(*flat))
        step = max(c - a, d - b) / FINE
        for i in range(int((c - a) / step)):
            for j in range(int((d - b) / step)):
                start = side * (a + (i + 0.5) * step) + up * (b + (j + 0.5) * step) + look * 60
                where, normal, _, _ = tree.ray_cast(start, -look)
                if where:
                    seen += 1
                    if normal.dot(look) < 0:
                        backs += 1
                        spots[tuple(round(v / 0.1) / 10 for v in where)] += 1
    return backs / max(seen, 1), spots


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    files = [f for a in args if a != "--all" for f in (sorted(Path(a).glob("*.mesh")) if Path(a).is_dir() else [Path(a)])]
    for file in files:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        levels = {}
        for obj in pdxblender.import_mesh(str(file)):
            if "decal" in obj.name or "flag" in obj.name:
                continue
            points, faces = levels.setdefault(obj["lod"], ([], []))
            base = len(points)
            points += [obj.matrix_world @ v.co for v in obj.data.vertices]
            faces += [[base + v for v in face.vertices] for face in obj.data.polygons]
        for level, (points, faces) in sorted(levels.items()):
            share, spots = shares(BVHTree.FromPolygons(points, faces), points)
            if share > 0.004 or "--all" in args:
                print("HOLES %s level %d: %.1f %%  %s" % (file.stem, level, share * 100, "  ".join("%s x%d" % q for q in spots.most_common(6))), flush=True)


if __name__ == "__main__":
    main()
