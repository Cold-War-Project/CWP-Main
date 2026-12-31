"""The closed tunic's game mesh: the western tunic's step with a stand collar, and with the places that its trimmings have in the pattern
slots (dyes.py). Step 4.
"""
import pickle

import numpy as np

from base import common
from boards import in_stripes
from officer_parts import laid_as_seen
from suit_parts import DEEP

FRONTS = (("l", "front_l"), ("r", "front_r"))
RIDES = [(k + t, base) for t, front in FRONTS for k, base in (("pflap_", (front,)), ("strap_", (front, "back")), ("under_", ("strap_" + t,)))] + [("ribbons_0", ("front_l",))]
METAL = [("button_%d" % i, ("front_l",)) for i in range(5)] + [("order_r", ("front_r",))] + [(k + t, (base + t,)) for t in "lr" for k, base in (
    ("button_flap_", "pflap_"), ("button_strap_", "strap_"), ("star_0_", "strap_"), ("star_1_", "strap_"), ("star_2_", "strap_"))]
# Which stripe of the trimmings' patterns a piece lies in; each slot gives it another colour there (dyes.py)
STRIPES = dict(edging=0, legs=1, stars=2, metal=3, cuff=3)
PIPING = 8.4, 8.65                                                   # round the cuff, from the sleeve's end up
MINE = [
    (("    m = where(\"shirt_front\")", "    for i, p in enumerate(pieces):\n        if p.kind == \"button\":                                       # stiff: moves as one\n"), ""),      # there is no shirt
    ("of(\"lapel\", \"collar\"), of(", "of(\"lapel\"), of("),        # nothing lies round a shirt collar
    ("    neck = onto(q[lapels], q, part(of(\"shirt_collar\")))\n", "    neck = onto(q[lapels], q, part(shell))\n    stand = Stand(G, name, part)\n"),
    ("tight, np.minimum(above(q[tight], way[tight], skin()), 0.35), ", "tight, 0, "),      # nor a shirt cuff
    ("            lack = max(lack.max(), np.clip(off - above((q + even)[tight], way[tight], skin(s)), 0, 2).max())\n", "            lack = lack.max()\n"),
    (("        t = np.clip(step((np.abs(q[:, 0]) - 1.5)", "        d = np.where((shell | ring | legs)[:, None], keep_clear("), ""),
    ("        for m, near_end, tight, off, k, way in wrists:", "        stand.move(d, U[s], skin(s))\n        for m, near_end, tight, off, k, way in wrists:")]
common(globals(), of="officer_west", RIDES=RIDES, METAL=METAL, STRIPES=STRIPES, BRAID=PIPING, lines=[("common(globals(), lines=[\n", "common(globals(), lines=MINE + [\n")])
on_the_coat = on_the_cloth                                           # noqa: F821


def shapes(G, pieces):
    """There are no lapels to roll and no shirt under them: only the skin of the neck has to stay inside."""
    suit_shapes(G, pieces)                                           # noqa: F821
    neck.clear(G, parts=("collar", "liner", "front", "back"))        # noqa: F821
    normals_again(G)                                                 # noqa: F821


def height(G, m):
    """Of points of the collar: 1 at its upper edge, 0 at its foot and below."""
    r = G["rc"][m, 0]
    top, end = r[r > 1].min(), r.max()
    return np.clip(1 - (r - top) / (end - top) * (1 + DEEP / 4.3), 0, 1)


def on_the_cloth(G, W, where):
    """The collar's foot goes with the cloth, its upper edge with the breast bone alone, like the stand collars of the game: a stiff ring that
    keeps its form while the shoulders move. The liner goes with the collar."""
    V, tri = G["stand"], G["tri"]
    m = where("collar")
    t, b, _ = onto(V[m], V, tri[where("front_l", "front_r", "back")[tri[:, 0]]])      # noqa: F821
    k = step(height(G, m) / 0.75)[:, None]                           # noqa: F821
    W[m] = (W[t] * b[..., None]).sum(1) * (1 - k)
    W[m, BONES.index("bn_sp_thoracic")] += k[:, 0]                   # noqa: F821
    n = where("liner")
    t, b, _ = onto(V[n], V, tri[m[tri[:, 0]]])                       # noqa: F821
    W[n] = (W[t] * b[..., None]).sum(1)
    return on_the_coat(G, W, where)


class Stand:
    """How the stand collar changes with the body: its foot stays on the coat, its upper edge follows the neck and keeps off it. Both halves
    move alike, though one front lies on the other."""

    def __init__(self, G, name, part):
        q = self.q = G["p"]
        self.ring, self.linen = name == "collar", name == "liner"
        self.foot = onto(q[self.ring], q, part(np.isin(name, ("front_l", "front_r", "back"))))      # noqa: F821
        self.on = onto(q[self.linen], q, part(self.ring))            # noqa: F821
        self.k = step(height(G, self.ring) / 0.9)[:, None]           # noqa: F821
        self.pair = {n: self.mirror(G["rc"][m]) for n, m in (("ring", self.ring), ("linen", self.linen))}
        self.way = unit((q - [0, 0, -3.5]) * [1, 0, 1])              # noqa: F821  (out from the neck's middle)
        self.columns = G["rc"][:, 1]

    @staticmethod
    def mirror(rc):
        at = {(round(r, 2), round(c, 2)): i for i, (r, c) in enumerate(rc)}
        end = rc[:, 1].max() + rc[:, 1].min()
        return np.array([at.get((round(r, 2), round(end - c, 2)), i) for i, (r, c) in enumerate(rc)])

    def move(self, d, neck, flesh, room=0.30):
        """d: every point's shift so far; neck: the shift that follows body and neck alone; flesh: the skin of this shape."""
        ride = lambda at: (d[at[0]] * at[1][..., None]).sum(1)
        even = lambda x, pair: (x + x[pair] * [-1, 1, 1]) / 2
        ring, linen = self.ring, self.linen
        d[ring] = even(ride(self.foot) * (1 - self.k) + neck[ring] * self.k, self.pair["ring"])
        d[linen] = even(ride(self.on), self.pair["linen"])
        # where the neck comes close, collar and liner give way together, a hand's breadth round about it
        top = linen & (self.q[:, 1] > np.percentile(self.q[linen, 1], 55))
        lack = np.clip(room - above((self.q + d)[top], self.way[top], flesh), 0, 2.5)      # noqa: F821
        c = self.columns[top] / self.columns[linen].max()
        for m, scale in ((ring, self.columns[ring].max()), (linen, self.columns[linen].max())):
            near = np.exp(-(((self.columns[m] / scale)[:, None] - c[None]) / 0.07) ** 2) * lack[None]
            d[m] += self.way[m] * (near.max(1) * (self.k[:, 0] if m is ring else 1))[:, None]


flattened = charts                                                   # noqa: F821


def charts(parts, pieces):
    return laid_as_seen(flattened(parts, pieces), pieces)


def grain(parts, pieces):
    return in_stripes(suit_grain(parts, pieces), parts, pieces, STRIPES, braid_rows, CM_PER_REPEAT, piped=("collar",))      # noqa: F821


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))           # noqa: F821
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    G = build(pieces, d["jacket"], d["laid"])                        # noqa: F821
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))                   # noqa: F821
    report(G, pieces)                                                # noqa: F821
