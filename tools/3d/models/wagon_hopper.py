"""The model wagon_hopper, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie, grab_iron

REACH = 0.524
HALF, TOP, KNEE, LOW = 0.166, 0.425, 0.300, 0.135  # half width; upper edge, where the ends begin to slope, foot of the slopes
END, FOOT = 0.465, 0.185  # ends of the body above, and of the slopes below
BOGIE = 0.318


def lower_edge(y):
    return LOW + (KNEE - LOW) * max(abs(y) - FOOT, 0) / (END - FOOT)


def body(p, level, kind):
    k = list(HOPPER).index(kind) / 3
    area = ("hopper", k, 0, k + 1 / 3, 1)
    outline = [(-FOOT, LOW), (FOOT, LOW), (END, KNEE), (END, TOP), (-END, TOP), (-END, KNEE)]
    side(p, [(HALF, y, z) for y, z in outline], area, -END, END, LOW, TOP)
    plain = ("hopper", k + 0.002, 0.15, k + 0.014, 0.9)
    tex = [p.sheet.uv("hopper", k + s / 3, t) for s, t in ((0.07, 0.42), (0.40, 0.42), (0.40, 0), (0.07, 0))]
    for turn in (0, 180):  # end wall, and the slope below it
        p.at(turn=turn)
        p.face([(HALF, END, KNEE), (-HALF, END, KNEE), (-HALF, END, TOP), (HALF, END, TOP)], tex)
        p.face([(HALF, FOOT, LOW), (-HALF, FOOT, LOW), (-HALF, END, KNEE), (HALF, END, KNEE)], tex)
    p.at()
    rim = ("hopper", k + 0.01, 0.005, k + 0.30, 0.055)
    y, x = END + 0.008, HALF + 0.010
    for way in (-1, 1):
        a, b = sorted((way * x, way * (x - 0.020)))
        block(p, a, -y, b, y, TOP - 0.012, TOP + 0.010, rim)
        a, b = sorted((way * y, way * (y - 0.018)))
        block(p, -x + 0.020, a, x - 0.020, b, TOP - 0.012, TOP + 0.010, rim, "lr")
    heap(p, kind, x - 0.019, -y + 0.017, y - 0.017, TOP - 0.002, 0.050, *((6, 12, 3), (4, 6, 3), (2, 2, 1))[level])
    if level == 2:
        return
    for i in range(RIBS):
        c = END * (2 * (i + 0.5) / RIBS - 1)
        s = k + (i + 0.5) / RIBS / 3
        for way in (-1, 1):
            a, b = sorted((way * HALF, way * (HALF + 0.011)))
            block(p, a, c - 0.008, b, c + 0.008, lower_edge(c) - 0.004, TOP - 0.010, ("hopper", s - 0.002, 0.1, s + 0.002, 0.9), "tl" if way > 0 else "tr")
    if level:
        return
    lip = [(-FOOT, LOW), (FOOT, LOW), (END, KNEE)]  # flange along the lower edge
    for (ya, za), (yb, zb) in ((lip[1], lip[2]), ((-END, KNEE), (-FOOT, LOW)), (lip[0], lip[1])):
        both(p, [(HALF + 0.009, ya, za - 0.002), (HALF + 0.009, yb, zb - 0.002), (HALF, yb, zb + 0.010), (HALF, ya, za + 0.010)], [p.sheet.uv(plain[0], s, t) for s, t in ((plain[1], 0.9), (plain[3], 0.9), (plain[3], 0.2), (plain[1], 0.2))])


def frame(p, level):
    """Centre sill, end platforms with their posts, outlets and door gear."""
    end = REACH - 0.030
    p.box(-0.045, -end + 0.008, 0.045, end - 0.008, 0.084, 0.118, "dark")
    ends(p, level, REACH, "dark")
    if level:
        p.box(-0.140, -end + 0.004, 0.140, end - 0.004, 0.104, 0.112, "dark")
    for way in (-1, 1):  # outlets
        a, b = sorted((way * 0.018, way * 0.165))
        ring = [(a + 0.030, 0.046), (b - 0.030, 0.046), (b, LOW + 0.002), (a, LOW + 0.002)]
        prism(p, -0.130, 0.130, ring, "dark", skip=(0, 2))
    if level == 2:
        return
    for turn in (0, 180):
        p.at(turn=turn)
        p.box(-0.155, 0.400, 0.155, end, 0.112, 0.126, "dark", "louvres")
        for x in (-0.146, 0.146):
            rod(p, (x, END + 0.010, 0.120), (x, END - 0.004, KNEE + 0.01), 0.014, "dark")
        if level:
            p.panel([(0.140, END + 0.012, 0.126), (0.090, END + 0.012, 0.126), (0.090, END + 0.004, TOP), (0.140, END + 0.004, TOP)], "louvres")
            p.panel([(0.090, END + 0.011, 0.126), (0.140, END + 0.011, 0.126), (0.140, END + 0.003, KNEE), (0.090, END + 0.003, KNEE)], "louvres")
        else:
            for x in (-0.050, 0.050):  # props under the slope
                rod(p, (x, 0.44, 0.124), (x, 0.400, 0.262), 0.014, "dark")
            ladder(p, (0.140, END + 0.012, 0.126), (0.140, END + 0.012, TOP), (-0.050, 0, 0))
            ladder(p, (HALF + 0.016, 0.415, 0.150), (HALF + 0.016, 0.415, TOP), (0, 0.044, 0))
            roundel(p, (-0.085, END + 0.014, 0.215), 1, 1, ((0.030, 0.005),), 7, 8)
            rod(p, (-0.085, END + 0.012, 0.120), (-0.085, END + 0.012, 0.215), 0.007, "chrome")
            grab_iron(p, (0.05, END, 0.36), (-0.08, END, 0.36), (0, 0.012, 0))
    p.at()
    if level == 0:
        for way in (-1, 1):
            rod(p, (way * 0.140, -0.155, 0.078), (way * 0.140, 0.155, 0.078), 0.014, "chrome")  # shaft of the doors
            for y in (-0.092, 0.092):
                rod(p, (way * 0.140, y, 0.078), (way * 0.128, y + 0.020, 0.126), 0.012, "buffer")
            rod(p, (way * 0.110, -0.05, 0.110), (way * 0.110, 0.05, 0.110), 0.034, "tank")


def build(kind):
    """Self-emptying bogie hopper; kind is one of HOPPER: coal, iron or sulfur."""
    def shape(sheet, level):
        p = docks.Part(sheet)
        body(p, level, kind)
        frame(p, level)
        for y in (-BOGIE, BOGIE):
            bogie(p, level, y, (-0.078, 0.078), 0.048, 0.160, 0.106, sides=(9, 7, 5)[level])
        return p
    return shape
