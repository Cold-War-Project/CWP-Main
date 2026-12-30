"""Our hair and vanilla's on the same head, in the game's light.
    python view.py OUT.png ENTITY[,ENTITY...] [brown,grey,black,white,blond] [view,view...] [WIDTHxHEIGHT] [zoom]
views: front left right side side2 back back2 above"""
import sys

from skull import *                                   # noqa: paths
import gameview as gv
from gameview import Character, picture, sheet

gv._assets.clear()
_find = gv.find_asset
gv.find_asset = lambda e, roots=None: _find(e, roots or (gv.MOD / "gfx/models/portraits/cwp_hair", gv.Path(gv.ROOT)))

COLOUR = dict(brown=(0.36, 0.66), grey=(0.012, 0.32), black=(0.25, 0.96), white=(0.0, 0.08), blond=(0.1, 0.45), greybrown=(0.10, 0.62), greyblack=(0.05, 0.84))
VIEW = dict(front=(0, 0), left=(42, 0), right=(-42, 0), side=(88, 0), side2=(-88, 0), back=(180, 0), back2=(140, 12), above=(20, 130), top=(-25, 60))
SKIN = (0.25, 0.12)


def shot(entity, colour="brown", view="front", size=(420, 480), zoom=1.75, clip="idle1_1", shapes=None, show=0, ss=3, light="environment_standard"):
    c = Character(clip, 60, shapes, skin=SKIN)
    if entity:
        c.hair(entity, COLOUR[colour])
    turn, lift = VIEW[view]
    return picture([c], "camera_head", size, turn=turn, lift=lift, zoom=zoom, shift=(0, 0.03 + 0.12 * max(0, zoom - 1.75)), show=show, ss=ss, env=light)


if __name__ == "__main__":
    out, ents = sys.argv[1], sys.argv[2].split(",")
    cols = (sys.argv[3] if len(sys.argv) > 3 else "brown").split(",")
    views = (sys.argv[4] if len(sys.argv) > 4 else "front,left,right,side,back,above").split(",")
    size = tuple(int(x) for x in sys.argv[5].split("x")) if len(sys.argv) > 5 else (420, 480)
    zoom = float(sys.argv[6]) if len(sys.argv) > 6 else 1.75
    show = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    ents = [e if e.endswith("_entity") else e + "_entity" for e in ents]
    sheet([shot(e, c, v, size, zoom, show=show) for e in ents for c in cols for v in views], len(views)).save(out)
