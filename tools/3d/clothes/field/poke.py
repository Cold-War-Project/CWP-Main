"""The common check for one layer coming through another, with the field jacket's layers. The throat in the open collar is meant
to be seen: it does not count as skin that cloth should cover."""
import ast
from pathlib import Path

from run import like

ours = dict(__file__=__file__, __name__="field_poke")
like(ours, LAYERS=[("skin", "shirt stand front back sleeve band collar chest skirt strap cuff trousers"), ("shirt", "front back band collar stand"), ("stand", "collar"), ("trousers", "front back band skirt"),
                   ("wrist", "cuff sleeve"), ("front_r", "front_l band"), ("front_l", "band"), ("front_l", "chest_bag_l"), ("front_l", "skirt_bag_l"), ("front_r", "chest_bag_r"), ("front_r", "skirt_bag_r"),
                   ("chest_bag", "chest_flap"), ("skirt_bag", "skirt_flap"), ("front", "collar"), ("back", "collar"), ("sleeve_l", "cuff_tab_l"), ("sleeve_r", "cuff_tab_r")])
common_covered = ours["covered"]


def covered():
    body, neck, wrist = common_covered()
    B, H = ours["BODY"], ours["HEAD"]
    throat = lambda q: ((q[..., 2] < -3) & (q[..., 1] > 138) & (abs(q[..., 0]) < 9)).any(1)
    return body & ~throat(B.p[B.tri]), neck & ~throat((H.p + ours["HEAD_AT"])[H.tri]), wrist


ours["covered"] = covered
if __name__ == "__main__":                                           # the common file's own last block
    exec(compile(ast.Module(ast.parse((Path(__file__).resolve().parent.parent / "poke.py").read_text(encoding="utf-8")).body[-1].body, []), "poke.py", "exec"), ours)
