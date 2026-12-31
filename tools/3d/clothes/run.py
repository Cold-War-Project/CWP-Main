"""Runs a step for another garment: its folder holds only the files that differ from the two-button suit's (its cut, its
names); every other file comes from here.
    python3 run.py GARMENT_DIR suit_drape          then suit_parts, pieces, gamemesh, export OUT_DIR, bake OUT_DIR 2048, poke ENTITY all
Give each garment a work folder of its own in CWP_CLOTHES_WORK.

Where only numbers differ, the garment's file is a call of `like`: the common file of the same name with those numbers.
"""
import threads  # before numpy
import ast
import runpy
import sys
from pathlib import Path


def like(names, **own):
    """Fills `names` (the caller's globals()) with the common file of the same name, run as if the constants in `own` had been
    written there with these values: whatever the file works out from them follows. A function instead of a value is given
    the common file's value and returns ours."""
    common = Path(__file__).resolve().parent / Path(names["__file__"]).name
    tree, left = ast.parse(common.read_text(encoding="utf-8"), str(common)), set(own)
    for line in tree.body:
        if isinstance(line, ast.Assign) and isinstance(line.targets[0], ast.Name) and line.targets[0].id in own:
            left.discard(line.targets[0].id)
            ours = ast.parse("_own[%r]" % line.targets[0].id, mode="eval").body
            ours = ast.Call(ours, [line.value], []) if callable(own[line.targets[0].id]) else ours
            line.value = ast.copy_location(ours, line.value)
    if left:
        raise SystemExit("%s has no %s" % (common.name, ", ".join(sorted(left))))
    names["_own"] = own
    exec(compile(ast.fix_missing_locations(tree), str(common), "exec"), names)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    here = Path(__file__).resolve().parent
    own, step = Path(sys.argv[1]).resolve(), sys.argv[2].removesuffix(".py") + ".py"
    if not own.is_dir():
        raise SystemExit("no folder %s" % own)
    sys.path[:1] = [str(own), str(here), str(here.parent)]
    file = own / step if (own / step).exists() else here / step
    sys.argv = [str(file)] + sys.argv[3:]
    runpy.run_path(str(file), run_name="__main__")
