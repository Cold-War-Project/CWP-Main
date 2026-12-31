"""The clipping check with the closed tunic's layers: collar, flaps, boards, ribbons and buttons lie on the coat."""
import sys

from base import common

common(globals(), of="officer_west", LAYERS=[
    ("skin", "liner front back sleeve collar trousers pflap strap under"), ("liner", "collar front back"), ("trousers", "front back"), ("wrist", "sleeve"),
    ("front_r", "front_l"), ("front_l", "collar pflap_l ribbons button"), ("front_r", "collar pflap_r button_flap_r order"), ("front sleeve back", "strap"), ("back", "collar"), ("strap", "star button_strap")])

if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2:] or ["plain"])                    # noqa: F821
