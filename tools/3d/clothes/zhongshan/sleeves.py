"""The Zhongshan tunic's sleeves: the suit's form, a little narrower at the wrist, where no shirt cuff looks out. Nobody presses them into shape: wool
or cotton that lies in the folds of wearing, deeper than on the suit, and on the upper arm's outer side too, which crossed arms show."""
from run import like

# as RIDGES in the common file. They run over the outside of the upper arm; when the arms hang one sees them from in front only at the outline
MORE = {1: [(((-80, 16.0), (-34, 13.2), (20, 8.2)), 0.80, 3.6, 1.2, 0.55, 2.6), (((-94, 20.0), (-44, 19.0), (8, 14.2)), 0.72, 3.8, 1.3, 0.55, 2.6),
            (((-64, 8.2), (-24, 6.6), (24, 2.8)), 0.55, 3.2, 1.2, 0.5, 2.6)],
        -1: [(((-86, 14.6), (-38, 12.2), (18, 7.4)), 0.80, 3.6, 1.2, 0.55, 2.6), (((-90, 20.8), (-40, 18.2), (14, 13.0)), 0.76, 3.8, 1.3, 0.55, 2.6),
             (((-60, 8.6), (-18, 6.2), (28, 2.4)), 0.52, 3.2, 1.2, 0.5, 2.6)]}
like(globals(), DEEP=lambda deep: 1.1 * deep, SEED={1: 8, -1: 9},
     FORM=lambda form: [(cm, *(w * (1 - 0.075 * min(max((cm - 30) / 12, 0), 1)) for w in widths), square) for cm, *widths, square in form],
     RIDGES=lambda ridges: {s: [(line, 1.2 * high, flat, steep, dip, out) for line, high, flat, steep, dip, out in folds] + MORE[s] for s, folds in ridges.items()})
