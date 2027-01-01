"""The open tunic's game mesh: the western tunic's step, with the places that its trimmings have in the pattern slots
(officer_soviet/dyes.py). Step 4."""
import pickle

from base import common
from boards import in_stripes
from officer_parts import laid_as_seen

FRONTS = (("l", "front_l"), ("r", "front_r"))
RIDES = [(k + t, base) for t, front in FRONTS for k, base in (("flap_", (front,)), ("strap_", (front, "back")), ("under_", ("strap_" + t,)), ("tab_", ("collar",)))] + [
    ("ribbons_0", ("front_l",)), ("ribbons_1", ("front_l",))] + [("belt_" + t, ("front_l", "front_r", "back")) for t in "lr"]
METAL = [("button_%d" % i, ("front_l",)) for i in range(4)] + [("order_r", ("front_r",))] + [(k + t, (base + t,)) for t in "lr" for k, base in (
    ("button_strap_", "strap_"), ("star_0_", "strap_"), ("star_1_", "strap_"), ("star_2_", "strap_"), ("button_tab_", "tab_"))] + [("buckle", ("belt_l", "belt_r"))]
STRIPES = dict(edging=0, legs=1, stars=2, metal=3, cuff=3)
PIPING = 8.4, 8.65                                                   # round the cuff, from the sleeve's end up
common(globals(), of="officer_west", RIDES=RIDES, METAL=METAL, STRIPES=STRIPES, BRAID=PIPING, lines=[('n.startswith(("tab_", "under_"))', 'n.startswith(("tab_", "under_", "belt_"))')])


flattened = charts                                                   # noqa: F821


def charts(parts, pieces):
    return laid_as_seen(flattened(parts, pieces), pieces)


def grain(parts, pieces):
    out = in_stripes(suit_grain(parts, pieces), parts, pieces, STRIPES, braid_rows, CM_PER_REPEAT)      # noqa: F821
    for d, p in zip(parts, pieces):
        if p.name.startswith("belt"):                                # as gold as the boards' lace
            out[p.name] = d["flat"] - (d["flat"].min(0) + d["flat"].max(0)) / 2 + [0, CM_PER_REPEAT / 8]      # noqa: F821
    return out


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))           # noqa: F821
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    G = build(pieces, d["jacket"], d["laid"])                        # noqa: F821
    G["ring"] = next(p.ring for p in pieces if p.name == "belt_l")      # (belt.py)
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))                   # noqa: F821
    report(G, pieces)                                                # noqa: F821
