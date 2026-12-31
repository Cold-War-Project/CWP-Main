"""The standing figure of the woman: the common stand.py with her body and joints, and the heights at which cloth on her trunk goes
over from hips to waist to chest (taken from the weights of her body). Her jacket ends at the hip joint, so its hem goes only half
way with a thigh, as on the game's own jackets, and in the middle with both alike: otherwise a step forward leaves a step in the hem."""
import numpy as np

from hers import hers

hers(globals(), swap=[("step((y - 130) / 11) * step((np.abs(x) - 4.5) / 8.5)", "step((y - 122) / 10) * step((np.abs(x) - 3.5) / 7.0)"),
                      ("0.95 * b * step((99 - y) / 16)", "0.62 * b * step((96 - y) / 21)"), ("0.94 * (1 - b) * step((96 - y) / 14)", "0.58 * (1 - b) * step((94 - y) / 20)"),
                      (" * step(np.abs(x) / 9 + 0.35)", " * (0.80 + 0.20 * step(np.abs(x) / 9))"), ("left = step(x / 8 + 0.5)", "left = step(x / 20 + 0.5)")],
     SPINE_Y=np.array([85.0, 91.8, 97.3, 101.0, 103.6, 107.2, 112.5]),
     # Behind the arm the seam goes further with the arm than on the men's suits, which are wider there: with the hands
     # on the back the skin of the upper arm came through. On top of the shoulder and right behind it the trunk goes less with
     # the arm, as her body does (first row and last): with a raised arm the cloth turned in there and the skin came out beside the collar.
     SHARE=lambda a: np.r_[[(0, 0, 0, .03, .22, .56, .73, .85, .97, 1, 1)], a[1:4],
                           [(0, 0, 0, .05, .20, .60, .94, 1, 1, 1, 1), (0, 0, .02, .13, .40, .80, .98, 1, 1, 1, 1), (0, 0, .05, .26, .58, .84, .94, .97, 1, 1, 1),
                            (0, 0, 0, .05, .28, .60, .76, .85, .95, 1, 1)]])
