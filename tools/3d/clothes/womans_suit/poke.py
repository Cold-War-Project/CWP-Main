"""Looks for one layer of the woman's suit coming through another, in all her poses and on all builds: the common poke.py with her
body and her layers.  python3 poke.py ENTITY [look ...]"""
from hers import hers


def inner(entity):
    """The last build's mesh with the blouse of this entity. The strip inside the jacket's collar lies under everything by right, so
    it does not count as collar."""
    G = pickle.load(open(WORK + "/game_%s.pkl" % ("bow" if "_bow_" in entity else "collar"), "rb"))
    G["names"] = [n.replace("collar_stand", "inside") for n in G["names"]]
    return G


hers(globals(), swap=[
    ("(p[:, 1] > 8) & (p[:, 1] < 146)", "(p[:, 1] > 40) & (p[:, 1] < 135)"), ("h[:, 1] < 145", "h[:, 1] < 134"),      # hem of the skirt, edge of the blouse's collar
    ('("trousers", "cuff_l", "cuff_r")', '("skirt", "cuff_l", "cuff_r")'),
    ("female_body_bs_%s.mesh\" % s, SHRUNK", "female_body_bs_%s.mesh\" % BUST.get(s, s), SHRUNK"),
    ("from stand import", "from gameview import BUST\nfrom stand import"),
    ('pickle.load(open(WORK + "/game.pkl", "rb"))', 'inner(entity)')],
     # No woman of 15 or more has anything of the child's shape, so those builds are left out. Most of the others are test extremes:
     # the game's genes give a grown woman at most fat 0.45, thin or thick 0.5, gaunt 1, old 0.4. "heaviest" and the ones after it are that far.
     LOOKS=lambda common: dict({k: v for k, v in common.items() if "infant" not in k}, **{
         "bust small": {"bustsizemin": 1}, "bust full": {"bustsizemax": 1}, "fat full": {"fat": 0.8, "bustsizemax": 0.8},
         "heaviest": {"fat": 0.45}, "heavy short": {"fat": 0.45, "thick": 0.5}, "heavy old tall": {"fat": 0.3, "old": 0.4, "thin": 0.5}, "gaunt tall": {"gaunt": 0.8, "thin": 0.5}}),
     LAYERS=[("skin", "shirt stand bow front back sleeve lapel collar cuff skirt"), ("shirt_front shirt_yoke stand", "shirt_collar bow front lapel collar"), ("shirt_collar bow_band", "front lapel collar"),
             ("front lapel collar bow_end", "bow_loop bow_knot"), ("bow_band", "bow_knot"),      # the bow's ends run in under the lapels by right
             ("skirt", "front back"), ("wrist", "cuff sleeve"), ("cuff_l", "sleeve_l"), ("cuff_r", "sleeve_r"), ("front_r lapel_r", "front_l lapel_l"),
             ("front_l", "lapel_l collar flap_l button"), ("front_r", "lapel_r collar flap_r"), ("back", "collar"), ("lapel", "collar")],
     CLOSE={"wrist l": "bn_l_wrist", "wrist r": "bn_r_wrist", "hips": (0, 78, -4), "neck": "bn_h_neck_1"})
