"""Light and dark in hair, in numbers, ours beside vanilla's.   python measure.py ENTITY[,ENTITY...] [colour]
texture: mean and spread of the diffuse inside the strand mask. picture: spread of brightness (natural logarithm) in the
finished picture at the size of strands (under 0.25 cm), of locks (0.25 to 1.2 cm) and of the head (over 1.2 cm), and
how much brighter the brightest twentieth is than the middle (highlight), and the brightness itself (mean, middle), from the front and both three-quarter sides."""
import sys

import numpy as np
from scipy.ndimage import gaussian_filter

import view
from gameview import Character, dds, find_asset, first, every, picture
import gameview as gv


def texture(entity):
    folder, tree, e = gv.find_asset(entity)
    s = first(next(p for p in every(tree, "pdxmesh") if first(p, "name") == first(e, "pdxmesh")), "meshsettings")
    a = dds(str(folder / first(s, "texture_diffuse")))[0][0]
    v = a[a[..., 3] > 0.6][:, 0]
    return v.mean(), v.std()


def spread(entity, colour="brown", size=(560, 640), zoom=1.75):
    out = []
    for turn in (0, 42, -42):
        c = Character("idle1_1", 60, skin=view.SKIN).hair(entity, view.COLOUR[colour])
        rad, ids, zb, tri, mat = picture([c], "camera_head", size, turn=turn, zoom=zoom, ss=1, raw=True)
        m = (ids >= 0) & (mat[np.maximum(ids, 0)] == mat.max())
        lum = np.log(np.maximum(rad @ [0.21, 0.72, 0.07], 1e-4))
        px = 1 / (2 * 150 * np.tan(np.radians(10)) / zoom / size[1])            # pixels of a centimetre
        blur = lambda s: gaussian_filter(np.where(m, lum, 0), s * px) / np.maximum(gaussian_filter(m.astype(float), s * px), 1e-3)
        a, b = blur(0.25 / 2), blur(1.2 / 2)
        v = lum[m]
        out.append(((lum - a)[m].std(), (a - b)[m].std(), b[m].std(), np.percentile(v, 95) - np.median(v), np.exp(v).mean(), np.exp(np.median(v))))
    return np.mean(out, 0)


if __name__ == "__main__":
    print("%-40s %11s   %s" % ("", "texture", "strands locks  head  highlight  mean light, middle"))
    for e in sys.argv[1].split(","):
        e = e if e.endswith("_entity") else e + "_entity"
        print("%-40s %.2f +- %.2f   %.2f    %.2f   %.2f   %.2f   %.4f %.4f" % (e[:-7], *texture(e), *spread(e, *sys.argv[2:3])))
