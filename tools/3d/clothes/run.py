"""Runs a step for another garment: its folder holds only the files that differ from the two-button suit's (its cut, its
names); every other file comes from here.
    python3 run.py GARMENT_DIR suit_drape          then suit_parts, pieces, gamemesh, export OUT_DIR, bake OUT_DIR 2048, poke ENTITY all
Give each garment a work folder of its own in CWP_CLOTHES_WORK.
"""
import runpy
import sys
from pathlib import Path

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
