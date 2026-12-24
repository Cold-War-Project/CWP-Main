"""Small pictures drawn as vectors (cairo): the 44 mission icons and the instruments of the window.
Icons live on a 28 x 28 grid: bold ivory shapes lit from above, one accent colour, dark contour."""
import math
import numpy as np
import cairo

IVORY, STEEL, DARK, GOLD, RED, BLUE, CYAN, GREEN, ORANGE, RUST, MOON = ((.96, .94, .87), (.66, .73, .78), (.24, .29, .33), (.98, .74, .28), (.92, .27, .20), (.22, .46, .80), (.50, .88, 1), (.36, .78, .42), (1, .62, .20), (.80, .40, .22), (.74, .75, .74))
EDGE = (.03, .05, .07)


class I:
    def __init__(s, w=28, h=28, k=32):
        s.w, s.h, s.k = w, h, k; s.S = cairo.ImageSurface(cairo.FORMAT_ARGB32, w*k, h*k); s.c = cairo.Context(s.S); s.c.scale(k, k); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.L = []
    # every item: (path function, fill, stroke width or None)
    def add(s, f, col, w=None, flat=False, edge=True): s.L.append((f, col, w, flat, edge)); return s
    def poly(s, p, col=IVORY, **k): return s.add(lambda c: (c.move_to(*p[0]), [c.line_to(*q) for q in p[1:]], c.close_path()), col, **k)
    def circ(s, x, y, r, col=IVORY, **k): return s.add(lambda c: (c.new_sub_path(), c.arc(x, y, r, 0, 2*math.pi)), col, **k)
    def oval(s, x, y, a, b, rot=0, col=IVORY, a0=0, a1=360, **k):
        def f(c): c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(a, b); c.new_sub_path(); c.arc(0, 0, 1, math.radians(a0), math.radians(a1)); c.restore()
        return s.add(f, col, **k)
    def line(s, p, col=IVORY, w=1.6, **k): return s.add(lambda c: (c.move_to(*p[0]), [c.line_to(*q) for q in p[1:]]), col, w, **k)
    def box(s, x, y, w, h, col=IVORY, rot=0, r=0, **k):
        """Centre, size, rotation in degrees."""
        def f(c):
            c.save(); c.translate(x, y); c.rotate(math.radians(rot)); q = max(r, .01); c.new_sub_path()
            for cx, cy, a in ((w/2-q, -h/2+q, -90), (w/2-q, h/2-q, 0), (-w/2+q, h/2-q, 90), (-w/2+q, -h/2+q, 180)): c.arc(cx, cy, q, math.radians(a), math.radians(a+90))
            c.close_path(); c.restore()
        return s.add(f, col, **k)
    def wing(s, x, y, w, h, rot=0, n=3):
        """Solar panel."""
        s.box(x, y, w, h, BLUE, rot); t = math.radians(rot)
        for i in range(1, n): u = -w/2+w*i/n; a = [(x+u*math.cos(t)-v*math.sin(t), y+u*math.sin(t)+v*math.cos(t)) for v in (-h/2, h/2)]; s.line(a, (.70, .85, .98), .45, flat=True, edge=False)
        return s
    def ray(s, p, col, w=1.1): return s.line(p, col, w, flat=True, edge=False)
    def glow(s, x, y, r, col): s.L.append(('glow', (x, y, r), col, None, None)); return s
    def out(s, contour=1.1, size=None):
        c = s.c
        for f, col, w, flat, edge in s.L:     # contour under everything
            if f == 'glow' or not edge: continue
            c.new_path(); f(c); c.set_source_rgba(*EDGE, .95); c.set_line_width((w or 0)+2*contour); c.stroke_preserve() if w is None else c.stroke()
            if w is None: c.fill()
        for f, col, w, flat, edge in s.L:
            if f == 'glow':
                x, y, r = col; g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *w, .95); g.add_color_stop_rgba(.35, *w, .45); g.add_color_stop_rgba(1, *w, 0); c.set_source(g); c.arc(x, y, r, 0, 7); c.fill(); continue
            c.new_path(); f(c)
            if edge: c.set_line_width((w or 0)+.75); c.set_source_rgba(*EDGE, .95); c.stroke(); c.new_path(); f(c)
            if flat: c.set_source_rgb(*col)
            else:       # light from above
                if w is None: x0, y0, x1, y1 = c.fill_extents()
                else: c.set_line_width(w); x0, y0, x1, y1 = c.stroke_extents()
                g = cairo.LinearGradient(0, y0, 0, y1+.01); g.add_color_stop_rgb(0, *[min(1, q*1.10+.05) for q in col]); g.add_color_stop_rgb(.45, *col); g.add_color_stop_rgb(1, *[q*.62 for q in col]); c.set_source(g)
            if w is None: c.fill()
            else: c.set_line_width(w); c.stroke()
        return to_np(s.S, size or (s.w*2, s.h*2))


def to_np(S, size):
    H, W = S.get_height(), S.get_width(); S.flush(); a = np.frombuffer(S.get_data(), np.uint8).reshape(H, S.get_stride()//4, 4)[:, :W].astype(float)/255; a = a[..., [2, 1, 0, 3]]
    fx, fy = W//size[0], H//size[1]; a = a[:size[1]*fy, :size[0]*fx].reshape(size[1], fy, size[0], fx, 4).mean((1, 3)); A = a[..., 3:]; rgb = np.where(A > .004, a[..., :3]/np.maximum(A, .004), 0)
    m = A[..., 0] <= .004
    if m.any() and not m.all():
        from scipy import ndimage as ndi
        rgb = rgb[tuple(ndi.distance_transform_edt(m, return_distances=False, return_indices=True))]
    return (np.clip(np.concatenate([rgb, A], -1), 0, 1)*255+.5).astype(np.uint8)


def star(x, y, R, r, n, a0=-90): return [(x+(R if i % 2 == 0 else r)*math.cos(math.radians(a0+180/n*i)), y+(R if i % 2 == 0 else r)*math.sin(math.radians(a0+180/n*i))) for i in range(2*n)]
def hexa(x, y, r, a0=0, n=6): return [(x+r*math.cos(math.radians(a0+360/n*i)), y+r*math.sin(math.radians(a0+360/n*i))) for i in range(n)]
def rock(x, y, r, sx=1.15, seed=1):
    g = np.random.default_rng(seed); return [(x+r*sx*(1+g.uniform(-.17, .13))*math.cos(a), y+r*(1+g.uniform(-.17, .13))*math.sin(a)) for a in np.linspace(0, 6.283, 11)[:-1]]


def ground(i, col=MOON, y=22.5): return i.add(lambda c: (c.move_to(2, 26), c.line_to(2, y+.8), c.curve_to(9, y-.8, 18, y-.6, 26, y+.6), c.line_to(26, 26), c.close_path()), col)
def dome(i, x, y, r, col=IVORY): return i.add(lambda c: (c.move_to(x-r, y), c.arc(x, y, r, math.pi, 2*math.pi), c.close_path()), col)


def mission(k):
    i = I(); L = i.line; R = i.ray
    if k == 'orbit': [L([(18, 11+d*.5), (3, 11+d*2.3)], w=1.2) for d in (-4.4, -1.5, 1.5, 4.4)]; i.circ(19, 11.5, 6.4).glow(17.5, 8.5, 3, (1, 1, 1))
    elif k == 'recon': i.wing(6, 8, 7, 4.6, 28, 2).wing(21.5, 16, 7, 4.6, 28, 2).box(14.5, 9.8, 7.4, 11, IVORY, 28, 1).box(10.8, 17.2, 5.6, 5.4, DARK, 28, .4).box(9.3, 20.2, 7, 1.8, CYAN, 28, .5)
    elif k == 'weather':
        for q in (0, 180): i.add(lambda c, q=q: (c.save(), c.translate(14, 14), c.rotate(math.radians(q)), c.move_to(5.2, -1), c.curve_to(5.5, -9, -1, -12.5, -8.5, -10.5), c.curve_to(-3, -9.5, -5, -6, -4.6, -2), c.close_path(), c.restore()), IVORY)
        i.circ(14, 14, 6.3).circ(14, 14, 2.3, BLUE)
    elif k == 'crew': i.poly([(11.4, 3), (16.6, 3), (17.4, 6), (24.6, 21), (3.4, 21), (10.6, 6)]).add(lambda c: (c.move_to(3, 21), c.curve_to(7, 26.4, 21, 26.4, 25, 21), c.close_path()), RUST).circ(14, 14.8, 5, STEEL).circ(14, 14.8, 3.8, GOLD, flat=True, edge=False).circ(14, 15.4, 2.7, IVORY, edge=False).oval(14, 15.6, 1.9, 1.4, 0, DARK, edge=False).box(14, 5.6, 6, 1.2, RED, edge=False)
    elif k == 'docking': i.poly([(2, 9), (7.5, 9), (12.6, 12.4), (12.6, 15.6), (7.5, 19), (2, 19)]).poly([(26, 9), (20.5, 9), (15.4, 12.4), (15.4, 15.6), (20.5, 19), (26, 19)], GREEN).wing(5, 5, 4.4, 4.6, 90, 2).wing(23, 23, 4.4, 4.6, 90, 2).glow(14, 14, 3.4, (1, .85, .45))
    elif k == 'asat': i.poly(star(19, 9.5, 8.6, 3.4, 8), ORANGE).circ(19, 9.5, 2.2, (1, .97, .8), flat=True, edge=False).poly([(3, 20.5), (7.5, 25), (13.6, 19.8), (14.6, 13.4), (8.2, 14.4)], STEEL).line([(4.6, 15.6), (3, 14)], DARK, 2.2).line([(12.4, 23.4), (14, 25)], DARK, 2.2).circ(13.6, 14.4, 1.5, RED)
    elif k == 'survey': i.wing(5.6, 7, 8.6, 5.4).wing(22.4, 7, 8.6, 5.4).box(14, 7, 6, 7.4, GOLD, 0, .8).poly([(10.5, 14), (17.5, 14), (24, 25.5), (4, 25.5)], GREEN); i.poly([(12.3, 14), (14.7, 14), (17, 25.5), (10.6, 25.5)], GOLD, edge=False).poly([(14.7, 14), (17.5, 14), (24, 25.5), (17, 25.5)], RUST, edge=False)
    elif k == 'station': [i.wing(x, y, 9, 5, 90, 3) for x in (6, 22) for y in (6.2, 21.8)]; i.box(14, 14, 25, 5.4, IVORY, 0, 1.6).circ(14, 14, 4, STEEL).box(8, 14, 1.3, 5.4, RED, edge=False)
    elif k == 'factory': i.box(14, 14, 25, 15, IVORY, 0, 3).box(14, 14, 15.4, 10.2, DARK, 0, .6); [i.poly([(x-1.9, 18.6), (x-1.9, 12.6-d), (x, 9.8-d), (x+1.9, 12.6-d), (x+1.9, 18.6)], CYAN, edge=False) for x, d in ((9.5, 0), (14, .5), (18.5, -.8))]
    elif k == 'netsat': [i.box(x, y, 5.2, 3.6, IVORY, 0, .5) for y in (6, 13.4) for x in (5, 14, 23)]; [i.box(x, y, 3.2, 1.5, BLUE, edge=False) for y in (6, 13.4) for x in (5, 14, 23)]; i.add(lambda c: c.arc(14, 39, 18, math.radians(230), math.radians(310)), BLUE, 3); [i.circ(x, y, .8, GOLD, edge=False, flat=True) for x, y in ((8, 22.1), (12, 21.2), (16.5, 21.3), (20.5, 22.4))]
    elif k == 'cleaner':
        i.wing(20, 14, 8, 6, 20, 3); [L(p, IVORY, 1.1) for p in ([(5, 14), (15, 4), (25.5, 4.5)], [(5, 14), (15, 24), (25.5, 23.5)], [(15, 4), (17, 14), (15, 24)], [(25.5, 4.5), (26, 14), (25.5, 23.5)], [(9.8, 9.2), (10.8, 14), (9.8, 18.8)])]; i.box(4.4, 14, 6, 7, ORANGE, 0, .8)
    elif k == 'shield': i.circ(14, 16.6, 8, BLUE).poly([(8.6, 13), (13, 11), (15, 13.6), (13, 17), (15, 20.4), (12, 22), (9, 17.6)], GREEN, edge=False).add(lambda c: c.arc(14, 16.6, 12, math.radians(198), math.radians(342)), IVORY, 1.6); [i.box(x, y, 4, 4, IVORY, a, .6) for x, y, a in ((4.3, 9.6, 45), (14, 4.6, 0), (23.7, 9.6, 45))]; R([(14, 7), (14, 13.4)], RED, 1.6)
    elif k == 'monitor': i.poly(hexa(12, 11.5, 9.6, 30), STEEL).poly([(12, 5.2), (17.6, 15), (6.4, 15)], IVORY); [L([a, b], EDGE, .7, flat=True, edge=False) for a, b in (((12, 5.2), (12, 1.9)), ((17.6, 15), (20.3, 16.3)), ((6.4, 15), (3.7, 16.3)))]; i.circ(12, 11.6, 1.8, GOLD).glow(22, 22.5, 6, (1, .8, .45)).poly(star(22, 22.5, 4.4, 1.5, 4), (1, .95, .8), flat=True)
    elif k == 'nav': i.oval(14, 14, 12.4, 5, 35, IVORY, w=1.4).oval(14, 14, 12.4, 5, -35, IVORY, w=1.4).circ(14, 14, 3.6, BLUE); [i.box(x, y, 4.6, 4.6, GOLD, 45, .5) for x, y in ((4.4, 6.4), (23.6, 6.4), (4.4, 21.6), (23.6, 21.6))]
    elif k == 'bombard': i.poly([(23.5, 25), (7.4, 14.6), (15.4, 5.6)], DARK).poly([(6.2, 15.8), (3.6, 13), (13.4, 2.8), (16.4, 5)], STEEL).glow(5.8, 5.6, 6, (1, .2, .1)).circ(7, 6.6, 2.3, RED).line([(14.6, 18.6), (18.8, 13.6)], RED, 1.5, edge=False)
    elif k == 'laser': R([(17, 13), (27, 22)], RED, 3.4); R([(17, 13), (27, 22)], (1, .85, .8), 1.1); i.box(7.8, 7.4, 13, 8, IVORY, 41, 1).box(5.6, 5.3, 1.6, 8, RED, 41, edge=False).oval(15.8, 14.4, 2.3, 7.4, 41, GOLD)
    elif k == 'telecom': i.box(14, 16.5, 13, 12.5, BLUE, 0, 1.2); [i.line([(x, 11), (x, 22)], (.70, .85, .98), .6, flat=True, edge=False) for x in (11, 14, 17)]; i.box(14, 16.5, 13, 1.2, IVORY, edge=False).oval(14, 6.8, 6.4, 3.4, -18, IVORY).circ(14.8, 6, 1.1, DARK, edge=False); [i.add(lambda c, r=r, a=a: c.arc(14, 14, r, math.radians(a-24), math.radians(a+24)), CYAN, 1.3) for r in (12,) for a in (0, 180)]
    elif k == 'warning': i.box(9, 8.6, 12.6, 9.4, IVORY, 42, 1).wing(3.6, 14.6, 5, 4.2, 42, 2).wing(15, 2.8, 5, 4.2, 42, 2).box(16.2, 15, 9, 6, DARK, 42, .6).box(19.4, 17.8, 2, 7.6, GOLD, 42, .4).glow(23.4, 24.4, 3.6, (1, .5, .15)).circ(23.4, 24.2, 1.2, (1, .9, .6), flat=True)
    elif k == 'broadcast': i.wing(5.4, 5.6, 8, 5).wing(22.6, 5.6, 8, 5).box(14, 5.8, 5.6, 6.4, GOLD, 0, .6).poly([(4, 18.6), (14, 12.4), (24, 18.6), (21.6, 18.8), (21.6, 25.6), (6.4, 25.6), (6.4, 18.8)], RED).box(14, 21.8, 14.4, 7, IVORY, edge=False).box(10.6, 21.6, 3.4, 3, ORANGE, edge=False).box(17.4, 22.6, 3.2, 5.4, DARK, edge=False)
    elif k == 'solar': i.poly([(1.6, 11.6), (21, 2.4), (26.6, 8), (7.4, 17.4)], BLUE); [i.line(p, (.75, .88, 1), .6, flat=True, edge=False) for p in ([(6.4, 9.4), (12.2, 15)], [(11.3, 7), (17, 12.8)], [(16.2, 4.7), (21.8, 10.4)], [(4.5, 14.5), (23.8, 5.2)])]; i.poly([(13.4, 15.6), (17.6, 13.6), (20.5, 25.6), (11, 25.6)], (.62, 1, .80), flat=True)
    elif k == 'telescope': i.wing(9.4, 4.6, 6.6, 5, -35, 2).wing(17.4, 22.4, 6.6, 5, -35, 2).box(12.6, 14, 17.6, 9, IVORY, -35, 1).oval(20, 8.9, 2, 4.5, -35, DARK).line([(16.4, 5.4), (21.4, 1.8)], STEEL, 1.6).box(7.4, 17.8, 2, 9, STEEL, -35, edge=False)
    elif k == 'depot': i.line([(14, 2.4), (14, 25.6)], STEEL, 2.6); [i.circ(x, y, 5.5) for x in (7.4, 20.6) for y in (8, 20)]; [i.box(x, y, 9.4, 1.3, ORANGE, edge=False) for x in (7.4, 20.6) for y in (8.4, 20.4)]
    elif k == 'yard': i.line([(2.4, 5.4), (25.6, 5.4), (25.6, 22.6), (2.4, 22.6), (2.4, 5.4)], IVORY, 1.7); [L(p, IVORY, 1.3) for p in ([(9, 5.4), (9, 22.6)], [(19, 5.4), (19, 22.6)])]; i.poly([(4.6, 14), (9.4, 10.2), (20, 10.2), (20, 17.8), (9.4, 17.8)], STEEL).poly([(20, 12), (24, 10), (24, 18), (20, 16)], DARK).glow(16, 9.6, 5, (1, .8, .4)).poly(star(16, 9.8, 3, 1, 4), (1, .97, .85), flat=True, edge=False)
    elif k == 'capture': [i.box(x, y, 6.4, 4.4, IVORY, 0, .8) for x in (6, 22) for y in (6, 22)]; i.poly(rock(14, 14, 7.8, 1.12, 5), MOON).circ(11.8, 12.2, 1.6, (.5, .5, .5), edge=False).circ(16.4, 16, 1.1, (.5, .5, .5), edge=False); [i.box(x, y, 1.6, 4.4, RED, edge=False) for x in (5, 23) for y in (6, 22)]
    elif k == 'sunshade': i.glow(11, 14, 13, (1, .65, .2)).circ(11, 14, 8.4, GOLD); [i.poly(hexa(x, y, 4.1, 30), STEEL) for x, y in ((18, 7.4), (18, 20.6), (21.8, 14), (14.3, 14))]
    elif k == 'habitat': i.oval(14, 14, 11.4, 9.4, 0, IVORY, w=4.4).oval(14, 14, 11.2, 9.2, 0, GREEN, w=1.5, edge=False); [L([(14, 14), (14+9*math.cos(a), 14+7.2*math.sin(a))], STEEL, 1.5) for a in (.52, 1.57, 2.62, 3.67, 4.71, 5.76)]; i.circ(14, 14, 3.4)
    elif k == 'lprobe': ground(i); [L([(14+d*.4, 13), (14+d, 22.6)], IVORY, 1.7) for d in (-9, 9)]; L([(14, 13), (14, 22)], IVORY, 1.7); i.box(14, 12.6, 9.6, 6, GOLD, 0, .8).line([(14, 9), (14, 5.6)], STEEL, 1.6).wing(16.6, 4.6, 9, 4.2, -14, 3)
    elif k == 'moon': i.add(lambda c: (c.move_to(9.4, 9), c.curve_to(8.4, 1.2, 19.6, 1.2, 18.8, 9), c.curve_to(18.5, 12, 17.4, 13.6, 17.8, 16.4), c.line_to(10.6, 16.4), c.curve_to(10.8, 13.6, 9.6, 12, 9.4, 9)), IVORY).add(lambda c: (c.move_to(10.6, 18.6), c.line_to(17.8, 18.6), c.curve_to(18.8, 27.6, 9.6, 27.6, 10.6, 18.6)), IVORY); [i.line([(10.6, y), (17.6, y)], EDGE, 1.0, flat=True, edge=False) for y in (6, 8.6, 11.2, 13.8, 21, 23.4)]
    elif k == 'base': ground(i); dome(i, 6.8, 22, 5); dome(i, 21.4, 22, 4.8); dome(i, 14, 22, 7.6); [i.circ(x, y, 1.15, ORANGE, flat=True, edge=False) for x, y in ((11, 18.6), (14, 18), (17, 18.6), (5.6, 19.4), (22.4, 19.6))]
    elif k == 'farside': ground(i); i.poly([(12, 14), (16, 14), (18, 23), (10, 23)], STEEL).add(lambda c: (c.save(), c.translate(14, 11), c.rotate(math.radians(-32)), c.arc(0, -2.4, 10.4, math.radians(8), math.radians(172)), c.close_path(), c.restore()), IVORY).line([(12.8, 9.4), (19.6, 2.6)], STEEL, 1.5).circ(19.6, 2.9, 1.7, RED)
    elif k == 'ice': ground(i); L([(9.4, 3.6), (4, 23)], GOLD, 1.8); L([(9.4, 3.6), (14.8, 23)], GOLD, 1.8); L([(6, 15.6), (12.8, 15.6)], GOLD, 1.4); L([(9.4, 4), (9.4, 24)], STEEL, 2); i.box(9.4, 3.8, 5, 3, DARK, 0, .5).circ(20.8, 17.4, 5).box(20.8, 17.4, 9, 1.2, CYAN, edge=False).poly([(20.8, 2.6), (23.8, 8), (20.8, 10.6), (17.8, 8)], CYAN)
    elif k == 'lunarmine': ground(i); L([(9, 14), (21, 13)], ORANGE, 2.4); i.poly(star(8.4, 14.6, 7.6, 5.6, 9), STEEL).circ(8.4, 14.6, 3.4, DARK).circ(8.4, 14.6, 1.3, IVORY, edge=False).box(20.8, 14.4, 8.4, 7.4, GOLD, 0, .8).box(19, 13.4, 3, 3, DARK, edge=False).box(20.4, 20.8, 11, 4, DARK, 0, 2)
    elif k == 'lunarcity': [i.box(x, 22.5-h/2, 3.4, h, IVORY) for x, h in ((7.4, 7.5), (10.8, 12), (14.4, 16), (18, 11), (21.2, 7))]; [i.box(x, y, 1.3, 1.2, ORANGE, flat=True, edge=False) for x, y in ((14.4, 9.6), (14.4, 12.6), (14.4, 15.6), (10.8, 13.2), (10.8, 16.4), (18, 14.4), (18, 17.6), (7.4, 17.6), (21.2, 18.4))]; i.add(lambda c: c.arc(14, 22, 11.8, math.pi, 2*math.pi), CYAN, 1.5); i.box(14, 23.4, 25.6, 3, STEEL, 0, 1)
    elif k == 'mprobe': ground(i, RUST, 23); L([(6, 20), (9, 14.5), (20, 14.5), (22.4, 20)], STEEL, 1.6); i.box(13, 12.6, 15, 4.8, IVORY, 0, .8).line([(18.6, 10), (18.6, 5)], STEEL, 1.7).box(19.4, 4.4, 6.4, 3.8, IVORY, 0, .6).circ(21.2, 4.4, 1.1, DARK, edge=False); [i.circ(x, 20.8, 3.4, DARK).circ(x, 20.8, 1.4, IVORY, edge=False) for x in (5.4, 14, 22.6)]
    elif k == 'mars': ground(i, RUST, 23); [L([(14+d*.45, 17), (14+d, 23.4)], STEEL, 1.8) for d in (-8.4, 8.4)]; i.add(lambda c: (c.move_to(14, 1.8), c.curve_to(18.8, 5.4, 19.2, 9, 19.2, 19.4), c.line_to(8.8, 19.4), c.curve_to(8.8, 9, 9.2, 5.4, 14, 1.8)), IVORY).box(14, 15.6, 10.2, 1.9, RED, edge=False).circ(14, 9, 2, DARK, edge=False)
    elif k == 'marsbase': ground(i, RUST, 23); dome(i, 7.4, 22.4, 5.6, (.95, .78, .64)); i.circ(7.4, 19.4, 1.4, ORANGE, flat=True, edge=False); dome(i, 18.6, 22.4, 7.8, (.62, .88, .80)); [i.circ(x, 20, 1.9, GREEN, edge=False) for x in (14.4, 18.6, 22.8)]; i.line([(18.6, 14.6), (18.6, 22)], IVORY, 1, edge=False).line([(13.2, 17), (24, 17)], IVORY, 1, edge=False)
    elif k == 'marscity': i.poly([(2, 22), (2, 8), (7, 8), (8, 4.4), (14, 4.4), (15, 6.6), (20, 6.6), (21, 3), (26, 3), (26, 22)], RUST); [i.box(x, 22.5-h/2, 3, h, IVORY) for x, h in ((9.4, 6.4), (12.6, 9.4), (15.8, 8), (18.8, 5.4))]; [i.box(x, y, 1.2, 1.1, ORANGE, flat=True, edge=False) for x, y in ((12.6, 15), (12.6, 18), (15.8, 16.6), (15.8, 19.4), (9.4, 18.6))]; i.add(lambda c: c.arc(14, 22.4, 9.2, math.pi, 2*math.pi), CYAN, 1.5); i.box(14, 23.6, 25, 2.8, STEEL, 0, 1)
    elif k == 'prospect': i.poly(rock(17.6, 16.4, 8, 1.1, 8), MOON).circ(15.4, 14, 1.7, (.5, .5, .5), edge=False).circ(20.6, 18.6, 1.3, (.5, .5, .5), edge=False).wing(2.9, 8.9, 4.4, 3.8, 0, 2).wing(11.1, 8.9, 4.4, 3.8, 0, 2).box(7, 7.6, 4.8, 6.4, GOLD, 0, .6).oval(7, 3.8, 3.2, 1.6, 0, IVORY)
    elif k == 'defence': i.poly(rock(20.4, 14, 7, .95, 12), MOON).poly(star(13.4, 14, 6, 2.4, 7), ORANGE).circ(13.4, 14, 1.8, (1, .97, .8), flat=True, edge=False).poly([(1.8, 10), (7.4, 10), (11.4, 14), (7.4, 18), (1.8, 18)]).box(5.8, 14, 1.6, 8, RED, edge=False)
    elif k == 'beltmine': i.poly(rock(14, 19.4, 7, 1.45, 4), (.72, .56, .42)).box(14, 5.6, 9.4, 5.4, IVORY, 0, .8); [L(p, GOLD, 2.1) for p in ([(10.4, 7.4), (5, 10.6), (7.4, 16.6)], [(17.6, 7.4), (23, 10.6), (20.6, 16.6)], [(14, 8), (14, 14.6)])]
    elif k == 'ceres': i.circ(14, 15, 11, (.46, .47, .48)); [i.circ(x, y, r, (.32, .33, .34), edge=False) for x, y, r in ((8.4, 11, 2.2), (9.4, 20, 2.8), (19.6, 21, 1.9), (20.6, 9.4, 1.5))]; i.glow(15.6, 14.6, 6.4, (.9, .96, 1)).oval(15.6, 14.6, 3, 2, 0, (1, 1, 1), flat=True, edge=False)
    elif k == 'grandtour': i.oval(14, 15.4, 13, 4, -20, GOLD, 180, 360, w=2.2).circ(14, 15.4, 7.2, (.93, .78, .52)).oval(14, 15.4, 13, 4, -20, GOLD, 0, 180, w=2.2).oval(5.4, 5.4, 3.6, 3.6, 0, IVORY).line([(5.4, 5.4), (11, 2.6)], STEEL, 1.2).circ(5.4, 5.4, 1, DARK, edge=False)
    elif k == 'pulse': i.glow(4.6, 14, 6, (1, .6, .2)).poly(star(4.6, 14, 4.2, 1.7, 7), ORANGE).oval(11.4, 14, 2, 9, 0, RUST).line([(13, 10.4), (17, 10.4)], STEEL, 1.8).line([(13, 17.6), (17, 17.6)], STEEL, 1.8).poly([(16, 7.6), (21.4, 7.6), (26.6, 14), (21.4, 20.4), (16, 20.4)]).box(18.4, 14, 1.7, 12.6, RED, edge=False)
    elif k == 'star': i.add(lambda c: (c.move_to(3, 9), c.curve_to(8, 10.5, 14, 8, 17.6, 3.4), c.curve_to(17, 11, 20, 18, 24.8, 22.4), c.curve_to(17, 21, 11, 22.6, 8, 25.4), c.curve_to(8, 19, 6, 13, 3, 9)), GOLD); [L(p, EDGE, .6, flat=True, edge=False) for p in ([(3, 9), (24.8, 22.4)], [(17.6, 3.4), (8, 25.4)])]; i.circ(12.8, 14.8, 1.8).poly(star(23.4, 6, 4.4, 1.1, 4), (1, 1, .95), flat=True)
    else: raise KeyError(k)
    return i.out()


# ------------------------------------------------------------------ instruments
def surf(w, h, k=8): S = cairo.ImageSurface(cairo.FORMAT_ARGB32, w*2*k, h*2*k); c = cairo.Context(S); c.scale(2*k, 2*k); return S, c
def lin(c, y0, y1, *st):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for p, q in st: g.add_color_stop_rgba(p, *q, *([1] if len(q) == 3 else []))
    c.set_source(g)
def rad(c, x, y, r, *st, x0=None, y0=None):
    g = cairo.RadialGradient(x0 if x0 is not None else x, y0 if y0 is not None else y, 0, x, y, r)
    for p, q in st: g.add_color_stop_rgba(p, *q, *([1] if len(q) == 3 else []))
    c.set_source(g)
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2); c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()


CHROME = ((0, (.97, .99, 1)), (.30, (.62, .68, .72)), (.47, (.20, .23, .26)), (.53, (.12, .14, .16)), (.72, (.46, .51, .55)), (1, (.16, .18, .20)))


def button(lit):
    S, c = surf(72, 72); m = 36; A = lambda r, y=m: c.arc(m, y, r, 0, 2*math.pi)
    rad(c, m, m+2.5, 35.5, (0, (0, 0, 0, .7)), (.88, (0, 0, 0, .6)), (1, (0, 0, 0, 0))); A(35.5); c.fill()
    lin(c, 3, 69, *CHROME); A(32.5); c.fill(); c.set_source_rgba(1, 1, 1, .55); c.set_line_width(.7); c.arc(m, m, 32.1, math.radians(200), math.radians(340)); c.stroke()
    lin(c, 7, 65, *[(1-p, q) for p, q in CHROME[::-1]]); A(28.6); c.fill(); c.set_source_rgb(.015, .018, .02); A(26.8); c.fill()
    if lit: rad(c, m, m, 25.4, (0, (1, .40, .28)), (.55, (.96, .20, .13)), (.86, (.78, .09, .06)), (1, (.42, .03, .02)), y0=m-3)
    else: rad(c, m, m, 25.4, (0, (.42, .085, .07)), (.6, (.33, .055, .045)), (.88, (.20, .03, .025)), (1, (.09, .012, .01)), y0=m-3)
    A(25); c.fill()
    c.save(); A(25); c.clip()       # raised edge, light from above
    c.set_line_width(2.2); lin(c, 11, 61, (0, (1, .75, .68, .95 if lit else .55)), (.35, (1, .5, .4, .10)), (.65, (0, 0, 0, .05)), (1, (0, 0, 0, .6))); A(23.7); c.stroke()
    c.scale(1, .42); lin(c, 26, 58, (0, (1, .93, .9, .55 if lit else .26)), (1, (1, .9, .9, 0))); c.arc(m, 45, 17, 0, 7); c.fill(); c.restore()
    c.set_source_rgba(0, 0, 0, .28 if lit else .32); A(15.8); c.set_line_width(.9); c.stroke(); c.set_source_rgba(1, .7, .6, .30 if lit else .12); A(15.8, m+.8); c.set_line_width(.5); c.stroke()
    if lit:
        rad(c, m, m, 36, (0, (1, .25, .12, 0)), (.66, (1, .25, .12, 0)), (.74, (1, .30, .16, .55)), (1, (1, .20, .10, 0))); A(36); c.fill()
    return to_np(S, (144, 144))


def tower(full):
    S, c = surf(20, 240)
    lin(c, 0, 240, (0, (.30, .34, .37)), (1, (.13, .15, .17))); rrect(c, 1, 5, 18, 232, 3); c.fill()                        # frame
    g = cairo.LinearGradient(3, 0, 17, 0); [g.add_color_stop_rgb(p, *q) for p, q in ((0, (.02, .03, .035)), (.5, (.07, .085, .095)), (1, (.02, .03, .035)))]; c.set_source(g); rrect(c, 3.4, 9, 13.2, 224, 2); c.fill()
    if full:
        g = cairo.LinearGradient(3.4, 0, 16.6, 0); [g.add_color_stop_rgb(p, *q) for p, q in ((0, (.62, .33, .05)), (.28, (1, .74, .26)), (.42, (1, .93, .68)), (.58, (1, .72, .22)), (1, (.55, .27, .04)))]; c.set_source(g); rrect(c, 3.9, 9.5, 12.2, 223, 1.8); c.fill()
        lin(c, 9, 233, (0, (1, .95, .8, .35)), (.12, (1, .9, .6, 0)), (.75, (0, 0, 0, 0)), (1, (.2, .05, 0, .35))); rrect(c, 3.9, 9.5, 12.2, 223, 1.8); c.fill()
    for i in range(1, 12):
        y = 9+224*i/12; c.set_source_rgba(.03, .04, .05, .85) if full else c.set_source_rgba(.56, .64, .68, .45); c.set_line_width(.8 if i % 3 else 1.3); c.move_to(3.6, y); c.line_to(7 if i % 3 else 10, y); c.stroke()
    c.set_source_rgba(.85, .94, 1, .20); c.rectangle(6, 11, 1.4, 220); c.fill()
    for y in (9+56, 9+112, 9+168): lin(c, y-2, y+2, (0, (.62, .68, .72)), (1, (.18, .21, .23))); rrect(c, .5, y-1.6, 19, 3.2, .8); c.fill()     # clamps
    lin(c, 1, 9, (0, (.85, .90, .93)), (1, (.30, .34, .37))); c.move_to(4, 9); c.curve_to(4, 2.4, 16, 2.4, 16, 9); c.close_path(); c.fill(); c.rectangle(8.8, .6, 2.4, 3.4); c.fill()
    lin(c, 232, 239, (0, (.45, .50, .53)), (1, (.14, .16, .18))); rrect(c, .4, 232, 19.2, 7, 1); c.fill()
    return to_np(S, (40, 480))


def drum():
    S, c = surf(14, 18, 16); g = cairo.LinearGradient(1.5, 0, 12.5, 0); [g.add_color_stop_rgb(p, *q) for p, q in ((0, (.45, .16, .05)), (.3, (.98, .56, .18)), (.45, (1, .78, .45)), (.65, (.86, .42, .11)), (1, (.36, .12, .04)))]
    c.set_source_rgb(*EDGE); rrect(c, .5, .7, 13, 16.6, 2.6); c.fill(); c.set_source(g); c.move_to(1.6, 3.6); c.line_to(1.6, 14.6); c.curve_to(1.6, 17, 12.4, 17, 12.4, 14.6); c.line_to(12.4, 3.6); c.close_path(); c.fill()
    for y in (6.9, 11.1): c.set_source_rgba(.12, .04, .02, .75); c.set_line_width(.9); c.move_to(1.6, y); c.curve_to(1.6, y+1.7, 12.4, y+1.7, 12.4, y); c.stroke(); c.set_source_rgba(1, .85, .6, .6); c.set_line_width(.5); c.move_to(1.7, y+.75); c.curve_to(1.7, y+2.4, 12.3, y+2.4, 12.3, y+.75); c.stroke()
    lin(c, 1.4, 6, (0, (1, .86, .60)), (1, (.85, .46, .16))); c.save(); c.translate(7, 3.6); c.scale(5.4, 2.1); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill(); c.set_source_rgb(.25, .09, .03); c.save(); c.translate(9, 3.6); c.scale(1.3, .6); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill(); return to_np(S, (28, 36))


def bead(on):
    S, c = surf(12, 12, 16); lin(c, 1, 11, *CHROME); c.arc(6, 6, 5.3, 0, 7); c.fill(); c.set_source_rgb(.02, .025, .03); c.arc(6, 6, 4.1, 0, 7); c.fill()
    if on: rad(c, 6, 6, 3.7, (0, (1, 1, 1)), (.45, (.80, .94, 1)), (1, (.31, .64, .85)), y0=5)
    else: rad(c, 6, 6, 3.7, (0, (.13, .17, .20)), (1, (.05, .07, .08)), y0=5)
    c.arc(6, 6, 3.6, 0, 7); c.fill(); c.set_source_rgba(1, 1, 1, .85 if on else .30); c.save(); c.translate(6, 4.1); c.scale(1.7, .75); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill(); return to_np(S, (24, 24))


def ship():
    i = I(24, 14, 32); i.glow(3.4, 7, 5, (.45, .75, 1)); i.poly([(6.4, 5.4), (.8, 7), (6.4, 8.6)], (.75, .92, 1), flat=True, edge=False).box(10, 2.6, 5, 2.8, BLUE, 0, .3).box(10, 11.4, 5, 2.8, BLUE, 0, .3).poly([(5.8, 4.2), (8, 5), (8, 9), (5.8, 9.8)], STEEL).poly([(7.8, 4), (16.4, 4), (22.8, 7), (16.4, 10), (7.8, 10)]).box(14.4, 7, 1.4, 6, RED, edge=False); return i.out(.7)


def ring_gold():
    S, c = surf(40, 30, 16); c.set_source_rgba(0, 0, 0, .55); c.set_line_width(3.4); c.rectangle(2.6, 2.9, 34.8, 24.8); c.stroke(); lin(c, 1.5, 28.5, (0, (1, .93, .68)), (.35, (.88, .68, .30)), (.7, (.66, .46, .16)), (1, (.95, .78, .42))); c.set_line_width(2); c.rectangle(2.6, 2.6, 34.8, 24.8); c.stroke()
    c.set_source_rgba(1, .97, .82, .9); c.set_line_width(.5); c.move_to(1.8, 1.9); c.line_to(38.2, 1.9); c.stroke(); return to_np(S, (80, 60))


def pick_ring():
    S, c = surf(120, 300, 4)
    def path(d, k=8): w, h = 120-d, 300-d; c.new_path(); [getattr(c, 'move_to' if i == 0 else 'line_to')(*p) for i, p in enumerate(((d+k, d), (w-k, d), (w, d+k), (w, h-k), (w-k, h), (d+k, h), (d, h-k), (d, d+k)))]; c.close_path()
    lin(c, 0, 300, (0, (1, .80, .36, .11)), (.4, (1, .80, .36, .02)), (1, (1, .80, .36, .05))); path(2.5); c.fill()
    for w, a in ((5, .10), (3, .16)): c.set_source_rgba(1, .74, .28, a); c.set_line_width(w); path(3); c.stroke()
    lin(c, 0, 300, (0, (1, .94, .72)), (.3, (.92, .72, .34)), (1, (.72, .52, .22))); c.set_line_width(1.1); path(3); c.stroke(); return to_np(S, (240, 600))


def helmet(): i = I(); i.circ(14, 13, 10.4).box(14, 23.4, 15, 4, STEEL, 0, 1.4).oval(14, 13.4, 7.6, 6.2, 0, GOLD).oval(12.4, 10.6, 3.6, 1.5, -10, (1, .97, .85), flat=True, edge=False).box(3.6, 14, 2.6, 5.6, RED, 0, .8).box(24.4, 14, 2.6, 5.6, RED, 0, .8); return i.out()


def crosshair():
    i = I(44, 44, 16); i.circ(22, 22, 14.5, RED, w=2.2); [i.line(p, RED, 2.2) for p in ([(22, 2.6), (22, 13.5)], [(22, 30.5), (22, 41.4)], [(2.6, 22), (13.5, 22)], [(30.5, 22), (41.4, 22)])]; i.circ(22, 22, 1.7, RED).glow(22, 22, 6, (1, .2, .12)); return i.out(.8)


def plus(): i = I(32, 32); i.poly([(13, 4), (19, 4), (19, 13), (28, 13), (28, 19), (19, 19), (19, 28), (13, 28), (13, 19), (4, 19), (4, 13), (13, 13)], (.84, 1, .89)); return i.out()
def arrow(): i = I(32, 32); i.poly([(3, 16), (15, 5), (15, 12), (29, 12), (29, 20), (15, 20), (15, 27)], GOLD); return i.out()
def hammer(): i = I(18, 18, 32); i.line([(4, 15), (10.6, 7.4)], (.80, .52, .26), 2.5).poly([(5.4, 5.6), (8.6, 2.4), (11.4, 2.6), (15.8, 7), (13, 9.8), (11.4, 8.2), (9.8, 9.6)], (.86, .90, .92)); return i.out(.8)


def load():
    i = I(18, 18, 32); i.add(lambda c: (c.move_to(6, 1.6), c.curve_to(9, 4.2, 8.8, 7, 8.8, 12.6), c.line_to(3.2, 12.6), c.curve_to(3.2, 7, 3, 4.2, 6, 1.6)), IVORY).poly([(3.2, 9.6), (1.4, 14), (3.6, 13.4)], RED).poly([(8.8, 9.6), (10.6, 14), (8.4, 13.4)], RED).circ(6, 6.4, 1.1, DARK, edge=False)
    i.add(lambda c: (c.move_to(6, 13.4), c.curve_to(6, 17.8, 13.6, 17.6, 13.6, 13.6), c.line_to(13.6, 10)), ORANGE, 1.7).poly([(13.7, 4.2), (16.9, 9.4), (10.9, 9.4)], ORANGE); return i.out(.8)


def crane(): i = I(24, 24, 32); [i.line(p, GOLD, w) for p, w in (([(8, 21.4), (8, 3)], 2.6), ([(2.4, 6.4), (21.6, 6.4)], 2.4), ([(3, 6), (8, 2.6), (21, 6)], 1.1))]; i.box(3.6, 9, 3.8, 3.6, STEEL, 0, .4).line([(18, 7), (18, 12)], IVORY, 1.1).box(18, 14.6, 5.6, 5, IVORY, 0, .5).box(8, 21.8, 9.4, 2.6, STEEL, 0, .6); return i.out(.9)


SMALL = dict(button_dark=lambda: button(0), button_lit=lambda: button(1), tower_empty=lambda: tower(0), tower_full=lambda: tower(1), drum=drum, bead=lambda: bead(1), bead_empty=lambda: bead(0), ship=ship, ring_gold=ring_gold,
             helmet=helmet, crosshair=crosshair, plus=plus, arrow=arrow, hammer=hammer, load=load, crane=crane, pick_ring=pick_ring)
