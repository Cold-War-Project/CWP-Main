"""Hair under the game's low hats.   python hats.py OUT.png ENTITY[,..] HAT[,..] [COLOUR]"""
import sys

import view
from gameview import Character, picture, sheet

if __name__ == "__main__":
    out, hair, hats = sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(",")
    col = sys.argv[4] if len(sys.argv) > 4 else "brown"
    ims = []
    for e in hair:
        for h in hats:
            for t in (0, 45, 150):
                c = Character("idle1_1", 60, skin=view.SKIN).hair(e + "_entity", view.COLOUR[col])
                if h != "none":
                    c.wear(h + "_entity", tags=())
                ims.append(picture([c], "camera_head", (300, 330), turn=t, zoom=1.7, shift=(0, .03)))
    sheet(ims, 3 * len(hats)).save(out)
