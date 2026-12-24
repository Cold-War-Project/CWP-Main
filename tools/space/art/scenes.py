"""The 44 mission cards.  Frame: about 10 units wide, x across, z up, viewer at -y."""
from kit import *
import planets as P
W, H = 456, 168
CX, CY = W, H  # centre of the double-size canvas


def shot(width=10, target=(0, 0, 0), az=0, el=8, **k): return camera(W, H, target, width, az, el, **k)


def fade(img, x=.10, bottom=.10, top=0): return img*edge_fade(W, H, x, bottom, top)[..., None]


def limb(rise=95, lat=30, lon=0, R=1150, alpha=.62, x=0, light=None, kind='earth', roll=0, **k):
    """Edge of a globe along the lower side of the card."""
    im = P.globe(blank(W, H), kind, CX+x, H*2-rise+R, R, lat, lon, roll, light=P.LIGHT if light is None else light, **k)
    return fade(im)*alpha


NIGHT = (0, .42, -.90)


def small(kind, x, y, r, alpha=.9, lat=20, lon=0, **k): return P.globe(blank(W, H), kind, x, y, r, lat, lon, **k)*alpha


def starry(n, seed, b=.8): return fade(stars(blank(W, H), n, seed, b), .05, .05, .05)


def space(sh, bg=None, n=26, seed=1, **k):
    im, _ = render(sh, **k); b = bg if bg is not None else blank(W, H)
    return over(im, over(b, starry(n, seed, .7)))


GMASK = lambda x=.13, b=.30: edge_fade(W, H, x, b)*.60     # thin ground: the subject stays readable when the game paints the card black


def ground_shot(width=10, z=1.35, el=6, **k):
    q = dict(sun=(.80, .10), rim=2.2, fill=.5); q.update(k); return camera(W, H, (0, 0, z), width, 0, el, **q)


def wings(x0, w, h, cells, z=0, y=0, tilt=60, material='solar', boom=.25):
    """Pair of panels left and right."""
    for s in (-1, 1):
        panel((s*(x0+boom+w/2), y, z), w, h, cells, (tilt, 0, 0), material=material); cyl((s*x0, y, z), (s*(x0+boom), y, z), .05, 'steel', seg=12)


def ang(a): return math.cos(math.radians(a)), math.sin(math.radians(a))


# ------------------------------------------------------------------ low orbit
def orbit():
    with at((1.7, 0, .25)):
        sphere((0, 0, 0), .95, 'silver'); torus((0, 0, 0), .955, .022, 'steel', (0, 80, 0))
        for a in (72, 162, 252, 342):
            u = Vector((0, *ang(a))); p = Vector((-.25, 0, 0))+u*.93; q = Vector((-5.3, 0, 0))+u*1.62
            cyl(p-u*.12, p+(q-p).normalized()*.35, .07, 'steel', .04); cyl(p, q, .028, 'silver', .018, seg=10)
    return space(shot(az=-16, el=5), limb(88, 28, 10))


def recon():
    with at((-.6, 0, .20), (0, 24, 0), .84):
        cyl((0, 0, -.35), (0, 0, 1.35), .52, 'white'); lathe([(.52, 1.35), (.30, 1.62)], 'grey'); cyl((0, 0, -.62), (0, 0, -.35), .52, 'gold')
        lathe([(.36, 0), (.36, .75), (.44, .80), (.44, .95)], 'dark', aim((0, 0, -.62), (0, 0, -2))); lathe([(.40, 0), (0, .02)], 'blue', aim((0, 0, -1.5), (0, 0, -2)))
        cyl((0, 0, .5), (0, 0, .62), .53, 'red'); wings(.52, 1.35, .62, (4, 2), .75, tilt=35)
    with at((2.55, -.2, -.55), (0, -28, 0)):
        lathe([(.10, .62), (.30, .5), (.34, .25), (.46, -.12), (.40, -.3), (0, -.42)], 'gold'); torus((0, 0, .25), .35, .03, 'steel')
    return beam(space(shot(el=6), limb(70, 48, 38)), (720, 175), (640, 100), 16, 3, (1, .72, .35), 0, .38, 6)


def spiral(img, cx, cy, r, squash=.42, col=(.92, .95, .98), alpha=.95):
    X, Y = grid(img); u, v = (X-cx)/r, (Y-cy)/(r*squash); q = np.hypot(u, v); th = np.arctan2(v, u); w = th-2.9*np.log(q+.05)
    n = P.fbm(np.stack([u, v, 0*u], -1)*3.5, 6, 400); t2 = P.fbm(np.stack([q*3, np.cos(w), np.sin(w)], -1)*2.0, 6, 410)
    arm = .5+.5*np.cos(2*(th-2.6*np.log(q+.06))); d = P.smooth(.18, .85, arm*.75+.6*t2+.45*np.exp(-(q/.35)**2)+.25*n)*(1-P.smooth(.55, 1.08, q+.35*n))
    d = np.maximum(d, (1-P.smooth(.20, .34, q))*.98)*P.smooth(.035, .075, q)
    gy, _ = np.gradient(ndi.gaussian_filter(d, 2)); s = np.clip(.80+gy*14, .45, 1.12); a = d*alpha
    c = np.array(col)*s[..., None]*(.78+.22*np.clip(d, 0, 1))[..., None]
    return over(np.concatenate([np.clip(c, 0, 1)*a[..., None], a[..., None]], -1), img)


def weather():
    with at((-1.9, 0, .72), (10, -8, 22)):
        box((0, 0, 0), (1.05, .9, 1.0), 'gold', bevel=.05); box((0, 0, .62), (.8, .7, .24), 'white', bevel=.03)
        lathe([(.24, 0), (.24, .28), (.30, .30), (.30, .42)], 'dark', aim((-.2, -.2, -.5), (-.2, -.2, -1))); cyl((.28, .1, -.5), (.28, .1, -.78), .13, 'steel')
        wings(.52, 1.7, .95, (5, 3), .1, tilt=62)
    bg = spiral(limb(150, 24, -48, R=800, alpha=.72, clouds=.25), 590, 232, 250, .36)
    return space(shot(el=10), fade(bg), 22, 3)


def crew():
    with at((.75, 0, 0), (0, 0, 14)):
        sphere((0, 0, 0), 1.45, 'cream')
        with at((.42, -1.30, .16), (90, 0, 18)):
            lathe([(.60, -.06), (.60, .13), (.46, .15), (.44, .02)], 'steel', cap=False)
            for i in range(10): sphere((.53*math.cos(i*.628), .53*math.sin(i*.628), .15), .04, 'dark', 10)
            lathe([(.45, -.02), (0, -.02)], 'glow:1,.72,.35,.55', cap=False)
            sphere((0, -.04, .02), .33, 'white', 40, m=Matrix.Diagonal((1, 1, .5, 1)))
            sphere((0, -.05, .12), .235, 'rgb:.62,.36,.24,.7', 32, m=Matrix.Diagonal((.92, 1.08, .4, 1)))
            for sx in (-1, 1): sphere((sx*.085, 0, .215), .026, 'black', 10)
            box((0, -.155, .20), (.10, .018, .02), 'rgb:.35,.10,.08'); box((0, .17, .14), (.34, .05, .1), 'rgb:.55,.55,.56')
        with at((-1.25, 0, 0), (0, -90, 0)):
            lathe([(.95, 0), (1.22, .35)], 'steel'); lathe([(1.22, .35), (1.22, .8), (.62, 1.5)], 'grey'); nozzle((0, 0, 1.5), (0, 0, 2), .42, .45, 'dark')
            for i in range(14): sphere((1.12*math.cos(i*.449), 1.12*math.sin(i*.449), .16), .21, 'silver', 20)
        for s in (-1, 1): cyl((-1.9, 0, s*1.1), (-2.7, -.2, s*1.72), .025, 'silver', seg=8)
        torus((0, 0, 0), 1.46, .035, 'steel', (0, 78, 0))
    return space(shot(el=3), limb(64, 52, 65), 26, 4)


def apollo():
    """Nose at the origin pointing +x."""
    M = aim((0, 0, 0), (-1, 0, 0)); lathe([(.20, 0), (.22, .22), (.30, .26), (.92, 1.15), (.88, 1.24)], 'silver', M)
    lathe([(.88, 1.24), (.88, 2.9)], 'white', M); lathe([(.885, 1.55), (.885, 1.62)], 'dark', M); nozzle((-2.9, 0, 0), (-4, 0, 0), .55, .75, 'steel')
    for a in (45, 135, 225, 315): c, s = ang(a); box((-1.95, .9*c, .9*s), (.32, .14, .14), 'dark')


def soyuz():
    """Nose at the origin pointing -x."""
    M = aim((0, 0, 0), (1, 0, 0)); lathe([(.22, 0), (.24, .2)], 'steel', M); sphere((.82, 0, 0), .70, 'olive')
    lathe([(.38, 1.42), (.62, 1.55), (.78, 1.95), (.80, 2.3)], 'olive', M); lathe([(.80, 2.3), (.80, 3.2), (.95, 3.45)], 'grey', M); lathe([(.805, 2.42), (.805, 2.5)], 'white', M)
    for s in (-1, 1): panel((2.85, 0, s*1.36), 1.0, 1.0, (3, 3), (90, 0, 0)); cyl((2.85, 0, s*.8), (2.85, 0, s*.9), .05, 'steel')


def docking():
    with at((0, 0, .04), (0, -4, -7)):
        with at((-.16, 0, 0)): apollo()
        with at((.16, 0, 0)): soyuz()
    return glow(space(shot(11.8, (.05, 0, .06), el=8), limb(62, 38, -5), 26, 5), 452, 165, 20, (1, .82, .45), .8)


def burst(img, x, y, r, seed=1, col=(1, .62, .22), core=(1, .95, .8), n=26):
    rng = np.random.default_rng(seed); X, Y = grid(img); th = np.arctan2(Y-y, X-x); q = np.hypot(X-x, Y-y)/r; f = np.zeros_like(q)
    for _ in range(n):
        a = rng.uniform(-np.pi, np.pi); L = rng.uniform(.5, 1.25); w = rng.uniform(.015, .055); d = np.abs((th-a+np.pi) % (2*np.pi)-np.pi)
        f = np.maximum(f, np.exp(-(d/w)**2)*np.clip(1-q/L, 0, 1)**.8)
    img = glow(img, x, y, r*.9, col, .55, 1.4); img = add(img, np.clip(f, 0, 1)[..., None]*np.array(col)); return glow(img, x, y, r*.34, core, 1, 1.6)


def shards(n, c, r, seed, material='steel', size=.16, squash=.7):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(0, 6.283); q = r*rng.uniform(.35, 1); s = size*rng.uniform(.4, 1.3)
        box((c[0]+q*math.cos(a), c[1]+rng.uniform(-.3, .3), c[2]+q*math.sin(a)*squash), (s*1.6, s, s*.25), material, tuple(rng.uniform(0, 360, 3)))


def asat():
    with at((-1.35, 0, 0), (0, 0, 30)):
        with at((0, 0, 0), (0, 90, 0)):
            lathe([(.62, -.9), (.70, -.75), (.70, .35), (.42, .85), (.30, 1.25)], 'dark', seg=8, smooth=20); lathe([(.30, 1.25), (.36, 1.3), (.36, 1.42), (.26, 1.42), (.25, 1.3)], 'steel'); lathe([(.25, 1.36), (0, 1.36)], 'glow:1,.12,.06,5', cap=False)
        for a in (45, 135, 225, 315):
            y, z = ang(a); cyl((-.2, y*.6, z*.6), (-.2, y*1.15, z*1.15), .06, 'steel'); nozzle((-.05, y*1.2, z*1.2), (-1, y*1.35, z*1.35), .24, .42, 'steel'); sphere((-.02, y*1.2, z*1.2), .17, 'mid', 20)
        lathe([(.705, -.4), (.705, -.28)], 'red', aim((0, 0, 0), (1, 0, 0)), seg=8, smooth=20)
    shards(13, (2.75, .4, .15), 1.5, 3); panel((3.6, .3, .85), .8, .42, (3, 2), (60, 30, 20)); panel((1.75, .2, .95), .5, .4, (2, 2), (40, -50, 10))
    im, _ = render(shot(el=8)); return over(im, over(burst(blank(W, H), 712, 154, 150, 4), over(limb(55, 20, 40, light=NIGHT), starry(24, 6))))


def survey():
    with at((-.35, 0, .72), (0, 0, 14)):
        box((0, 0, 0), (.95, .8, .9), 'gold', bevel=.04); box((0, 0, .55), (.7, .6, .2), 'white', bevel=.03); lathe([(.26, 0), (.26, .35), (.33, .38), (.33, .5)], 'dark', aim((0, 0, -.45), (0, 0, -1)))
        wings(.48, 3.1, .98, (8, 2), .1, tilt=58, boom=.35)
    bg = limb(128, 30, -98, R=1000, alpha=.55, clouds=.35)
    # the mapped strip: bands of false colour, drawn as if lying on the ground
    X, Y = grid(bg); y0 = 336-104+(X-CX)**2/2000; t = (Y-y0)/104; xc = 430-60*t; hw = 105+110*np.clip(t, 0, 1.2); u = (X-xc)/hw
    n = P.fbm(np.stack([u*1.4, t*1.6, 0*u], -1)*1.7+3, 6, 420); cols = np.array([(.13, .27, .33), (.24, .40, .36), (.47, .53, .38), (.72, .66, .44), (.78, .52, .30), (.58, .30, .22)])
    k = np.clip((u*.5+.5)*.9+n, 0, .999)*6; c = cols[k.astype(int)]*(.80+.35*(np.abs(k-np.round(k)) > .09))[..., None]
    a = (np.abs(u) < 1)*np.clip(t*12, 0, 1)*.92; ln = (np.abs(np.abs(u)-1) < .02)*(t > .02); c = np.where(ln[..., None], ICE, c)
    bg = over(fade(np.concatenate([c*a[..., None], a[..., None]], -1), .02, .06), bg)
    return beam(space(shot(el=10), bg, 20, 7), (430, 150), (425, 262), 6, 120, (.55, .85, 1), .32, .04, 3, under=True)


def station():
    with at((.1, 0, .12), (0, 0, -20)):
        cyl((-2.7, 0, 0), (-.75, 0, 0), .52, 'white'); lathe([(.52, 0), (.30, .28)], 'grey', aim((-2.7, 0, 0), (-4, 0, 0))); lathe([(.525, 0), (.525, .10)], 'red', aim((-1.35, 0, 0), (0, 0, 0)))
        sphere((-.32, 0, 0), .50, 'grey'); cyl((.05, 0, 0), (2.0, 0, 0), .44, 'white'); lathe([(.44, 0), (.24, .3), (.24, .45)], 'grey', aim((2.0, 0, 0), (4, 0, 0)))
        cyl((-.32, 0, -.4), (-.32, 0, -1.42), .38, 'gold'); lathe([(.38, 0), (.2, .2)], 'grey', aim((-.32, 0, -1.42), (-.32, 0, -3)))
        for i in range(3): sphere((-2.35+i*.36, -.47, .16), .075, 'black', 16)
        for x in (-1.9, 1.1):
            for s in (-1, 1): panel((x, s*1.95, .1), .95, 2.5, (3, 8), (0, 34, 0)); cyl((x, s*.4, .05), (x, s*.8, .1), .055, 'steel')
    return space(shot(9.5, (0, 0, -.03), el=24), limb(82, 30, 30, R=1300), 22, 8)


def factory():
    with at((0, 0, .05), (0, 0, -14)):
        lathe([(1.0, 0), (1.0, .9)], 'white', aim((-2.9, 0, 0), (0, 0, 0))); lathe([(1.0, 0), (.55, .5), (.55, .62)], 'grey', aim((-2.9, 0, 0), (-5, 0, 0)))
        lathe([(1.0, 0), (1.0, .7), (.6, 1.1)], 'white', aim((1.7, 0, 0), (3, 0, 0))); lathe([(1.005, .15), (1.005, .27)], 'blue', aim((1.7, 0, 0), (3, 0, 0)))
        M = Matrix.Translation((-2.0, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y')   # open bay
        lathe([(1.0, 0), (1.0, 3.7), (.94, 3.7), (.94, 0)], 'white', M @ Matrix.Rotation(math.radians(-68), 4, 'Z'), arc=200, cap=False)
        lathe([(.95, 0), (0, .001)], 'mid', M, cap=False); lathe([(.95, 3.7), (0, 3.69)], 'mid', M, cap=False)
        for i, (x, h, c) in enumerate([(-1.45, .95, '.35,.95,1'), (-.8, 1.25, '.4,.75,1'), (-.1, 1.05, '.75,.55,1'), (.6, 1.3, '.35,.95,1'), (1.2, .9, '.45,.8,1')]):
            cyl((x, -.1, -.45), (x, -.1, -.28), .22, 'dark', seg=24); r = .19
            lathe([(r*.8, 0), (r, .1), (r, h*.70), (0, h)], f'glow:{c},1.5', aim((x, -.1, -.28), (x+.05*(i-2), -.15, 2)), seg=6, smooth=0); lathe([(r*.4, 0), (r*.5, .1), (r*.5, h*.42), (0, h*.58)], f'glow:{c},1.0', aim((x+.17, -.22, -.28), (x+.45, -.35, .6)), seg=6, smooth=0)
        panel((-.15, 1.02, 1.02), 3.6, .7, (10, 2), (62, 0, 0))
    return space(shot(8.3, (-.25, 0, .1), el=17), limb(58, 45, 100), 24, 9)


def netsat():
    for z, k, n, sh in ((1.22, .56, 7, 0), (.02, .92, 5, 0)):
        for i in range(n):
            with at(((i-(n-1)/2)*(9.0/n)+sh, 0, z-.12), (24, 0, 24), k):
                box((0, 0, 0), (.78, .50, .08), 'white', bevel=.02); box((0, -.02, .05), (.5, .3, .04), 'mid'); panel((.0, .98, .02), .74, 1.25, (3, 5)); cyl((0, .25, 0), (0, .36, .01), .05, 'steel')
                for q in (-.2, .2): cyl((q, -.1, -.05), (q, -.1, -.12), .10, 'goldplain', seg=16)
    im, _ = render(shot(9.9, el=20)); b = over(limb(118, 38, 18, R=900, light=NIGHT, alpha=.9, clouds=.3), starry(16, 10))
    for x in (-3.6, -1.8, 0, 1.8, 3.6): b = beam(b, (456+x*92, 176), (456+x*80, 262), 2, 26, (.55, .85, 1), .30, .03, 2)
    return over(im, b)


def cleaner():
    with at((-2.55, 0, .1), (0, 0, -8)):
        box((0, 0, 0), (1.25, .95, .95), 'white', bevel=.06); box((.68, 0, 0), (.16, .7, .7), 'gold'); nozzle((-.62, 0, 0), (-2, 0, 0), .30, .42)
        for s in (-1, 1): panel((-.05, 0, s*1.05), .95, .95, (3, 3), (90, 0, 0)); cyl((-.05, 0, s*.4), (-.05, 0, s*.6), .05, 'steel')
        box((0, -.48, .1), (.5, .03, .3), 'orange')
    n = 14; tip = Vector((-1.75, 0, .1)); C = Vector((1.9, 0, .05)); R = [(0, .05), (.22, .62), (.45, 1.12), (.68, 1.42), (.88, 1.40), (1.0, 1.12)]   # net
    pt = lambda t, r, a: tip+(C-tip)*t*1.12+Vector((0, r*math.cos(a), r*math.sin(a)))
    with one():
        for t, r in R[1:]: tube([pt(t, r, a) for a in np.linspace(0, 6.2832, 48, endpoint=False)], .026, 'silver', 6, True)
        for i in range(n): tube([pt(t, r, 6.2832*i/n+.5*t) for t, r in R], .022, 'silver', 6)
    for i in range(0, n, 2): sphere(pt(1.0, 1.12, 6.2832*i/n+.5), .10, 'orange', 16)
    panel((1.0, .1, .15), 1.5, .85, (5, 3), (58, 26, 10)); box((1.95, 0, -.28), (.45, .35, .4), 'gold', (20, 40, 10)); shards(5, (1.2, 0, 0), .8, 5, 'solar', .14)
    return space(shot(10.4, (-.05, 0, .03), az=20, el=12), limb(50, 20, 80), 22, 11)


def ringline(c, rx, ry, roll=0, w=1.8, a=.6, col=ICE):
    """Ellipse as a fine light line; returns (far half, near half)."""
    L = blank(W, H); X, Y = grid(L); r = math.radians(roll); u = (X-c[0])*math.cos(r)-(Y-c[1])*math.sin(r); v = -(X-c[0])*math.sin(r)-(Y-c[1])*math.cos(r)
    q = np.hypot(u/rx, v/ry); g = np.hypot(u/rx**2, v/ry**2)/np.maximum(q, .01); k = np.exp(-((q-1)/np.maximum(g, 1e-6)/w)**2)*a
    L = np.concatenate([np.array(col)*k[..., None], k[..., None]], -1); near = (v < 0)[..., None]; return L*~near, L*near


def shield():
    pos = [Vector((3.75*math.cos(6.2832*(i+.5)/8), 3.75*math.sin(6.2832*(i+.5)/8), 0)) for i in range(8)]; sh = shot(9.8, el=17)
    for p in pos:
        with at(p, (0, 0, math.degrees(math.atan2(p.y, p.x))), .84):
            box((0, 0, 0), (.42, .42, .34), 'mid', bevel=.03); cyl((-.2, 0, -.05), (-.62, 0, -.22), .085, 'red', .06)
            for s in (-1, 1): panel((.05, s*.62, .05), .38, .72, (2, 4), (0, -20, 0))
    im, _ = render(sh); g = small('earth', 456, 168, 122, 1, 38, 20, clouds=.7); far = np.arange(336)[:, None, None] < 138
    b, f = ringline((456, 168), 349, 349*math.sin(math.radians(17))); b = over(over(f, over(g, over(im*far, b))), starry(20, 12, .6))
    p = sh.project(pos[5]+Vector((.1, 0, -.15))); t = (470, 196)
    b = beam(b, p, t, 3, 1.6, (1, .22, .16), 1, .95, 2); b = beam(b, p, t, 9, 7, (1, .2, .12), .35, .3, 9); b = over(im*~far, b)
    return glow(glow(b, *t, 26, (1, .40, .2), .95, 1.4), *t, 9, (1, .95, .85), 1)


# ------------------------------------------------------------------ medium orbit
def monitor():
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.45); V = [v.co[:] for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    with at((-1.5, 0, .10), (14, 12, 20)):
        mesh(V, F, 'steel', smooth=0)
        for f in F:
            a, b, c = [Vector(V[i]) for i in f]; m = (a+b+c)/3; n = m.normalized()
            mesh([m+(q-m)*.8+n*.012 for q in (a, b, c)], [(0, 1, 2)], 'rgb:.025,.055,.14,.25', smooth=0); cyl(m, m+n*.10, .13, 'goldplain', seg=20)
        for v in V: cyl(v, Vector(v)*1.14, .05, 'dark', seg=10)
    im = space(shot(el=6), limb(112, 48, 70, R=900, light=NIGHT, alpha=.85, clouds=.3), 26, 13)
    im = burst(im, 690, 262, 74, 5, (1, .72, .35), (1, 1, .95), 18); X, Y = grid(im); q = np.hypot((X-690)/118, (Y-262)/34); return add(im, (np.exp(-((q-1)/.05)**2)*.55)[..., None]*np.array([1, .8, .55]))


def nav():
    sh = shot(9.8, el=0); c = (456, 168); rx, ry = 348, 94; t = (470, 128); P2 = []; b = starry(20, 14, .6); fr = blank(W, H)
    for roll in (17, -17):
        k, n = ringline(c, rx, ry, roll, 1.7, .75); b = over(k, b); fr = over(n, fr)
        for a in (.42, 2.72):
            x, y, r = rx*math.cos(a), ry*math.sin(a), math.radians(roll); P2.append((c[0]+x*math.cos(r)-y*math.sin(r), c[1]-x*math.sin(r)-y*math.cos(r)))
    im = over(fr, over(small('earth', *c, 104, 1, 32, 12, clouds=.6), b))
    for x, y in P2:
        im = beam(im, (x, y), t, 1.6, 1.3, (.55, 1, .78), .85, .85, 1.6)
        with at(((x-456)/912*9.8, 0, (168-y)/912*9.8), (0, 0, 18), .92): box((0, 0, 0), (.42, .42, .52), 'gold', bevel=.03); wings(.21, .85, .40, (4, 2), 0, tilt=55, boom=.1); lathe([(.10, 0), (.20, .16)], 'white', aim((0, 0, -.26), (0, 0, -1)))
    s, _ = render(sh); im = glow(over(s, im), *t, 20, (.55, 1, .75), .9); return glow(im, *t, 7, (1, 1, 1), 1)


def bombard():
    with at((-.35, 0, .18), (0, 124, 0)):
        lathe([(0, 2.15), (.10, 2.08), (.16, 1.95), (.92, -.55)], 'dark'); lathe([(.92, -.55), (.98, -.62), (.98, -.85), (.80, -1.0)], 'mid'); lathe([(.725, .115), (.69, .22)], 'red')
        lathe([(.66, -1.0), (.60, -1.28), (.44, -1.30)], 'steel'); lathe([(.42, -1.24), (0, -1.24)], 'glow:1,.10,.05,5', cap=False)
        for a in range(4): c, s = ang(45+90*a); nozzle((.78*c, .78*s, -.98), (.95*c, .95*s, -2), .16, .3, 'steel')
        for a in range(3): c, s = ang(120*a-90); box((1.0*c, 1.0*s, -.7), (.5, .05, .5), 'black', (0, 0, 120*a-90))
    sh = shot(el=4); im = space(sh, limb(92, 52, 38, R=1000, light=NIGHT, alpha=.85, clouds=.3), 24, 15); x, y = sh.project((-.35-1.35*math.sin(math.radians(124)), 0, .18-1.35*math.cos(math.radians(124)))); return glow(im, x, y, 40, (1, .16, .08), .9, 1.3)


def laser():
    with at((-.9, 0, .15), (0, 97, 0)):
        lathe([(.60, -1.5), (.60, -.2)], 'white'); lathe([(.605, -.75), (.605, -.60)], 'red'); lathe([(.60, -1.5), (.34, -1.8)], 'dark'); cyl((0, 0, -1.8), (0, 0, -2.35), .28, 'gold')
        truss((0, 0, -.2), (0, 0, 1.5), .92, 3, .035, 'silver')
        lathe([(.95, 1.62), (.95, 1.72), (.80, 1.60), (.62, 1.50), (.55, 1.45)], 'steel', cap=False); lathe([(.92, 1.68), (.55, 1.52), (.15, 1.48)], 'goldplain', cap=False); torus((0, 0, 1.72), .95, .05, 'white')
        for s in (-1, 1): panel((0, s*1.25, -1.05), .95, 1.2, (4, 4), (0, 60, 0)); cyl((0, s*.5, -1.05), (0, s*.7, -1.05), .05, 'steel')
        cyl((0, 0, 1.4), (0, 0, 2.05), .05, 'steel'); lathe([(.20, 2.0), (.26, 2.1), (0, 2.16)], 'dark')
    im = space(shot(el=12, az=-14), limb(58, 30, 140, light=NIGHT), 26, 16); a, b = (560, 170), (912, 196)
    im = beam(im, a, b, 9, 7, (1, .10, .06), .95, .85, 4, under=True); im = beam(im, a, b, 24, 20, (1, .10, .05), .35, .28, 22, under=True); return beam(im, (590, 172), b, 2.5, 2, (1, .85, .8), .95, .9, 2)


# ------------------------------------------------------------------ geostationary
def telecom():
    with at((-.05, 0, .42), (0, 0, 0), .88):
        cyl((0, 0, -.72), (0, 0, .62), .82, 'blue')
        with one():
            for i in range(24): c, s = ang(15*i); cyl((.822*c, .822*s, -.70), (.822*c, .822*s, .60), .012, 'silver', seg=6)
            for z in (-.72, -.27, .17, .62): torus((0, 0, z), .825, .018, 'silver')
        lathe([(.82, .62), (.5, .70), (.18, .72), (.14, .95)], 'steel'); dish((0, 0, .92), (-.55, -1.0, .75), .62, 'white', .2); nozzle((0, 0, -.72), (0, 0, -2), .28, .3, 'dark')
    im = space(shot(el=12), limb(112, 28, -35, R=620, alpha=.8, clouds=.45), 24, 17)
    for t in ((216, 288), (668, 280)):
        im = beam(im, (450, 158), t, 3, 34, (.65, .88, 1), .62, .20, 2, under=True); X, Y = grid(im); q = np.hypot((X-t[0])/36, (Y-t[1])/12); im = add(im, (np.exp(-((q-1)/.10)**2)*.9+(q < 1)*.18)[..., None]*np.array([.75, .93, 1]))
    return im


def warning():
    with at((-.75, 0, .22), (0, 124, 0), .82):
        lathe([(.88, -1.5), (.88, -.35)], 'white')
        with one():
            for i in range(20): c, s = ang(18*i); box((.885*c, .885*s, -.93), (.03, .17, .95), 'blue', (0, 0, 18*i))
        lathe([(.88, -.35), (.55, .0)], 'grey'); lathe([(.50, -.1), (.50, 1.55), (.56, 1.6), (.56, 1.9), (.48, 1.9), (.47, 1.6)], 'dark'); lathe([(.46, 1.66), (0, 1.66)], 'glow:.35,.12,.5,.8', cap=False); lathe([(.505, .5), (.505, .62)], 'goldplain')
        for a in range(4): c, s = ang(45+90*a); panel((1.42*c, 1.42*s, -1.45), 1.0, .7, (3, 2), (0, 0, 45+90*a))
    im = space(shot(el=6), limb(120, 58, 60, R=800, light=NIGHT, alpha=.85, clouds=.35), 26, 18)
    im = beam(im, (742, 214), (735, 262), 1.5, 6, (1, .80, .55), .9, .15, 2); im = glow(im, 742, 212, 12, (1, .6, .2), 1, 1.4); return glow(im, 742, 212, 5, (1, 1, .9), 1)


def house(x, y, w, h, z, roof='red', wall='cream', d=.7, lit=(), rot=0):
    if rot:
        with at((x, y, 0), (0, 0, rot)): return house(0, 0, w, h, z, roof, wall, d, lit)
    box((x, y, z+h/2), (w, d, h), wall); a, b, t = w*.56, d*.6, z+h
    mesh([(x-a, y-b, t), (x+a, y-b, t), (x+a, y+b, t), (x-a, y+b, t), (x-a, y, t+w*.42), (x+a, y, t+w*.42)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], roof, smooth=0)
    for q in lit: box((x+q*w, y-d*.5-.01, z+h*.55), (w*.17, .03, h*.34), 'glow:1,.72,.32,1.6')


def broadcast():
    with at((0, 0, .95), (0, 0, 10)):
        box((0, 0, 0), (.95, .8, 1.0), 'gold', bevel=.05); wings(.48, 2.5, .95, (7, 2), .05, tilt=62, boom=.3)
        for s in (-1, 1): dish((s*.42, -.35, -.35), (s, -1.1, -1.3), .40, 'white', .2)
    z = -2.0
    for x, w, h, r, l in [(-3.9, .95, .42, 'red', (-.25, .25)), (-2.6, 1.15, .55, 'mid', (-.28, 0, .28)), (-1.2, .9, .40, 'red', (.2,)), (.15, 1.1, .52, 'olive', (-.25, .25)), (1.5, .95, .42, 'red', (-.22, .25)), (2.75, 1.15, .56, 'mid', (0, .3)), (4.0, .9, .40, 'red', (-.2,))]:
        house(x, 0, w*.95, h*1.05, z, r, 'cream', .62, l, 32); dish((x+w*.10, -.12, z+h+w*.44), (x*.35, -.9, 2.2), .23, 'white', .22, back='steel')
    return fade(beam(space(shot(el=7), None, 26, 19), (456, 126), (456, 262), 10, 330, (.60, .85, 1), .26, .02, 5, under=True), .03, .10)


def solar():
    with at((-.35, 0, .55), (0, 0, 24)):
        for i in range(-3, 4):
            for j in (-1, 1): panel((i*1.28, j*1.32, 0), 1.2, 2.2, (4, 7), t=.04)
        truss((-4.6, 0, -.12), (4.6, 0, -.12), .24, 18, .03, 'silver'); cyl((0, 0, -.1), (0, 0, -.75), .10, 'steel'); lathe([(.16, 0), (.62, .20), (.64, .26)], 'white', aim((0, 0, -.7), (0, 0, -2)))
        for x in (-1.0, 1.1): box((x, 0, -.35), (.5, .35, .3), 'white', bevel=.04)
    im = space(shot(11.9, (.1, 0, -.02), el=24), limb(76, 30, 5, R=1000, alpha=.8), 20, 20); p, q = (428, 170), (443, 306)
    im = beam(im, p, q, 26, 15, (.72, 1, .86), .62, .55, 3, under=True); im = beam(im, p, q, 44, 30, (.4, .9, .75), .25, .2, 26, under=True); return glow(im, 443, 304, 40, (.65, 1, .85), .75, 1.5, 1, .35)


# ------------------------------------------------------------------ Lagrange point
def galaxy(img, x, y, r, tilt=.42, roll=-22):
    X, Y = grid(img); t = math.radians(roll); u = ((X-x)*math.cos(t)+(Y-y)*math.sin(t))/r; v = (-(X-x)*math.sin(t)+(Y-y)*math.cos(t))/r/tilt; q = np.hypot(u, v); th = np.arctan2(v, u)
    s = th-3.0*np.log(q+.03); n = P.fbm(np.stack([u, v, 0*u], -1)*5, 6, 430); arm = (.5+.5*np.cos(2*s+1.4*n))**2.2
    d = np.exp(-q*2.3)*(.35+1.2*arm*P.smooth(.08, .3, q))*(1+n)*(1-P.smooth(.8, 1.15, q)); dust = (.5+.5*np.cos(2*s+1.4*n+1.0))**6*P.smooth(.12, .3, q)*.55; d = np.clip(d*(1-dust), 0, 1)
    c = d[..., None]*np.array([.62, .78, 1.15])*1.15+np.exp(-(q/.16)**1.3)[..., None]*np.array([1, .85, .6])
    k = (P.noise(np.stack([X/3.1, Y/3.1, 0*X], -1), 440) > .52)*arm*(q < .95)*(q > .2); c = c+(k*.5)[..., None]*np.array([1, .6, .75]); return add(img, np.clip(1-np.exp(-c*1.5), 0, 1))


def telescope():
    with at((-1.1, 0, -.2), (0, 66, 0), .86):
        lathe([(.86, -1.55), (.86, -.35), (.70, -.30), (.70, 1.55), (.64, 1.55), (.64, .6)], 'silver'); lathe([(.63, .62), (0, .62)], 'black', cap=False)
        for z, r in ((-1.2, .87), (-.7, .87), (.1, .71), (.6, .71), (1.1, .71)): torus((0, 0, z), r, .025, 'steel')
        with at((-.70, 0, 1.55), (0, -112, 0)): lathe([(.70, 0), (.70, .05)], 'silver', Matrix.Translation((.70, 0, 0)))
        for s in (-1, 1): panel((-s*1.45, -.1, .1), 1.15, .9, (5, 3), (90, 0, 0), material='solar'); cyl((-s*.7, 0, .1), (-s*.95, -.1, .1), .05, 'steel')
        box((0, -.75, -.95), (.4, .3, .5), 'white', bevel=.03)
    im, _ = render(shot(el=12)); return over(im, over(galaxy(blank(W, H), 668, 118, 210), starry(46, 21, .9)))


def depot():
    cyl((-.6, 0, -1.55), (-.6, 0, 1.6), .16, 'steel'); lathe([(.3, 0), (.16, .25)], 'grey', aim((-.6, 0, 1.6), (-.6, 0, 3))); cyl((-.6, 0, -.12), (-.6, 0, .12), .34, 'white')
    for x, z in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        c = Vector((-.6+x*1.08, 0, z*.82)); cyl((-.6, 0, 0), c, .08, 'steel'); sphere(c, .76, 'white'); torus(c, .765, .03, 'steel'); lathe([(.10, 0), (.10, .08)], 'red', aim(c+Vector((0, 0, .75)), c+Vector((0, 0, 2))))
    panel((-3.4, 0, 0), 1.5, 1.35, (5, 5), (68, 0, 0)); cyl((-2.6, 0, 0), (-.7, 0, 0), .05, 'steel')
    with at((3.3, 0, -.25), (0, -8, 0)):
        M = aim((-1.1, 0, 0), (2, 0, 0)); lathe([(.12, -.25), (.16, 0), (.48, .55), (.50, .6), (.50, 1.7)], 'white', M); lathe([(.505, .85), (.505, .97)], 'orange', M); nozzle((.62, 0, 0), (2, 0, 0), .36, .5, 'steel')
    tube([(1.14+1.0*t, -.2, -.45-1.05*math.sin(math.pi*min(t*1.08, 1))*(1-.35*t)+.25*t) for t in np.linspace(0, 1, 24)], .055, 'orange')
    return space(shot(10.5, el=8), small('moon', 770, 62, 34, .8, 0, 0), 34, 22)


def sparks(im, x, y, r, seed):
    rng = np.random.default_rng(seed)
    for _ in range(16):
        a = rng.uniform(.1, 3.04) if rng.uniform() < .75 else rng.uniform(3.1, 6.2); L = r*rng.uniform(.35, 1); im = beam(im, (x, y), (x+L*math.cos(a), y+L*math.sin(a)*.9), 1.1, .5, (1, .75, .35), .95, .2, 1.2)
    return glow(glow(im, x, y, r*.45, (.55, .75, 1), .8, 1.4), x, y, r*.16, (1, 1, 1), 1)


def yard():
    X0, X1, r = -3.7, 3.7, 1.28
    for y in (-r, r):
        for z in (-r, r): truss((X0, y, z), (X1, y, z), .20, 20, .026, 'silver')
    for x in (X0, -1.23, 1.23, X1):
        for s in (-r, r): cyl((x, -r, s), (x, r, s), .06, 'steel'); cyl((x, s, -r), (x, s, r), .06, 'steel')
    M = aim((-2.9, 0, 0), (0, 0, 0)); lathe([(.05, 0), (.35, .30), (.58, .8), (.66, 1.3), (.66, 2.6)], 'white', M); lathe([(.665, 1.7), (.665, 1.85)], 'blue', M)
    for x in (.05, .5, .95, 1.4, 1.85): torus((x, 0, 0), .64, .04, 'copper', (0, 90, 0), 48, 10)
    for i in range(8): c, s = ang(45*i); cyl((-.3, .62*c, .62*s), (1.9, .62*c, .62*s), .025, 'steel', seg=8)
    sphere((.75, 0, 0), .42, 'grey'); lathe([(.60, 0), (.45, .3)], 'mid', aim((1.95, 0, 0), (3, 0, 0))); nozzle((2.2, 0, 0), (3, 0, 0), .42, .6)
    cyl((.95, -r, r-.1), (.98, -.75, .75), .05, 'yellow'); cyl((-.6, -r, -r+.1), (.05, -.72, -.55), .05, 'yellow'); box((.95, -r, r-.05), (.35, .3, .25), 'yellow', bevel=.03)
    sh = shot(10.7, az=22, el=14); im = space(sh, None, 30, 23, outer=3.4, strong=2.4)
    for p, s in (((.98, -.66, .62), 3), ((.05, -.66, -.50), 6)): im = sparks(im, *sh.project(p), 46, s)
    return im


def capture():
    c = Vector((-.1, 0, 0)); rock(c, 1.28, 'rock', 11, (1.35, 1.1, 1.0), .42, 14); D = [Vector((ang(a)[0]*1.25, -.35, ang(a)[1])) for a in (35, 145, 215, 325)]
    for d in D:
        cyl(c+d*.95, c+d*1.42, .10, 'steel')
        with at(c+d*1.42): cyl((.35, 0, 0), (-.35, 0, 0), .26, 'white'); lathe([(.265, .1), (.265, .2)], 'red', aim((.35, 0, 0), (-1, 0, 0))); nozzle((-.35, 0, 0), (-1, 0, 0), .24, .36, 'steel', 'glow:.45,.75,1,5')
    sh = shot(el=5); im = space(sh, small('earth', 806, 92, 33, .95, 20, 20), 40, 24)
    for d in D: x, y = sh.project(c+d*1.42+Vector((-.72, 0, 0))); im = beam(im, (x+6, y), (x-105, y), 11, 3, (.45, .75, 1), .85, 0, 8, under=True)
    return im


def sunshade():
    rng = np.random.default_rng(4)
    for j in range(-2, 3):
        for i in range(-3, 4):
            if abs(i)+abs(j)*.6 > 3.4: continue
            with at((-1.0+i*1.02+(j % 2)*.51, rng.uniform(-.8, .8), j*.72+.05), (rng.uniform(-14, 6), rng.uniform(-9, 9), rng.uniform(-24, 24))):
                with one():
                    lathe([(.46, 0), (.46, .02)], 'rgb:.80,.62,.34,.3', aim((0, 0, 0), (0, 1, 0)), seg=6, smooth=0)
                    for k in range(3): a, b = ang(60*k); cyl((.46*a, -.02, .46*b), (-.46*a, -.02, -.46*b), .016, 'dark', seg=6)
                sphere((0, -.04, 0), .07, 'white', 12)
    im, _ = render(shot(el=3, rim=.5, fill=.8)); X, Y = grid(im); q = np.hypot(X-300, Y-168); b = glow(blank(W, H), 300, 168, 205, (1, .55, .16), .55, 1.7)
    m = np.clip(136-q, 0, 1)[..., None]; lim = np.sqrt(np.clip(1-(q/136)**2, 0, 1))[..., None]; n = P.fbm(np.stack([X/34, Y/34, 0*X], -1), 5, 450)[..., None]
    s = np.clip(np.array([1, .80, .36])*(.70+.36*lim)*(1+.12*n)+.15*lim, 0, 1); b = fade(b*(1-m)+np.concatenate([s, np.ones_like(m)], -1)*m, .10, .05, .05)
    e = small('earth', 798, 168, 62, 1, 20, 100, light=(-.86, .42, .5)); q2 = np.hypot((X-782)/30, (Y-166)/30); e[..., :3] *= (1-.62*(1-P.smooth(.55, 1.15, q2)))[..., None]
    return over(im, over(e, over(b, starry(14, 25, .6))))


def habitat():
    R = 3.0; n = 128; rng = np.random.default_rng(2); sec = lambda lo, hi, r, k: [(R+r*math.cos(t), r*math.sin(t)) for t in np.radians(np.linspace(lo, hi, k))]
    lathe(sec(-160, 62, .62, 26), 'white', seg=n, cap=False, smooth=60); lathe(sec(-160, 62, .57, 26)[::-1], 'cream', seg=n, cap=False, smooth=60)
    lathe([(R-.52, -.20), (R-.2, -.22), (R+.2, -.22), (R+.50, -.18)], 'green', seg=n, cap=False); lathe([(R-.12, -.205), (R+.10, -.205)], 'water', seg=n, cap=False)
    lathe([(R-.56, -.22), (R-.60, .02), (R-.55, .05), (R-.50, -.2)], 'silver', seg=n, cap=False)
    for i in range(150):
        a = rng.uniform(0, 6.283); r = R+rng.choice([-.38, -.27, .25, .36])+rng.uniform(-.05, .05); x, y = r*math.cos(a), r*math.sin(a)
        if rng.uniform() < .55: sphere((x, y, -.10), rng.uniform(.05, .085), 'rgb:.05,.20,.04,.9', 10)
        else: box((x, y, -.13), (.11, .11, .16), 'cream', (0, 0, math.degrees(a)))
    cyl((0, 0, -.42), (0, 0, .5), .42, 'white'); lathe([(.42, 0), (.22, .22), (.22, .42)], 'grey', aim((0, 0, .5), (0, 0, 2))); lathe([(.425, .1), (.425, .2)], 'red')
    for i in range(6): c, s = ang(60*i+14); cyl((.4*c, .4*s, 0), ((R-.55)*c, (R-.55)*s, 0), .10, 'silver')
    return space(shot(10.9, (0, 0, -.40), el=25, fov=30, sun=(.80, .60)), small('moon', 838, 66, 22, .85), 34, 26)


# ------------------------------------------------------------------ Moon
def moonsky(im, n, seed, e=None):
    b = starry(n, seed, .85); return over(im, over(small('earth', *e, 1, 15, -30), b) if e else b)


def legs(n, r0, z0, r1, foot=.22, a0=45, mt='steel', th=.05, strut=True):
    for i in range(n):
        A = a0+360/n*i; c, s = ang(A); cyl((r0*c, r0*s, z0), (r1*c, r1*s, .05), th, mt, seg=12); lathe([(foot, 0), (foot*.9, .07), (foot*.3, .10)], mt, Matrix.Translation((r1*c, r1*s, 0)), 24)
        if strut:
            for d in (-20, 20): a, b = ang(A+d); cyl((r0*a, r0*b, z0*.55), (r1*c*.80+r0*c*.2, r1*s*.80+r0*s*.2, .05+z0*.2), th*.6, mt, seg=8)


def lprobe():
    terrain('moon', (18, 11), -4.5, craters=22, seed=3, flat=[(-.6, 0, 1.7)], hills=.35, big=[(2.7, .6, .8), (-3.6, 2, 1.1)])
    with at((-.6, 0, 0), (0, 0, 22), 1.12):
        legs(4, .42, 1.0, 1.35, .24, 45, 'silver'); lathe([(.5, .72), (.62, .85), (.62, 1.15), (.45, 1.25)], 'gold', seg=8, smooth=0); cyl((0, 0, 1.25), (0, 0, 1.95), .06, 'silver'); nozzle((0, 0, .75), (0, 0, 0), .24, .35, 'dark')
        panel((.32, 0, 2.02), .85, .72, (4, 3), (28, 24, 0)); dish((-.22, -.1, 1.85), (-1.5, -.8, 3.1), .36, 'white', .15); cyl((.50, -.45, 1.2), (.50, -.45, 1.5), .10, 'white'); sphere((.50, -.53, 1.42), .06, 'black', 14)
        tube([(.4, -.5, .95), (.95, -1.15, .95), (1.2, -1.4, .25)], .035, 'steel'); box((1.2, -1.4, .2), (.18, .18, .14), 'steel')
    im, _ = render(ground_shot(8.8, 1.28, 5), ground_mask=GMASK()); return moonsky(im, 30, 27, (742, 70, 44))


def lm():
    legs(4, .85, 1.15, 1.75, .30, 45, 'goldplain', .06); E = Matrix.Rotation(math.radians(22.5), 4, 'Z'); lathe([(1.0, .62), (1.05, .7), (1.05, 1.35), (1.0, 1.42)], 'gold', E, seg=8, smooth=0); nozzle((0, 0, .7), (0, 0, 0), .42, .48, 'dark')
    lathe([(.72, 1.45), (.82, 1.6), (.82, 2.1), (.6, 2.42), (.3, 2.5)], 'grey', E, seg=8, smooth=0); cyl((0, -.35, 1.92), (0, -.98, 1.92), .50, 'silver'); box((0, -.99, 1.66), (.36, .05, .36), 'grey', bevel=.02)
    for s in (-1, 1):
        mesh([(s*.10, -1.0, 2.16), (s*.30, -1.0, 2.10), (s*.14, -1.0, 1.97)], [(0, 1, 2) if s < 0 else (0, 2, 1)], 'black', smooth=0); box((s*.86, .1, 1.85), (.34, .8, .6), 'gold', bevel=.05); box((s*.80, -.72, 2.0), (.16, .16, .16), 'white'); nozzle((s*.9, -.72, 2.0), (s*2, -.72, 2.0), .09, .16)
    dish((.45, .1, 2.5), (1.1, -.8, 3.3), .28, 'white', .15); cyl((-.3, 0, 2.45), (-.3, 0, 2.95), .02, 'silver', seg=8)


def bootprint(im, x, y, s, roll):
    """Ribbed sole pressed into dust, lying in perspective."""
    X, Y = grid(im); t = math.radians(roll); u = ((X-x)*math.cos(t)+(Y-y)*2.1*math.sin(t))/s; v = (-(X-x)*math.sin(t)+(Y-y)*2.1*math.cos(t))/s
    w = .36+.09*np.cos((u-.45)*2.6)-.05*np.exp(-((u+.25)/.25)**2); f = np.sqrt(np.clip(1-np.clip((np.abs(u)-.68)/.32, 0, 1)**2, 0, 1)); d = np.abs(v)/np.maximum(w*f, 1e-3); m = (1-P.smooth(.88, 1.06, d))*(np.abs(u) < 1)
    rib = .5+.5*np.tanh(4*np.sin(u*24)); rim = np.exp(-((d-1.12)/.13)**2)*(np.abs(u) < 1.02); al = im[..., 3:]
    c = np.array([.16, .165, .17])+np.array([.36, .36, .35])*(rib*(1-P.smooth(.6, .85, d)))[..., None]; k = m[..., None]*al*.96; out = im.copy(); out[..., :3] = im[..., :3]*(1-k)+c*k
    g = (rim*.40*np.where(v > 0, 1, .45))[..., None]*al; out[..., :3] = out[..., :3]*(1-g)+np.array([.93, .93, .90])*g; return out


def moon():
    terrain('moon', (18, 11), -4.5, craters=20, seed=8, flat=[(-1.2, 0, 2.2), (2.1, -1.4, 1.2)], hills=.45, amp=.08)
    with at((-1.35, .2, 0), (0, 0, 42)):
        lm(); a, b = Vector((-.17, -.98, 1.45)), Vector((-.17, -1.62, .25))
        with one():
            for s in (0, .34): cyl(a+Vector((s, 0, 0)), b+Vector((s, 0, 0)), .028, 'white', seg=8)
            for i in range(8): p = a.lerp(b, i/7); cyl(p, p+Vector((.34, 0, 0)), .022, 'white', seg=8)
        box((0, -1.0, 1.43), (.5, .3, .04), 'silver')
    im, _ = render(ground_shot(8.8, 1.30, 7), ground_mask=GMASK()); im = bootprint(im, 640, 252, 62, -10); im = bootprint(im, 742, 224, 38, -14); return moonsky(im, 26, 28, (795, 60, 30))


def rover_car(col='white'):
    """Pressurised car, length 2, at the origin, driving along +x."""
    for x in (-.72, 0, .72):
        for y in (-.48, .48): cyl((x, y-.10, .25), (x, y+.10, .25), .25, 'dark', seg=28); cyl((x, y-.115, .25), (x, y+.115, .25), .12, 'steel', seg=20)
    box((0, 0, .42), (1.9, .74, .16), 'steel', bevel=.03); box((.18, 0, .86), (1.35, .8, .70), col, bevel=.14); box((.72, -.05, 1.0), (.36, .72, .32), 'black', bevel=.08); box((-.72, 0, .62), (.42, .66, .26), 'gold')
    cyl((-.6, .2, .7), (-.6, .2, 1.45), .02, 'silver', seg=8); sphere((-.6, .2, 1.47), .05, 'red', 10)
    for y in (-.28, .20): box((.95, y, .52), (.05, .14, .1), 'glow:1,.95,.75,4')


def dome_hab(c, r, material='white', band='grey'):
    x, y, z = c; lathe([(r, 0), (r*.99, r*.16)], band, Matrix.Translation(c)); dome((x, y, z+r*.15), r*.985, material)
    with one():
        for a in range(0, 180, 45): p, q = ang(a); tube([(x+r*.99*math.cos(b)*p, y+r*.99*math.cos(b)*q, z+r*.15+r*.99*math.sin(b)) for b in np.linspace(0, math.pi, 24)], r*.014, 'grey', 6)
    for a in (-42, -14, 14, 42):
        c1, s1 = ang(a-90); c2, s2 = ang(20); p = Vector((c1*c2, s1*c2, s2)); q = Vector((x, y, z+r*.15))+p*r*.985; cyl(q-p*.05, q+p*.03, r*.105, 'glow:1,.75,.36,2.2', seg=20)


def base():
    terrain('moon', (18, 11), -4.5, craters=16, seed=12, flat=[(-1.2, 0, 3.2), (3, -.8, 1.4)], hills=.6, amp=.07)
    for x, y, r in ((-2.75, .25, 1.02), (-.75, .55, 1.32), (1.15, .2, .92)): dome_hab((x, y, -.02), r); lathe([(r*1.45, -.05), (r*1.18, .16*r), (r, .30*r)], 'moon', Matrix.Translation((x, y, 0)), cap=False, smooth=180)
    cyl((-2.1, .3, .34), (-1.6, .4, .34), .24, 'white'); cyl((.3, .45, .34), (.6, .35, .34), .24, 'white')
    with at((3.05, -.85, 0), (0, 0, -22), .92): rover_car()
    cyl((-.75, .55, 1.45), (-.75, .55, 2.2), .025, 'silver', seg=8); sphere((-.75, .55, 2.22), .06, 'glow:1,.1,.05,5', 12)
    im, _ = render(ground_shot(9.4, 1.05, 7), ground_mask=GMASK()); return moonsky(im, 30, 29, (800, 46, 24))


def farside():
    terrain('moon', (20, 13), -4.5, craters=14, seed=15, amp=.06, hills=1.15, flat=[(0, .3, 2.6)])
    with at((-.35, .3, 0)):
        legs(6, .55, .95, 1.05, .16, 0, 'silver', .045, False); lathe([(.72, .92), (.72, 1.04)], 'steel'); cyl((0, 0, 1.0), (0, 0, 1.45), .24, 'white'); box((0, .1, 1.42), (.55, .5, .4), 'grey', bevel=.04); dish((0, .05, 1.35), (.95, -1.05, 2.35), 1.55, 'white', .20)
    for x, y in ((-3.35, 1.8), (2.9, 1.5)):
        with at((x, y, .05), (0, 0, 0), .42): cyl((0, 0, 0), (0, 0, 1.4), .16, 'steel'); dish((0, 0, 1.35), (.95, -1.05, 2.35), 1.3, 'white', .2)
    box((1.55, -.4, .22), (.6, .4, .4), 'gold', bevel=.03)
    im, _ = render(ground_shot(8.8, 1.42, 6), ground_mask=GMASK()); return moonsky(im, 75, 30)


def ice():
    terrain('moon', (18, 11), -4.5, craters=12, seed=18, amp=.06, hills=1.0, flat=[(1.6, 0, 2.6)], big=[(-1.75, -.2, 1.25)]); lathe([(.95, 0), (0, .01)], 'rgb:.55,.80,.95,.25', Matrix.Translation((-1.75, -.2, -.30)), cap=False)
    with at((-1.75, -.1, 0)):
        for sx in (-1, 1):
            for sy in (-1, 1): cyl((sx*1.0, sy*.75, -.05), (sx*.16, sy*.14, 2.65), .05, 'yellow', seg=10)
        for z, k in ((.55, .82), (1.15, .63), (1.8, .41)):
            w, d = k+.03, k*.75+.03; q = [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
            for i in range(4): cyl(q[i], q[(i+1) % 4], .032, 'yellow', seg=8)
        box((0, 0, 2.68), (.5, .45, .22), 'dark', bevel=.03); cyl((0, 0, 2.6), (0, 0, -.25), .075, 'silver'); box((0, 0, 1.75), (.34, .34, .42), 'orange', bevel=.03); tube([(.21*math.cos(a), .21*math.sin(a), -.25+a*.045) for a in np.linspace(0, 6.283*4, 90)], .045, 'steel', 6)
    for x in (.95, 2.15, 3.35):
        sphere((x, .5, .95), .60, 'white'); torus((x, .5, .95), .605, .025, 'steel')
        for a in range(4): c, s = ang(45+90*a); cyl((x+.45*c, .5+.45*s, .75), (x+.52*c, .5+.52*s, 0), .04, 'steel', seg=8)
    tube([(-.8, -.15, .2), (.2, -.3, .16), (.95, -.25, .2), (.95, .15, .45)], .055, 'steel'); tube([(.95, .5, 1.6), (2.15, .5, 1.72), (3.35, .5, 1.6)], .04, 'steel'); box((2.1, -.65, .22), (.8, .4, .4), 'white', bevel=.05); box((1.95, -.87, .26), (.22, .03, .14), 'glow:.4,1,.6,2')
    im, _ = render(ground_shot(8.8, 1.35, 7, power=2.6), ground_mask=GMASK()); return moonsky(glow(im, 270, 270, 50, (.45, .8, 1), .5, 1.6, 1.4, .5), 34, 31)


def lunarmine():
    terrain('moon', (22, 15), -4.5, craters=14, seed=22, amp=.06, hills=.5, flat=[(-2, 0, 3.6)])
    with at((-1.6, -.1, 0), (0, 0, 14)):  # bucket wheel excavator
        for y in (-.55, .55):
            box((.1, y, .24), (1.9, .34, .46), 'dark', bevel=.18)
            for x in (-.5, .1, .7): cyl((x, y-.19, .24), (x, y+.19, .24), .15, 'steel', seg=16)
        box((.1, 0, .62), (1.2, 1.0, .28), 'yellow', bevel=.04); box((.25, .1, 1.15), (.95, .75, .75), 'yellow', bevel=.06); box((-.15, -.24, 1.32), (.30, .34, .34), 'black', bevel=.03)
        truss((-.1, 0, .95), (-1.75, 0, 1.0), .26, 6, .035, 'orange'); cyl((.3, 0, 1.5), (.35, 0, 2.3), .05, 'steel'); cyl((.35, 0, 2.3), (-1.55, 0, 1.12), .022, 'steel', seg=8); truss((.6, 0, 1.2), (2.2, 0, 1.55), .22, 6, .03, 'orange'); cyl((.35, 0, 2.3), (2.0, 0, 1.6), .022, 'steel', seg=8)
        with at((-1.95, 0, .85), (90, 0, 0)):
            torus((0, 0, 0), .60, .07, 'steel'); cyl((0, 0, -.1), (0, 0, .1), .16, 'dark')
            for i in range(10): c, s = ang(36*i); box((.72*c, .72*s, 0), (.24, .20, .34), 'silver', (0, 0, 36*i)); cyl((0, 0, 0), (.6*c, .6*s, 0), .025, 'steel', seg=6)
    a, b = Vector((.6, 5.2, .35)), Vector((4.6, 4.4, 1.95)); truss(a, b, .22, 22, .035, 'silver')
    for t in (.15, .35, .55, .75, .95): p = a.lerp(b, t); cyl(p, (p.x, p.y, 0), .05, 'steel', seg=8); cyl(p, (p.x+.35, p.y, 0), .03, 'steel', seg=8)
    sh = ground_shot(9.6, 1.25, 6); im, _ = render(sh, ground_mask=GMASK()); p = sh.project(b+Vector((.55, 0, .45))); q = sh.project(b+Vector((-.8, 0, -.10)))
    return moonsky(glow(beam(im, p, q, 4, 1, (.55, .85, 1), .9, .1, 3), *p, 16, (.7, .9, 1), 1), 32, 32)


def city(rng, c, R, n, hmax, sky=('white', 'cream', 'grey', 'steel')):
    pts = []
    for _ in range(n*30):
        if len(pts) >= n: break
        a, r = rng.uniform(0, 6.283), R*rng.uniform(0, .80)**.7; x, y = r*math.cos(a), r*math.sin(a); w = rng.uniform(.16, .30)
        if abs(x*.9+y*.35) < .10 or any(abs(x-p[0]) < (w+p[2])*.56 and abs(y-p[1]) < (w+p[2])*.56 for p in pts): continue
        pts.append((x, y, w)); h = min(hmax*rng.uniform(.35, 1)*(1.15-.7*r/R), math.sqrt(max(R*R*.90-x*x-y*y, .02))*.86); box((c[0]+x, c[1]+y, c[2]+h/2), (w, w, h), rng.choice(sky))
        with one():
            for i in range(max(int(h/.13), 1)):
                for q in (-.28, 0, .28):
                    if rng.uniform() < .72: box((c[0]+x+q*w, c[1]+y-w/2-.004, c[2]+.08+i*.13), (w*.17, .012, .055), 'glow:1,.74,.36,2.6')


def glass_dome(c, R, ribs=8, rings=3, th=.02):
    with one():
        for i in range(ribs//2): p, q = ang(360*i/ribs); tube([(c[0]+R*math.cos(b)*p, c[1]+R*math.cos(b)*q, c[2]+R*math.sin(b)) for b in np.linspace(0, math.pi, 40)], th, 'silver', 6)
        for k in range(1, rings+1): e = math.pi/2*k/(rings+1); torus((c[0], c[1], c[2]+R*math.sin(e)), R*math.cos(e), th*.8, 'silver', seg=64, seg2=6)
    lathe([(R*1.05, -.05), (R*1.05, .10), (R*.98, .14)], 'grey', Matrix.Translation(c)); lathe([(R, 0), (0, .01)], 'mid', Matrix.Translation(c), cap=False)


def glass2d(im, sh, c, R, tint=(.62, .85, .95)):
    """Glass: a pale film that brightens to the edge, and a highlight from above."""
    x, y = sh.project(c); r = sh.project((c[0]+R, c[1], c[2]))[0]-x; X, Y = grid(im); q = np.hypot(X-x, Y-y)/r; m = np.clip((1-q)*r, 0, 1)*(Y < y+r*.04)
    im = add(im, ((.06+.42*np.clip(q, 0, 1)**6)*m)[..., None]*np.array(tint)); h = np.exp(-(((X-x)/(r*.42))**2+((Y-(y-r*.84))/(r*.055))**2)*1.4)*m*.75; return add(im, h[..., None]*np.ones(3))


def lunarcity():
    terrain('moon', (20, 13), -4.5, craters=16, seed=27, amp=.06, hills=.45, flat=[(-.4, .6, 3.6)]); c, R = (-.55, .7, .02), 2.45; city(np.random.default_rng(6), c, R, 46, 2.0); glass_dome(c, R); y = c[1]-R*.98
    box((c[0], y, .28), (.75, .5, .5), 'white', bevel=.08); box((c[0], y-.26, .24), (.34, .03, .34), 'glow:.55,.85,1,2')
    with at((2.9, -.6, 0), (0, 0, 160), .62): rover_car()
    for i in range(12): p, q = ang(200+i*13); sphere((c[0]+R*1.25*p, c[1]+R*1.25*q, .10), .045, 'glow:1,.8,.45,4', 10)
    sh = ground_shot(9.3, 1.18, 9, power=2.4); im, _ = render(sh, ground_mask=GMASK()); return moonsky(glass2d(im, sh, c, R), 30, 33, (770, 66, 40))


# ------------------------------------------------------------------ Mars
def msky(im):
    """Thin dusty light over the horizon."""
    X, Y = grid(im); a = np.exp(-((Y-205)/46)**2)*.22*(Y < 260)*edge_fade(W, H, .16, .1)
    return over(im, np.concatenate([np.array([.86, .50, .32])*a[..., None], a[..., None]], -1))


def mprobe():
    terrain('mars', (18, 11), -4.5, craters=9, seed=31, amp=.09, hills=.7, flat=[(0, 0, 2.2)]); rng = np.random.default_rng(3)
    for _ in range(16): rock((rng.uniform(-4.5, 4.5), rng.uniform(-1.6, 2.5), .02), rng.uniform(.05, .17), 'mars', int(rng.integers(99)), (1.3, 1, .8), .4, 0, 2)
    with at((-.1, 0, 0), (0, 0, -20), 1.25):
        for x in (-1.0, 0, 1.0):
            for y in (-.68, .68): cyl((x, y-.14, .30), (x, y+.14, .30), .30, 'dark', seg=32); cyl((x, y-.15, .30), (x, y+.15, .30), .20, 'silver', seg=24); cyl((x, y-.16, .30), (x, y+.16, .30), .07, 'dark', seg=12)
        for y in (-.50, .50):
            with one(): tube([(1.0, y, .32), (.72, y, .72), (.2, y, .80), (-.42, y, .52)], .045, 'steel'); tube([(0, y, .32), (-.42, y, .52), (-1.0, y, .32)], .045, 'steel')
        box((0, 0, .92), (1.75, .95, .34), 'white', bevel=.05); box((0, -.485, .92), (1.2, .02, .20), 'gold'); box((-1.05, 0, 1.05), (.42, .52, .44), 'dark', (0, 24, 0), bevel=.03); panel((-.18, .1, 1.13), 1.2, .85, (4, 3))
        cyl((.68, -.22, 1.08), (.68, -.22, 1.92), .055, 'white'); box((.68, -.22, 2.0), (.26, .44, .22), 'white', bevel=.04)
        for q in (-.11, .11): cyl((.80, -.22+q, 2.0), (.84, -.22+q, 2.0), .06, 'black', seg=16)
        dish((-.45, .3, 1.35), (-1.2, -.2, 2.4), .30, 'white', .12, feed=False); cyl((-.45, .3, 1.08), (-.45, .3, 1.38), .04, 'steel'); tube([(.9, -.3, .85), (1.35, -.45, 1.15), (1.72, -.55, .6)], .045, 'silver'); box((1.74, -.56, .52), (.2, .2, .2), 'steel')
    im, _ = render(ground_shot(8.6, 1.18, 9), ground_mask=GMASK()); return msky(im)


def mars():
    terrain('mars', (18, 11), -4.5, craters=8, seed=35, amp=.08, hills=.55, flat=[(-1.2, 0, 2), (1.9, -.6, 1.2)])
    with at((-1.15, .3, 0), (0, 0, 20)):
        legs(4, .62, 1.0, 1.25, .24, 45, 'steel', .07); lathe([(.62, .45), (.72, .55), (.72, 1.9), (.66, 2.25), (.50, 2.62), (.27, 2.86), (0, 2.96)], 'white'); lathe([(.725, .98), (.725, 1.14)], 'red'); lathe([(.725, .55), (.725, .80)], 'dark')
        nozzle((0, 0, .5), (0, 0, 0), .36, .34, 'dark'); box((-.28, -.70, 1.45), (.34, .10, .5), 'mid', bevel=.03); box((-.28, -.76, 1.45), (.22, .02, .38), 'glow:1,.78,.42,1.4')
        for x in (.12, .40): cyl((x, -.6, 2.05), (x, -.72, 2.05), .085, 'black', seg=20)
        with one():
            for x in (-.42, -.14): cyl((x, -.78, 1.2), (x, -.95, .05), .022, 'silver', seg=8)
            for i in range(7): z = .15+i*.16; y = -.95+(z-.05)/1.15*.17; cyl((-.42, y, z), (-.14, y, z), .018, 'silver', seg=8)
    person((1.15, -.7, 0), 1.35, 28, 1, stripe='red'); person((2.25, -.9, 0), 1.35, -24, 0, stripe='blue')
    im, _ = render(ground_shot(9.1, 1.38, 5), ground_mask=GMASK()); return msky(im)


def marsbase():
    terrain('mars', (18, 11), -4.5, craters=8, seed=38, amp=.07, hills=.8, flat=[(0, 0, 4.4)]); rng = np.random.default_rng(5)
    for x, r in ((-3.35, .80), (-1.85, .98), (-.15, 1.12)): dome_hab((x, .4, -.02), r, 'rgb:.72,.52,.40,.7', 'mid'); lathe([(r*1.35, -.04), (r*1.1, .13*r), (r*.98, .22*r)], 'mars', Matrix.Translation((x, .4, 0)), cap=False, smooth=180)
    for a, b in ((-2.75, -2.6), (-1.1, -1.0), (.95, 1.15)): cyl((a, .3, .3), (b, .3, .3), .2, 'grey')
    with at((2.45, .15, 0)):  # greenhouse
        L = 1.35; R = .82; box((0, 0, .06), (2*L+.1, 2*R+.1, .16), 'grey')
        with one():
            for i in range(7): x = -L+2*L*i/6; tube([(x, R*math.cos(b), .12+R*math.sin(b)) for b in np.linspace(0, math.pi, 20)], .028, 'silver', 6)
            for b in (30, 60, 90, 120, 150): c, s = ang(b); cyl((-L, R*c, .12+R*s), (L, R*c, .12+R*s), .02, 'silver', seg=6)
        for y in (-.5, -.1, .3):
            box((0, y, .19), (2.5, .22, .12), 'mid')
            with one():
                for i in range(15): sphere((-1.2+i*.17, y, .32+rng.uniform(0, .10)), rng.uniform(.10, .15), 'rgb:.10,.42,.07,.8', 10)
        cyl((-L, 0, .72), (L, 0, .72), .035, 'glow:.95,.65,1,4', seg=8)
    cyl((-1.85, .4, 1.05), (-1.85, .4, 1.85), .025, 'silver', seg=8); sphere((-1.85, .4, 1.87), .06, 'glow:1,.1,.05,5', 12)
    sh = ground_shot(9.4, .98, 9); im, _ = render(sh, ground_mask=GMASK()); X, Y = grid(im); x0, y0 = sh.project((1.1, .15, .12)); x1, y1 = sh.project((3.8, .15, .97)); m = (X > x0) & (X < x1) & (Y > y1) & (Y < y0); t = (Y-y1)/(y0-y1)
    return msky(add(im, (m*(.10+.45*np.exp(-((t-.08)/.07)**2)))[..., None]*np.array([.75, .95, 1])))


def marscity():
    terrain('mars', (20, 13), -4.5, craters=6, seed=41, amp=.06, hills=0, flat=[(0, 0, 9)]); rng = np.random.default_rng(8); nx, nz = 240, 60; X = np.linspace(-6.2, 6.2, nx); V = []   # layered cliff
    but = sum(np.sin(X*k+rng.uniform(0, 6))*a for k, a in ((1.7, .5), (3.9, .28), (8.3, .13), (17, .05)))
    prof = 2.3+.5*np.round(np.sin(X*.8+1)+.6*np.sin(X*1.9+.5))*.5+.05*np.sin(X*9); cut = np.abs(np.sin(X*1.3+.8*np.sin(X*.7)))**.5
    for j in range(nz):
        z = 2.95*j/(nz-1); q = z/2.95; step = .55*np.floor(z/.52)*.52+.10*np.sin(z*31)+.05*np.sin(z*67)
        V += [(X[i], 2.6+.45*but[i]*(1-.5*q)+1.1*(1-cut[i])+step*.75, min(z, prof[i])-.05) for i in range(nx)]
    I = np.arange(nx*nz).reshape(nz, nx); mesh(V, np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), 'mars', None, 50, nocrease=True, ground=True)
    D = [((-2.75, .5, .02), 1.25, 20), ((-.25, .2, .02), 1.62, 30), ((2.35, .5, .02), 1.32, 20), ((3.95, .9, .02), .78, 8), ((-4.15, 1.1, .02), .70, 7)]
    for c, R, n in D: city(rng, c, R, n, R*.95, ('cream', 'white', 'copper', 'grey')); glass_dome(c, R, 8, 2, .018)
    sh = ground_shot(9.6, 1.30, 8, power=2.6); im, _ = render(sh, ground_mask=edge_fade(W, H, .14, .22)*.62)
    for c, R, n in D: im = glass2d(im, sh, c, R, (.75, .85, .88))
    return msky(im)


# ------------------------------------------------------------------ belt
def prospect():
    rock((1.55, 0, 0), 1.18, 'rock', 5, (1.62, 1.1, 1.0), .5, 16)
    with at((-2.35, -.5, .15), (8, -6, 28)):
        box((0, 0, 0), (.72, .62, .72), 'gold', bevel=.04); wings(.36, 1.15, .62, (4, 2), 0, tilt=55, boom=.18); dish((0, -.1, .36), (-.4, -.8, 1.4), .42, 'white', .15); cyl((.2, -.2, -.36), (.3, -.25, -.62), .11, 'dark'); cyl((.36, -.2, -.1), (1.0, -.4, -.35), .025, 'silver', seg=8)
    im, _ = render(shot(el=8)); return over(beam(im, (290, 178), (548, 182), 2, 58, (.55, 1, .7), .5, .16, 2, under=True), starry(46, 34, .9))


def dust_plume(im, x, y, r, seed=1, col=(.92, .84, .72), lo=2.2, hi=4.1, n=60):
    rng = np.random.default_rng(seed); X, Y = grid(im); A = np.zeros(X.shape)
    for _ in range(n): a = rng.uniform(lo, hi); d = r*rng.uniform(.1, 1)**.8; s = r*(.05+.13*d/r)*rng.uniform(.6, 1.3); A = np.maximum(A, np.exp(-((X-x-d*math.cos(a))**2+(Y-y-d*math.sin(a)*.9)**2)/s**2)*(1-.75*d/r))
    A = np.clip(A*(1+1.3*P.fbm(np.stack([X/22, Y/22, 0*X], -1), 5, 460)), 0, 1)*.85; s = np.clip(.75+np.gradient(ndi.gaussian_filter(A, 2))[0]*9, .5, 1.25)
    return over(np.concatenate([np.clip(np.array(col)*s[..., None], 0, 1)*A[..., None], A[..., None]], -1), im)


def defence():
    rock((2.35, 0, 0), 1.45, 'rock', 9, (1.2, 1.1, 1.0), .45, 14); rng = np.random.default_rng(12)
    for _ in range(18): a = rng.uniform(0, 6.283); q = rng.uniform(.6, 1.75); rock((.35+q*math.cos(a)*.8, -.4, .05+q*math.sin(a)), rng.uniform(.05, .15), 'rock', int(rng.integers(99)), (1.3, 1, .9), .5, 0, 2)
    with at((-1.75, -.3, .02), (0, 90, 0)):
        lathe([(0, 1.42), (.35, 1.36), (.62, 1.15), (.72, .85), (.72, -.7), (.60, -.9)], 'grey'); lathe([(0, 1.43), (.36, 1.37), (.63, 1.16)], 'dark'); lathe([(.725, .25), (.725, .45)], 'red'); lathe([(.725, -.35), (.725, -.28)], 'dark')
        for a in range(4): c, s = ang(45+90*a); nozzle((.36*c, .36*s, -.88), (.42*c, .42*s, -2), .25, .42, 'steel', 'glow:1,.6,.25,4')
        for s in (-1, 1): box((s*.98, 0, -.35), (.5, .05, .75), 'white', bevel=.01)
    sh = shot(el=6); im, _ = render(sh); im = dust_plume(im, 500, 164, 190, 3, lo=1.75, hi=4.55, n=70)
    for z in (.36, -.36): x, y = sh.project((-3.0, -.3, z)); im = beam(im, (x, y), (x-140, y), 12, 4, (1, .62, .28), .85, 0, 8, under=True)
    return over(glow(glow(im, 478, 164, 48, (1, .70, .32), .95, 1.3), 478, 164, 17, (1, 1, .92), 1), starry(36, 35))


def beltmine():
    rock((-.55, .2, -.15), 1.35, 'metalrock', 14, (1.35, 1.1, .92), .5, 12)
    with at((-1.0, -.1, 1.05)):
        box((0, 0, .28), (1.35, .8, .5), 'white', bevel=.08); box((-.42, -.42, .34), (.3, .04, .18), 'black', bevel=.01); lathe([(.24, 0), (.24, .22)], 'yellow', aim((0, 0, .5), (0, 0, 2))); nozzle((.66, 0, .28), (2, 0, .28), .24, .34); box((0, -.41, .10), (1.2, .02, .08), 'orange')
        for x in (-.75, -.25, .3, .8): e = (x*1.75, -1.05, -.05); f = (x*1.45, -1.22, -.85); cyl((x*.8, -.35, .15), e, .075, 'yellow'); sphere(e, .11, 'dark', 16); cyl(e, f, .075, 'yellow', .03)
    for i, (x, z) in enumerate(((1.75, -.12), (2.72, .12), (3.69, .36))):
        with at((x, -.3, z), (0, -14, 0)): box((0, 0, 0), (.72, .55, .42), 'steel', bevel=.04); rock((0, 0, .20), .28, 'metalrock', 20+i, (1.15, .8, .7), .5, 0, 3); box((0, -.29, 0), (.5, .02, .10), 'orange'); nozzle((-.36, 0, 0), (-1, 0, 0), .10, .14, 'dark', 'glow:.45,.8,1,5')
    return space(shot(el=8), None, 44, 36)


def ceres():
    terrain('ceres', (20, 13), -4.5, craters=26, seed=45, amp=.08, hills=.55, flat=[(-1.6, 0, 1.8)], big=[(2.35, 1.2, 1.35)])
    with at((-1.75, .1, 0), (0, 0, 30)):
        legs(4, .7, .95, 1.45, .26, 45, 'silver', .06); lathe([(.80, .62), (.9, .72), (.9, 1.2), (.8, 1.3)], 'gold', seg=12, smooth=0); lathe([(.72, 1.3), (.86, 1.5), (.86, 1.9), (.55, 2.35), (.25, 2.45)], 'white'); lathe([(.865, 1.62), (.865, 1.74)], 'red'); nozzle((0, 0, .7), (0, 0, 0), .34, .4, 'dark')
        for a in (-105, -75): c, s = ang(a); cyl((.6*c, .6*s, 2.08), (.74*c, .74*s, 2.12), .10, 'glow:1,.8,.45,1.5', seg=16)
        dish((.1, .1, 2.45), (.9, -.7, 3.4), .28, 'white', .15)
    with one():
        for x, y, r in ((2.35, 1.2, .62), (1.55, .85, .16), (3.2, 1.35, .2), (2.9, .75, .12)): rock((x, y, -.40), r, 'rgb:.95,.97,1,.7', 3, (1.5, 1, .75), .35, 0, 4, nocrease=True)
    person((.35, -.7, 0), 1.05, 30, 0, stripe='orange')
    sh = ground_shot(8.8, 1.25, 10, power=2.6); im, _ = render(sh, ground_mask=GMASK()); p = sh.project((2.35, 1.2, .05)); im = glow(glow(im, *p, 74, (.80, .92, 1), .60, 1.4, 1.4, .55), *p, 26, (1, 1, 1), .75, 2, 1.6, .5)
    return over(im, over(glow(blank(W, H), 742, 58, 26, (1, .92, .75), .9, 1.2), starry(50, 37, .95)))


# ------------------------------------------------------------------ outer planets
def grandtour():
    with at((-1.55, 0, .05)):
        dish((0, 0, 0), (-.75, -1.05, .55), 1.18, 'white', .20); lathe([(.46, 0), (.46, .36)], 'gold', aim((.02, .03, -.02), (.75, 1.05, -.55)), seg=10, smooth=0)
        truss((.2, .2, -.1), (3.0, .1, -1.05), .13, 14, .02, 'silver', True); cyl((-.2, .3, .1), (-2.5, .1, 1.15), .03, 'silver')
        for i in range(3): cyl((-1.55-.34*i, .185-.03*i, .73+.155*i), (-1.80-.34*i, .16-.03*i, .845+.155*i), .13, 'dark', seg=16)
        cyl((.1, .3, .3), (1.5, .1, .95), .035, 'silver'); box((1.62, .05, 1.0), (.36, .3, .3), 'gold', (0, -20, 0), bevel=.02); cyl((1.62, -.1, 1.0), (1.72, -.42, 1.02), .09, 'dark')
        for x in (-1.0, .55): cyl((0, .3, -.3), (x, .2, -1.76), .016, 'silver', seg=8)
    im, _ = render(shot(el=0)); return over(im, over(P.saturn_rings(blank(W, H), 706, 150, 66, 17, 14)*.95, starry(50, 38, .9)))


def pulse():
    M = lambda x: aim((x, 0, 0), (x+1, 0, 0))
    with at((.45, 0, 0), (0, 0, 20)):
        lathe([(0, 0), (1.42, .02), (1.50, .10), (1.42, .20), (.3, .28)], 'copper', M(-1.75))
        for x in (-1.2, -.95): torus((x, 0, 0), .85, .15, 'dark', (0, 90, 0))
        for i in range(6): c, s = ang(60*i+17); cyl((-.8, .72*c, .72*s), (.15, .72*c, .72*s), .085, 'silver'); cyl((-.45, .72*c, .72*s), (.2, .72*c, .72*s), .13, 'steel')
        lathe([(.95, 0), (.98, .1), (.98, 1.3), (.8, 1.5)], 'white', M(.15)); lathe([(.985, .9), (.985, 1.08)], 'red', M(.15)); lathe([(.72, 0), (.72, .7), (.55, 1.15), (.28, 1.5), (0, 1.62)], 'white', M(1.6))
        for i in range(7): c, s = ang(30*i-155); p = Vector((1.95, .72*c, .72*s)); cyl(p, p+Vector((0, .03*c, .03*s)), .07, 'glow:1,.8,.45,2.4', seg=12)
        for s in (-1, 1): box((.8, 0, s*1.22), (.8, .06, .55), 'mid')
    im, _ = render(shot(9.4, (-.35, 0, 0), el=8)); b = burst(starry(40, 39, .9), 200, 176, 74, 3, (1, .62, .25), (1, 1, .92), 20)
    for x, r, a in ((112, 28, .8), (56, 18, .6), (18, 11, .45)): b = glow(glow(b, x, 178, r, (1, .55, .22), a, 1.3), x, 178, r*.3, (1, .95, .8), a)
    X, Y = grid(b); q = np.hypot((X-200)/98, (Y-176)/112); return over(im, add(b, (np.exp(-((q-1)/.05)**2)*.35*P.smooth(195, 260, X))[..., None]*np.array([1, .75, .5])))


def star():
    n, m = 40, 24; S = lambda u, v: (u*3.3, .55*(u*u+v*v*.6), v*1.42); L = lambda: np.linspace(-1, 1, 20)
    with at((.2, 0, .1), (0, 0, 30)):
        with at((0, 0, 0), (-12, 14, 0)):
            mesh([S(i/n*2-1, j/m*2-1) for j in range(m+1) for i in range(n+1)], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], 'rgb:.86,.66,.36,.25', smooth=180)
            with one():
                for s in (-1, 1): tube([S(u, s) for u in L()], .03, 'silver', 6); tube([S(s, v) for v in L()], .03, 'silver', 6); tube([S(u, s*u) for u in L()], .022, 'steel', 6)
                for k in (-.5, 0, .5): tube([S(k, v) for v in L()], .014, 'steel', 6)
            with one():
                for x in (-1, 1):
                    for z in (-1, 1): cyl((0, -1.7, 0), S(x, z), .010, 'silver', seg=6)
            sphere((0, -1.72, 0), .13, 'white', 24); cyl((0, -1.72, 0), (0, -2.05, 0), .07, 'gold', seg=16)
    im, _ = render(shot(12.4, (.5, 0, .02), el=0)); return over(im, star4(starry(95, 40, 1.0), 836, 60, 60, (.85, .93, 1), 1))


ALL = ('orbit recon weather crew docking asat survey station factory netsat cleaner shield monitor nav bombard laser telecom warning broadcast solar '
       'telescope depot yard capture sunshade habitat lprobe moon base farside ice lunarmine lunarcity mprobe mars marsbase marscity prospect defence '
       'beltmine ceres grandtour pulse star').split()


def draw(key):
    reset(); return finish(globals()[key]())
