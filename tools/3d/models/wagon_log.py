"""The model wagon_log, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie

REACH = 0.799
STACKS = ((-0.745, -0.012), (0.012, 0.745))
FOOT, SPREAD = DECK + 0.016, 0.158  # underside of the logs, and half the room between the stakes
HEAD = 0.420


def pile(seed):
    """Logs in layers that lie in the gaps of the one below: (x, z, radius)."""
    rng, logs, r = np.random.default_rng(seed), [], 0.0395
    for layer, count in enumerate((4, 3, 4, 3, 2)):
        for k in range(count):
            logs.append(((k - (count - 1) / 2) * 2 * r + rng.uniform(-0.002, 0.002), FOOT + r + layer * r * 1.72, r * rng.uniform(0.86, 1.04)))
    return logs


def build(sheet, level):
    """Flat wagon with stakes and two stacks of logs."""
    p = docks.Part(sheet)
    flat(p, level, REACH, "dark", "planks")
    rng = np.random.default_rng(8)
    for n, (y0, y1) in enumerate(STACKS):
        if level == 2:  # one ridged body with a bark skin
            steps = [(0.154, FOOT), (0.152, 0.246), (0.150, 0.310), (0.096, 0.375), (0.082, 0.430)]
            ring = [(-steps[0][0], FOOT)] + steps + [(-x, z) for x, z in steps[:0:-1]]
            for (a, b), (c, d) in list(zip(ring, ring[1:] + ring[:1]))[1:]:
                p.quad([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], "bark", 0.7, 0.1 * n + c * 3, (0, 1))
            for y, way in ((y0, 1), (y1, -1)):
                for i, ((a, b), (c, d), count) in enumerate(zip(steps, steps[1:], (4, 4, 3, 2))):  # a log end in every field
                    for k in range(count):
                        u, v, cell = 2 * k / count - 1, 2 * (k + 1) / count - 1, 4.5 + (i + k) % 2
                        p.face([(way * u * a, y, b), (way * v * a, y, b), (way * v * c, y, d), (way * u * c, y, d)],
                               [sheet.uv("big", (cell + s) / 8, t) for s, t in ((-0.34, 0.95), (0.34, 0.95), (0.34, 0.05), (-0.34, 0.05))])
            continue
        for i, (x, z, r) in enumerate(pile(n + 1)):
            if level == 1 and i in (1, 2, 5, 8, 9):
                continue  # hidden in the middle
            sides = 7 if level == 0 else 5
            a, b = y0 + rng.uniform(0, 0.030), y1 - rng.uniform(0, 0.030)
            s, turn = rng.uniform(0, 1), rng.uniform(0, 1)
            barrel(p, [(a, r, z), (b, r * 0.93, z)], ("bark", s, 0.05, s + 0.5, 0.95), sides, x, turn)
            for y, way, q in ((a, -1, r), (b, 1, r * 0.93)):
                roundel(p, (x, y, z), 1, way, ((q, 0),), 4 + (i + n) % 2, sides, start=math.pi + turn * way)
        if level == 1:  # ends of the logs left out
            for y, way in ((y0 + 0.032, 1), (y1 - 0.032, -1)):
                p.face([(way * u, y, v) for u, v in ((-0.12, FOOT + 0.01), (0.12, FOOT + 0.01), (0.10, 0.36), (-0.10, 0.36))], [sheet.uv("big", (5.5 + u) / 8, v) for u, v in ((-0.3, 0.8), (0.3, 0.8), (0.3, 0.2), (-0.3, 0.2))])
        places = [y0 + (y1 - y0) * f for f in ((0.14, 0.50, 0.86) if level == 0 else (0.18, 0.82))]
        for y in places:
            p.box(-0.176, y - 0.013, 0.176, y + 0.013, DECK, FOOT + 0.002, "dark", open_sides="lr" if level else "")
            for way in (-1, 1):
                x0, x1 = sorted((way * (SPREAD + 0.004), way * (SPREAD + 0.022)))
                p.box(x0, y - 0.010, x1, y + 0.010, DECK - 0.028, HEAD, "oxide")
                if level == 0:  # foot of the stake
                    rod(p, (way * (SPREAD + 0.026), y, DECK - 0.026), (way * (SPREAD + 0.021), y, DECK + 0.060), 0.016, "dark")
        if level == 0:
            for y in (places[0] + 0.10, places[2] - 0.10):  # lashing over the stack
                path = [(-0.180, DECK), (-0.168, 0.335), (-0.082, 0.468), (0.082, 0.468), (0.168, 0.335), (0.180, DECK)]
                for (a, b), (c, d) in zip(path, path[1:]):
                    rod(p, (a, y, b), (c, y, d), 0.007, "chrome")
    if level < 2:  # bulkheads at both ends
        for way in (-1, 1):
            a, b = sorted((way * 0.752, way * 0.764))
            for x in (-0.13, 0.13) if level else (-0.15, -0.05, 0.05, 0.15):
                p.box(x - 0.008, a, x + 0.008, b, DECK, 0.330, "oxide")
            for z in (0.225, 0.318):
                p.box(-0.165, a - 0.002, 0.165, b + 0.002, z, z + 0.016, "oxide")
    for y in (-0.545, 0.545):
        bogie(p, level, y, (-0.095, 0.095), 0.050, 0.160, 0.108, sides=(8, 6, 5)[level])
    return p
