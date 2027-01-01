"""The clipping check with the safari jacket's layers: collar, pockets, their flaps and the buttons lie on the jacket, and in
its short V bare throat and chest are seen by right. The turned edges of what is sewn
on run on down into the cloth below, where nobody sees them, so they do not count as covered by it."""
from pathlib import Path

import numpy as np

import run
from garment import common


def feet(G, pieces):
    """The triangles of the game mesh that are such feet."""
    from gamemesh import turned_under
    rc, of = G["rc"][G["tri"]].mean(1)[:, None], G["piece"][G["tri"][:, 0]]
    out = [turned_under(p, rc)[:, 0] & (of == i) for i, p in enumerate(pieces) if not p.name.startswith("sleeve")]
    return sum(out) > 0


SIDES = [("front_%s" % t, "collar bag_breast_%s bag_side_%s flap_breast_%s flap_side_%s" % (t, t, t, t)) for t in "lr"]
common(globals(), LAYERS=[
    ("skin", "inner front back sleeve collar trousers bag flap lining"), ("inner", "collar front back"), ("trousers", "front back bag flap lining"), ("wrist", "sleeve"),
    ("front_r", "front_l"), *SIDES, ("front_l", "button_0 button_1 button_2 button_3"), ("back", "collar bag flap"), ("bag", "flap"), ("flap", "button_breast button_side")],
    lines=[('        self.pairs.append(("shirt", ',
            '        foot = np.r_[np.zeros(len(b) + len(n), bool), feet(G, pickle.load(open(WORK + "/pieces.pkl", "rb")))]\n'
            '        self.pairs = [(k, i, o if k.startswith("skin") else o & ~foot) for k, i, o in self.pairs]\n'
            '        self.pairs.append(("shirt", ')])

_covered = covered                                                   # noqa: F821


def covered():
    """As in the common file, without what the open collar shows: the throat, and the middle of the chest down to where the fronts meet."""
    body, neck, wrist = _covered()

    def shown(p, tri, low):
        q = p[tri]
        return ((q[..., 2] < -2) & (np.abs(q[..., 0]) < 7.5) & (q[..., 1] > low)).any(1)
    return body & ~shown(BODY.p, BODY.tri, 135.5), neck & ~shown(HEAD.p + HEAD_AT, HEAD.tri, 130), wrist      # noqa: F821


if __name__ == "__main__":
    text = Path(run.__file__).with_name("poke.py").read_text(encoding="utf-8")
    exec(text[text.index('if __name__ == "__main__":'):])
