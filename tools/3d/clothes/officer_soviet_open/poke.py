"""The clipping check with the open tunic's layers: flaps, boards, tabs, ribbons, the order, buttons and the belt lie on the coat."""
import sys

import numpy as np

from base import common
import belt

common(globals(), of="officer_west", LAYERS=[
    ("skin", "shirt stand tie front back sleeve lapel collar cuff trousers flap strap under"), ("shirt_front stand", "shirt_collar tie front lapel collar"), ("tie", "front lapel"),
    ("shirt_collar", "front lapel collar"), ("trousers", "front back flap"), ("wrist", "cuff sleeve"), ("cuff_l", "sleeve_l"), ("cuff_r", "sleeve_r"), ("front_r lapel_r", "front_l lapel_l"),
    ("front_l", "lapel_l collar flap_l ribbons button"), ("front_r", "lapel_r collar flap_r order"), ("front sleeve back", "strap"), ("back", "collar"), ("lapel", "collar"),
    ("collar", "tab button_tab"), ("strap", "star button_strap")])


BELT = [("skin", "belt"), ("front back flap", "belt"), ("belt", "buckle")]


def worn(G, entity):
    """The mesh this cloth wears: with the belt if its name says so."""
    on = entity.endswith("_belt_entity")
    G = belt.worn(G) if on else G
    LAYERS.extend(BELT if on else [])                                # noqa: F821
    keep = ~np.isin(G["piece"], [G["names"].index(k) for k in (belt.DROPPED if on else belt.PIECES)])
    at = np.cumsum(keep) - 1
    return dict(G, tri=at[G["tri"][keep[G["tri"]].all(1)]], **{k: G[k][keep] for k in ("stand", "stand_n", "piece", "rc")})


if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2:] or ["plain"])                    # noqa: F821
