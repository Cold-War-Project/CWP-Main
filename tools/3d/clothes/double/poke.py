"""The clipping check with this suit's layers: two fronts one over the other, six buttons. The turned edges of what is sewn on run on down into
the cloth below, where nobody sees them, so they do not count as covered by it. ENTITY may also be a folder with a trial build."""
import sys
from pathlib import Path

import run
from garment import common


def feet(G, pieces):
    """The triangles of the game mesh that are such feet."""
    from gamemesh import turned_under
    rc, of = G["rc"][G["tri"]].mean(1)[:, None], G["piece"][G["tri"][:, 0]]
    out = [turned_under(p, rc)[:, 0] & (of == i) for i, p in enumerate(pieces) if not p.name.startswith("sleeve")]
    return sum(out) > 0


common(globals(), LAYERS=[
    ("skin", "shirt stand tie front back sleeve lapel collar cuff trousers flap lining"), ("shirt_front stand", "shirt_collar tie front lapel collar"), ("tie", "front lapel"),
    ("shirt_collar", "front lapel collar"), ("trousers", "front back flap lining"), ("wrist", "cuff sleeve"), ("cuff_l", "sleeve_l"), ("cuff_r", "sleeve_r"), ("front_r lapel_r", "front_l lapel_l"),
    ("front_l", "lapel_l collar flap_l welt button_0 button_1 button_2 button_3 button_4"), ("front_r", "lapel_r collar flap_r button_5"), ("back", "collar flap"), ("welt", "lapel_l"),
    ("lapel", "collar")],
    lines=[('        self.pairs.append(("shirt", ',
            '        foot = np.r_[np.zeros(len(b) + len(n), bool), feet(G, pickle.load(open(WORK + "/pieces.pkl", "rb")))]\n'
            '        self.pairs = [(k, i, o if k.startswith("skin") else o & ~foot) for k, i, o in self.pairs]\n'
            '        self.pairs.append(("shirt", ')])

if __name__ == "__main__":
    if Path(sys.argv[1]).is_dir():
        from export import CLOTHS, NAME
        from gameview import wear_file
        wear_file(next(Path(sys.argv[1]).glob("*.asset")))
        sys.argv[1] = "%s_%s_entity" % (NAME, CLOTHS[0])
    text = Path(run.__file__).with_name("poke.py").read_text(encoding="utf-8")
    exec(text[text.index('if __name__ == "__main__":'):])
