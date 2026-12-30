"""Full side parting of about 1960: thick, parted high on his left, the front lifted and swept over to his right,
short tapered sides and nape, ears clear. Only numbers; what they mean stands in hairform.py."""
NAME = "cwp_male_hair_side_part_ivy_01"

# edge of the hair, his left half, from the middle of the forehead round to the nape: (az, el)
LINE = [(0, 34), (10, 34), (19, 35), (27, 37.5), (34, 38), (39, 34.5), (42, 27), (45, 18), (48, 9), (53, 2.5), (58, -3), (62, -8), (65, -15),
        (67, -22), (70, -25), (76, -25), (79, -19), (81, -12), (87, -7), (97, -5), (108, -8), (116, -14), (121, -23), (125, -32),
        (131, -39), (142, -42), (160, -43), (180, -43)]
RIGHT = [(0, 34), (9, 33.6), (18, 34.2), (27, 36.2), (34, 36.5), (40, 32.5), (43, 25), (46, 16), (49, 8)] + LINE[9:]
UNEVEN = 0.07                   # the edge wanders by this much, cm

# parting, front to back; hair on the wearer's left of it is combed down, the rest over
PART = [(34, 37), (42, 45), (57, 53), (80, 59), (104, 61)]
PART_WIDE = 0.10                # bare line, cm
PART_DEEP = (0.12, 2.7, 1.8)    # height of the hair at the parting; way to full height on the over side and on the other

# height of the hair above the skull, cm: (az, el, height), then how fast it rises from the edge: (az, el, cm)
HIGH = [(22, 46, 1.9), (4, 44, 2.5), (-18, 43, 3.6), (-38, 38, 3.8), (-54, 30, 2.4), (8, 65, 2.2), (-35, 60, 3.2), (0, 88, 2.3), (-90, 62, 2.2), (180, 68, 2.0),
        (-90, 42, 1.75), (-64, 24, 1.15), (-60, 6, 0.5), (-90, 18, 0.75), (-100, -2, 0.40), (-72, -18, 0.30), (180, 42, 1.7), (180, 14, 1.0),
        (-140, 42, 1.65), (-140, 12, 0.85), (-130, -18, 0.35), (180, -16, 0.45), (180, -38, 0.2), (-140, -36, 0.2),
        (52, 36, 0.9), (62, 44, 1.3), (60, 20, 0.7), (60, 4, 0.45), (90, 46, 1.5), (90, 18, 0.7), (100, -2, 0.40), (72, -18, 0.30),
        (130, 52, 1.7), (140, 28, 1.2), (140, 4, 0.7), (130, -18, 0.35), (140, -36, 0.2)]
LEAN = [(-10, 36, 34, 0.8)]     # hair standing up instead of out: (az, el, degrees round it, how much)
# loose waves of the thick hair: (degrees of the crests in the plane, wavelength cm, share of the height, phase)
WAVES = [(62, 5.6, 0.08, 0.4), (-38, 3.6, 0.055, 1.0), (-22, 5.1, 0.05, 2.6)]
RISE = [(0, 40, 1.5), (-30, 38, 1.6), (30, 40, 1.5), (-50, 15, 2.2), (50, 15, 2.0), (72, -15, 1.0), (-72, -15, 1.0), (95, -5, 1.6), (-95, -5, 1.6),
        (180, -40, 3.0), (130, -35, 2.5), (-130, -35, 2.5)]

# combing: (az, el, x, y, z), x to his left, y up, z back. OVER: from the parting over; DOWN: his left side
OVER = [(30, 38, -.75, .55, .30), (15, 38, -.72, .58, .38), (0, 37, -.70, .55, .45), (-13, 36, -.55, .66, .50), (-26, 38, -.42, .62, .66), (-36, 36, -.34, .40, .85), (-44, 28, -.22, .02, .97),
        (0, 55, -.85, .15, .50), (-30, 52, -.80, -.15, .60), (40, 58, -.80, .30, .45), (0, 75, -.80, .0, .60), (-60, 52, -.45, -.50, .72),
        (90, 68, -.75, .15, .60), (-60, 75, -.70, -.15, .70), (180, 75, -.40, -.05, .90), (180, 55, -.15, -.55, .80),
        (-50, 14, 0, -.40, .90), (-60, 25, -.05, -.45, .88), (-62, 2, 0, -.80, .60), (-72, -16, 0, -1, .12), (-90, 35, -.05, -.75, .65), (-90, 10, 0, -.82, .55), (-105, 0, 0, -.80, .58),
        (-130, 40, .15, -.80, .50), (-130, 5, .15, -.92, .30), (-130, -25, .20, -.95, .15), (180, 25, 0, -1, .1), (180, -10, 0, -1, -.1), (180, -38, 0, -1, -.1),
        (130, 5, -.15, -.92, .30), (130, -25, -.20, -.95, .15), (130, 45, -.30, -.60, .65)]
DOWN = [(38, 33, .30, -.10, .92), (48, 26, .15, -.35, .92), (45, 42, .40, -.15, .88), (60, 48, .45, -.35, .80), (50, 14, 0, -.40, .90), (60, 25, .10, -.50, .85), (62, 2, 0, -.80, .60), (72, -16, 0, -1, .12),
        (90, 50, .30, -.60, .72), (90, 32, .10, -.80, .60), (90, 10, 0, -.85, .52), (105, 0, 0, -.80, .58), (115, 52, .05, -.65, .75), (130, 40, -.15, -.80, .50),
        (130, 5, -.15, -.92, .30), (130, -25, -.20, -.95, .15), (180, 25, 0, -1, .1), (180, -10, 0, -1, -.1), (180, -38, 0, -1, -.1), (180, 55, -.10, -.60, .80)]

# length of the locks, cm
LONG = [(0, 40, 9.0), (-30, 40, 8.0), (30, 42, 9.0), (0, 80, 7.5), (-60, 50, 6.5), (180, 65, 5.5), (-90, 30, 5.0), (90, 40, 4.8), (50, 35, 4.8), (60, 10, 3.4), (-60, 10, 3.4),
        (90, 10, 3.4), (-90, 10, 3.4), (180, 20, 4.2), (180, -15, 3.0), (180, -38, 1.8), (130, -25, 2.2), (-130, -25, 2.2), (72, -16, 1.6), (-72, -16, 1.6)]

# ---------------------------------------------------------------- locks
from locks import along, scatter          # noqa: E402
import numpy as np                         # noqa: E402
from skull import angles, unit             # noqa: E402

SEED = 7


def top(f, d):
    return (f.high(d) > 1.55) & (f.parting(d)[1] < 0.5) & (angles(d)[1] > 30)


def sides(f, d):
    return ~top(f, d) & (f.inside(d) > 0.5) & (f.high(d) > 0.55)


def short(f, d):
    return (f.high(d) <= 0.62) & (f.inside(d) > 0.15)


def front(f, rng):
    """Along the front edge, from the parting to his right temple."""
    n = len(f.line)
    az, el = angles(f.line)
    keep = f.line[(np.abs(az) < 46) & (az < 33) & (el > 14)]
    keep = keep[np.argsort(-angles(keep)[0])]
    return along(keep, f, 0.5, lambda d: unit(d + (np.array([0, .92, .39]) - d) * 0.018), rng)


def temples(f, rng):
    """Down both front edges, from the temples to the tips of the sideburns."""
    az, el = angles(f.line)
    out = []
    for s in (1, -1):
        keep = f.line[(az * s > 34) & (az * s < 68) & (el > -20) & (el < 36)]
        keep = keep[np.argsort(-angles(keep)[1])]
        out.append(along(keep, f, 0.75, lambda d: unit(d + unit([s * .75, .15, .6]) * 0.014), rng))
    return np.concatenate(out)


def parting(side, back):
    def roots(f, rng):
        p = f.part
        t = np.gradient(p, axis=0)
        n = unit(np.cross(t, p))
        n *= np.sign(n[:, :1]) * side
        return along(p, f, 0.75, lambda d: unit(d + n[np.abs((d[:, None] - p[None])).sum(-1).argmin(1)] * back), rng)
    return roots


LOCKS = [
    dict(name="short", row="short", wide=1.25, long=1.35, level=(0.70, 1.0), seg=3, bury=0.45, roots=[lambda f, r: scatter(f, 1.15, short, r)]),
    dict(name="sides", row="mid", wide=1.7, long=1.4, level=(0.70, 1.0), seg=4, tuck=0.3, roots=[lambda f, r: scatter(f, 1.4, sides, r)]),
    dict(name="under", row="long", wide=1.9, tuck=0.28, level=(0.74, 0.88), seg=5, roots=[lambda f, r: scatter(f, 1.75, top, r)]),
    dict(name="over", row="big", wide=2.3, level=(0.92, 1.08), seg=6, cols=2, tuck=0.28, tilt=0.07, roots=[lambda f, r: scatter(f, 2.1, top, r)]),
    dict(name="front", row="big", wide=1.7, level=(0.86, 1.10), seg=7, early=1.7, bury=1.0, roots=[front]),
    dict(name="temples", row="mid", wide=1.35, long=1.2, level=(0.85, 1.08), seg=4, early=1.4, bury=0.9, roots=[temples]),
    dict(name="part", row="long", wide=1.3, level=(0.9, 1.04), seg=5, early=1.5, bury=0.9, roots=[parting(-1, 0.012), parting(1, 0.012)]),
]
STRANDS = dict(long=dict(count=110, bend=0.05, root=0.25, point=0.5, ends=0.42, clump=0.6, shine=0.12), mid=dict(count=100, bend=0.05, root=0.16, point=0.5, ends=0.5, clump=0.62, shine=0.06),
               short=dict(count=80, bend=0.04, point=0.4, ends=0.5, clump=0.5, shine=0.0, root=0.10), big=dict(count=170, bend=0.06, open=0.035, tufts=6, clump=0.6, shine=0.20, at=0.30, root=0.12, point=0.4, ends=0.35))


def shade(f):
    """Brightness of the cap: dark under thick hair, as light as the locks where hair is short."""
    return lambda d: np.clip(1.05 - 0.26 * f.high(d), 0.52, 1.0)
