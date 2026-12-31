"""The wide suit's trunk: the same folds as on the first suit, half as high. A waist this close is pressed and lies smooth."""
from run import like


def quieter(folds, *much):
    return [dict(f, height=f["height"] * m) for f, m in zip(folds, much)]


like(globals(),
     #                              from the button: chest, side, hip, down   arm   side of the waist   skirt
     FRONT=lambda common: quieter(common, 0.60, 0.60, 0.50, 0.60,             0.80, 0.50, 0.40,         0.90, 0.90),
     #                              small of the back   behind the arm   skirt
     BACK=lambda common: quieter(common, 0.70, 0.60,    0.80, 0.80,      0.90))
_lively = creases


def creases(*where, **how):
    """And the fine ones between them lower and fewer."""
    return _lively(*where, **dict(dict(reach=0.13, much=0.9), **how))
