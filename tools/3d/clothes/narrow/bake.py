"""The narrow suit's textures: buttonhole and dart where its lapel and flap are, three buttons at the cuff, a slimmer body for
the shading; the pressed edge of the trousers a little less bright."""
import sys

from run import like

if __name__ == "__main__":
    import bake                                                      # as a module, so that it finds the legwork() below
    bake.main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)
else:
    like(globals(), DART=((8.4, 124.2), (8.6, 110.5), (9.0, 95.2)), LAPEL_HOLE=((9.3, 136.4), (7.6, 137.0)), CUFF_BUTTONS=3,
         PLAIN=[((9.4, 79, -0.5), (11.3, 46, 1.6), 5.5, 4.5), ((-9.4, 79, -0.5), (-11.3, 46, 1.6), 5.5, 4.5), ((-4.5, 91, -1), (4.5, 91, -1), 7.2, 7.2),
                ((0, 96, -4), (0, 122, -4.2), 9.2, 9.6), ((0, 134, -1.5), (0, 156, -4.6), 5.6, 5.6), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)])
    common = legwork

    def legwork(P):
        common(P)
        P.lit *= 0.65                                                # only the pressed edges are in there
