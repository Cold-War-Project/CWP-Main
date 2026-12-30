"""Looks for one layer of the woman's suit coming through another, in all her poses and on all builds: the common poke.py with her
body and her layers.  python3 poke.py ENTITY [look ...]"""
from hers import hers

hers(globals(), swap=[
    ("(p[:, 1] > 8) & (p[:, 1] < 146)", "(p[:, 1] > 40) & (p[:, 1] < 135)"), ("h[:, 1] < 145", "h[:, 1] < 134"),      # hem of the skirt, edge of the blouse's collar
    ('("trousers", "cuff_l", "cuff_r")', '("skirt", "cuff_l", "cuff_r")'),
    ("female_body_bs_%s.mesh\" % s, SHRUNK", "female_body_bs_%s.mesh\" % BUST.get(s, s), SHRUNK"),
    ("from stand import", "from gameview import BUST\nfrom stand import")],
     LOOKS=lambda common: dict(common, **{"bust small": {"bustsizemin": 1}, "bust full": {"bustsizemax": 1}, "fat full": {"fat": 0.8, "bustsizemax": 0.8}}),
     LAYERS=[("skin", "shirt stand front back sleeve lapel collar cuff skirt"), ("shirt_front stand", "shirt_collar front lapel collar"), ("shirt_collar", "front lapel collar"),
             ("skirt", "front back"), ("wrist", "cuff sleeve"), ("cuff_l", "sleeve_l"), ("cuff_r", "sleeve_r"), ("front_r lapel_r", "front_l lapel_l"),
             ("front_l", "lapel_l collar flap_l button"), ("front_r", "lapel_r collar flap_r"), ("back", "collar"), ("lapel", "collar")],
     CLOSE={"wrist l": "bn_l_wrist", "wrist r": "bn_r_wrist", "hips": (0, 78, -4)})
