"""The wide suit's sleeves: closer to the arm than the first suit's, their head a corner on the wide shoulder. Their folds are few and
low: a pressed worsted sleeve, and the game's light makes more of every one of them than the preview shows.
After a change here run suit_drape again: it builds out the shoulder's end on trunk and sleeves together."""
import numpy as np

from run import like

# in the crook the net is only faint: a hollow of it that met a drawn break there would be a black slot
CROOK = np.outer(np.interp(np.arange(4, 41, 4.0), (14, 19, 29, 33), (0, 1, 1, 0)), np.interp(np.arange(-180, 181, 30.0), (0, 45, 150, 175), (0, 1, 1, 0)))

like(globals(),
     # in front it narrows evenly over the crook: a step there is a black bar across the hanging arm
     # The upper arm is flat outside and in front, with a firm corner between: as a round tube it looked inflated when the arms are
     # crossed. Above the elbow the corners soften again, or the bent arm gets a notch there.
     #      cm    outwards, inwards, front, back, how square
     FORM=[(-6, 6.10, 6.75, 7.70, 8.25, 2.50), (2, 5.75, 6.70, 7.00, 7.95, 2.70), (6, 5.40, 6.45, 6.35, 7.50, 3.00), (11, 4.90, 6.80, 5.60, 6.80, 3.50),
           (14, 4.75, 6.95, 5.40, 6.45, 3.50), (17, 4.70, 6.85, 5.32, 6.15, 3.30), (20, 4.55, 6.55, 5.22, 5.80, 3.00), (23, 4.50, 6.25, 5.10, 5.30, 2.75),
           (26, 4.46, 5.90, 4.98, 5.20, 2.60), (30, 4.40, 5.55, 4.88, 5.60, 2.50), (36, 4.35, 5.10, 4.80, 5.05, 2.40), (44, 4.30, 4.50, 4.85, 4.85, 2.20),
           (52, 4.25, 4.35, 4.95, 4.95, 2.10)],
     HEAD=dict(reach=5.5, corner=(1.0, -1.35), sharp=1.6, wide=(4.0, 13.0)),
     DEEP=lambda deep: 0.6 * deep * (1 - 0.6 * CROOK), SEED={1: 7, -1: 21},
     RIDGES={1: [(((2, -2.5), (-36, 3.4), (-78, 10.6)), 0.58, 4.6, 1.0, 0.55, 2.6),
                 (((110, 10.0), (69, 4.8), (29, -0.9)), 0.26, 3.4, 1.0, 0.5, 2.4),
                 (((-16, 20.2), (50, 14.2), (119, 8.6)), 0.27, 4.6, 1.6, 0.45, 3.0),
                 (((14, 24.6), (80, 19.2), (148, 15.6)), 0.24, 4.0, 1.6, 0.45, 2.8),
                 (((54, 21.6), (104, 22.8), (158, 27.0)), 0.20, 3.4, 2.3, 0.30, 3.2),
                 (((34, 32.6), (92, 29.8), (150, 28.6)), 0.18, 3.4, 2.2, 0.30, 3.2),
                 (((-138, 10.6), (-92, 14.6), (-44, 19.0)), 0.34, 4.2, 1.6, 0.45, 3.0),
                 (((-120, 23.8), (-72, 22.8), (-24, 24.6)), 0.30, 3.4, 1.6, 0.45, 2.8),
                 (((-154, 27.8), (-108, 26.6), (-61, 28.6)), 0.22, 3.0, 1.7, 0.45, 2.8)],
             -1: [(((0, -2.4), (-40, 3.6), (-84, 11.0)), 0.56, 4.8, 1.0, 0.55, 2.6),
                  (((112, 10.8), (66, 5.2), (26, -1.0)), 0.28, 3.4, 1.0, 0.5, 2.4),
                  (((-10, 18.8), (56, 13.2), (121, 8.8)), 0.26, 4.4, 1.6, 0.45, 3.0),
                  (((4, 25.6), (72, 19.4), (147, 15.2)), 0.25, 4.0, 1.6, 0.45, 2.8),
                  (((48, 22.4), (100, 23.4), (156, 27.6)), 0.20, 3.4, 2.3, 0.30, 3.2),
                  (((30, 33.4), (90, 30.4), (148, 29.0)), 0.18, 3.4, 2.2, 0.30, 3.2),
                  (((-130, 11.2), (-86, 15.2), (-40, 19.6)), 0.34, 4.2, 1.6, 0.45, 3.0),
                  (((-128, 25.0), (-80, 22.4), (-30, 23.6)), 0.30, 3.4, 1.6, 0.45, 2.8),
                  (((-148, 28.6), (-102, 27.4), (-53, 29.8)), 0.22, 3.0, 1.7, 0.45, 2.8)]})
