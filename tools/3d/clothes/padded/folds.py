"""The padded suit's trunk. A coat this easy is hardly pulled by its button: it hangs from the shoulders in a few long soft folds, in front of the
arm and behind it, and sinks together a little in the small of the back."""
import numpy as np

from run import like

like(globals(), HIGH=1.0, FINE=(0.13, 0.9),
     FRONT=[
         # what little the button pulls: to the chest, the side and the hip, and down to the hem
         dict(path=[(4.6, 105.4), (8.0, 109.5), (11.6, 114.6), (13.8, 120.5)], height=0.13, steep=1.1, soft=2.6, grow=0.30, die=0.75),
         dict(path=[(4.4, 101.8), (9.2, 103.2), (15.0, 106.0), (20.5, 110.5)], height=0.20, steep=0.9, soft=2.6, grow=0.26, die=0.7),
         dict(path=[(4.8, 98.0), (9.5, 95.2), (14.8, 93.0), (20.5, 92.0)], height=0.15, steep=2.2, soft=0.9, grow=0.28, die=0.7),
         dict(path=[(3.4, 95.5), (5.4, 91.0), (7.0, 86.0), (7.8, 80.0)], height=0.09, steep=2.0, soft=1.1, grow=0.3, die=0.7),
         # the chest's fullness hangs in front of the arm
         dict(path=[(16.8, 129.5), (18.2, 121.0), (19.0, 112.0), (18.4, 101.5)], height=0.34, steep=3.0, soft=1.9, grow=0.3, die=0.75),
         dict(path=[(21.6, 124.0), (22.6, 116.0), (22.8, 108.0), (21.6, 100.0)], height=0.20, steep=2.0, soft=2.4, grow=0.35, die=0.7),
         # at the side of the waist
         dict(path=[(15.0, 101.0), (20.5, 99.6), (26.5, 100.4), (32.5, 103.4)], height=0.20, steep=0.7, soft=1.9, grow=0.45, die=0.5),
         dict(path=[(19.5, 96.4), (24.5, 95.0), (29.5, 95.6), (35.0, 98.0)], height=0.14, steep=0.8, soft=1.7, grow=0.45, die=0.5),
         # the skirt
         dict(path=[(14.0, 84.0), (15.0, 78.0), (15.4, 72.0), (15.4, 68.0)], height=0.10, steep=1.6, soft=2.4, grow=0.5, die=0.3),
         dict(path=[(24.0, 90.0), (25.0, 82.0), (25.4, 75.0), (25.2, 68.0)], height=0.18, steep=2.0, soft=2.8, grow=0.5, die=0.3)], BACK=[])
_common = trunk

# The back, drawn by hand on both halves at once, because no two sides of a back fall alike: cm from the centre seam to the wearer's left, height.
DRAPE = [
    # from the shoulder blade, where the cloth has its room for the arm, down and inwards to the waist: one long fold behind each arm, a shorter one beside it
    dict(path=[(19.2, 135.5), (17.6, 125.0), (14.4, 113.5), (9.0, 101.0)], height=0.70, steep=1.0, soft=3.2, grow=0.38, die=0.55),
    dict(path=[(-19.4, 133.0), (-17.2, 122.0), (-13.2, 110.5), (-6.8, 99.0)], height=0.76, steep=3.2, soft=1.0, grow=0.38, die=0.55),
    dict(path=[(15.2, 129.5), (12.8, 121.5), (9.6, 113.5), (5.0, 105.8)], height=0.40, steep=1.0, soft=2.8, grow=0.45, die=0.55),
    dict(path=[(-14.4, 135.5), (-12.6, 126.5), (-9.6, 117.0), (-5.0, 107.5)], height=0.46, steep=2.8, soft=1.0, grow=0.45, die=0.55),
    # a faint one between the blades, from the collar
    dict(path=[(4.0, 140.0), (5.8, 132.0), (6.2, 124.0), (5.2, 115.0)], height=0.20, steep=0.9, soft=2.4, grow=0.50, die=0.50),
    # the small of the back: it sinks together in a few flat bows, steep below
    dict(path=[(15.6, 108.8), (8.6, 104.6), (1.0, 102.8), (-6.4, 103.8)], height=0.52, steep=0.9, soft=2.3, grow=0.35, die=0.40),
    dict(path=[(-15.8, 105.0), (-9.2, 100.2), (-1.6, 98.0), (6.0, 98.9)], height=0.50, steep=2.3, soft=0.9, grow=0.35, die=0.40),
    dict(path=[(15.0, 101.6), (10.6, 97.6), (5.4, 95.4), (0.0, 95.2)], height=0.36, steep=0.8, soft=2.1, grow=0.40, die=0.50),
    dict(path=[(-14.8, 112.8), (-9.8, 109.2), (-4.6, 107.6), (0.6, 107.6)], height=0.28, steep=2.0, soft=0.8, grow=0.40, die=0.50),
    # the skirt falls from the seat
    dict(path=[(8.6, 94.0), (9.6, 86.0), (10.2, 77.0), (10.2, 66.0)], height=0.30, steep=1.8, soft=3.0, grow=0.5, die=0.25),
    dict(path=[(-7.6, 92.0), (-9.0, 84.0), (-9.8, 76.0), (-9.8, 66.0)], height=0.28, steep=3.0, soft=1.8, grow=0.5, die=0.25)]


def trunk(q, side, seed=11, waist=1.0):
    """Common for the fronts. On the back (one half at a time, from the left side seam to the centre or from the centre to the right one) what comes round
    from the front goes on, and the drape dies away towards side seam and armhole, where the other piece knows nothing of it."""
    h = _common(q, side, seed, waist)
    s = q[..., 0]
    if s.min() < 25:
        return h
    rim, mid = (s[:, :1], s[:, -1:]) if side > 0 else (s[:, -1:], 2 * s[:, :1] - s[:, 1:2])
    at = np.stack([(mid - s) * side, q[..., 1]], -1).reshape(-1, 2)
    f = np.clip((s - rim - 0.3) / 3.2, 0, 1)
    return h + f * f * (3 - 2 * f) * sum(fold(at, **k) for k in DRAPE).reshape(s.shape)
