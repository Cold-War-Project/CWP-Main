"""Sky, places, rockets, halls, pad and the pictures of the late century."""
from kit import *
import planets as P
from scenes import ang, legs, burst


# ------------------------------------------------------------------ sky (drawn at texture size, 2960 x 824)
EC, ER = (-330, 215), 462           # centre and radius of the Earth, screen pixels
RINGS = [math.hypot(x-EC[0], 150-EC[1]) for x in (235, 335, 455)]


def sky():
    Wt, Ht = 2960, 824; X, Y = np.meshgrid(np.arange(Wt)+.5, np.arange(Ht)+.5); u = X/Wt; v = Y/Ht
    k = np.clip(1-u, 0, 1)[..., None]
    c = np.array([.012, .018, .028])*(1-k**1.3)+np.array([.030, .058, .098])*k**1.3
    Q = np.stack([X/620, Y/620, 0*X+.3], -1); w = P.fbm(Q*1.3, 5, 500); d = (v-.30-.42*(1-u)+.10*w)/.25     # milky band falling to the left
    n = P.fbm(Q*2.6+w[..., None]*.8, 7, 510); fil = P.fbm(Q*3.4+9+w[..., None], 7, 520, ridge=True)
    m = np.exp(-d*d)*np.clip(.55+1.1*n, 0, 1.4)*(1-.75*P.smooth(.25, .62, fil)*np.exp(-(d/.55)**2)); fall = np.clip(1.12-u*.95, .1, 1)
    c = c+(m*fall)[..., None]*np.array([.066, .080, .104])+(np.exp(-(d/.5)**2)*np.clip(n+.25, 0, 1)*fall)[..., None]*np.array([.046, .034, .030])
    img = np.concatenate([c, np.ones_like(X)[..., None]], -1); rng = np.random.default_rng(11)
    for i in range(5200):   # stars: denser in the band and to the left, faint where flags and lamps lie
        x, y = rng.uniform(0, Wt), rng.uniform(0, Ht); a, b = int(y), int(x)
        if rng.uniform() > (.16+.84*(1-x/Wt)**1.3)*(.35+.9*min(m[a, b], 1)): continue
        mag = rng.uniform(.0, 1)**5*.62+.09
        if rng.uniform() < .006 and (y < 60 or y > 760): mag = .9
        r = .75+mag*.9; col = np.array([(1, .90, .78), (.78, .88, 1), (.95, .97, 1)][rng.integers(3)]); x0, x1, y0, y1 = max(b-5, 0), min(b+6, Wt), max(a-5, 0), min(a+6, Ht)
        yy, xx = np.mgrid[y0:y1, x0:x1]+.5; g = mag*np.exp(-((xx-x)**2+(yy-y)**2)/r**2/1.3); img[y0:y1, x0:x1, :3] = 1-(1-img[y0:y1, x0:x1, :3])*(1-g[..., None]*col)
    cx, cy, R = EC[0]*2, EC[1]*2, ER*2; D = np.hypot(X-cx, Y-cy)
    img = P.globe(img, 'earth', cx, cy, R, lat0=22, lon0=-62, roll=-27, light=(-.10, .80, -.12), clouds=.75, bump=.7)
    top = np.clip((cy-Y)/R*1.2+.55, .22, 1)      # wide soft air light
    img = add(img, (np.exp(-np.maximum(D-R, 0)/95)*.17*top*(D > R))[..., None]*np.array([.25, .55, 1]))
    for i, q in enumerate(RINGS):
        th = np.arctan2(Y-cy, X-cx); t = np.abs(D-q*2); a = np.exp(-(t/1.15)**2)*(.40, .34, .46)[i]+np.exp(-(t/7)**2)*.05
        a = a*np.clip(1.05-.55*np.abs(Y-300)/420, .3, 1)
        if i == 1: a = a*(.35+.65*(np.sin(th*q*2/9) > -.2))     # dashed, so that the three rings differ
        img = add(img, a[..., None]*np.array([.62, .84, 1]))
    img[..., :3] += (rng.uniform(size=X.shape)-rng.uniform(size=X.shape))[..., None]/255*.8    # dither against banding
    return (np.clip(img, 0, 1)*255+.5).astype(np.uint8)


# ------------------------------------------------------------------ places, 110 x 110
S = 220


def disc(kind, r, lat, lon, **k): return P.globe(blank(S, S), kind, S, S, r*4, lat, lon, **k)


def arc(i, a0=.75, w=2.4, cx=(235, 335, 455)):
    """Piece of the sky's ring number i, in the place picture's own pixels."""
    L = blank(S, S); X, Y = grid(L); x0, y0 = cx[i]-55, 150-55; D = np.hypot(X/4+x0-EC[0], Y/4+y0-EC[1])-RINGS[i]; e = np.clip(1.25-np.abs(Y/440-.5)*2.4, 0, 1)
    a = np.exp(-(D*4/w)**2)*a0*e+np.exp(-(D/2.6)**2)*.20*e; return add(L, a[..., None]*np.array([.62, .86, 1]))


def sq(width, target=(0, 0, 0), az=0, el=10, **k): return camera(S, S, target, width, az, el, **k)


def place_low():
    b = arc(0, .95, 3.2)
    with at((0, 0, 0), (0, -58, 0)):       # crewed ship climbing along the arc
        with at((-.1, 0, 0), (-38, 0, 0)):
            M = aim((1.75, 0, 0), (-1, 0, 0)); lathe([(.16, 0), (.20, .16), (.74, 1.05), (.70, 1.15)], 'silver', M); lathe([(.70, 1.15), (.70, 2.5)], 'white', M); lathe([(.705, 1.5), (.705, 1.62)], 'red', M); nozzle((-.75, 0, 0), (-3, 0, 0), .42, .55, 'steel')
            for s in (-1, 1): panel((-.1, s*1.62, 0), .80, 1.45, (3, 5), (0, 0, 0)); cyl((-.1, s*.6, 0), (-.1, s*.95, 0), .05, 'steel')
    im, _ = render(sq(7.0, el=6)); return star4(over(im, b), 278, 104, 52, (1, .97, .9), .85)


def place_medium():
    b = blank(S, S); f = blank(S, S); X, Y = grid(b); b = arc(1, .5, 2.2)
    for roll in (34, -34):
        r = math.radians(roll); u = (X-220)*math.cos(r)-(Y-220)*math.sin(r); v = -(X-220)*math.sin(r)-(Y-220)*math.cos(r); q = np.hypot(u/196, v/50); g = np.hypot(u/196**2, v/50**2)/np.maximum(q, .01)
        d = (q-1)/np.maximum(g, 1e-6); a = (np.exp(-(d/1.7)**2)*.80+np.exp(-(d/9)**2)*.14)*np.clip(1.35-np.abs(u)/196*.75, 0, 1); L = add(blank(S, S), a[..., None]*np.array([.62, .86, 1])); b = over(L*(v > 0)[..., None], b); f = over(L*(v <= 0)[..., None], f)
    with at((0, 0, .05), (8, 0, 24)):       # navigation satellite where the rings cross
        box((0, 0, 0), (1.0, .85, 1.15), 'gold', bevel=.05); box((0, 0, -.66), (1.15, 1.0, .16), 'white', bevel=.03)
        for x in (-.33, 0, .33):
            for y in (-.3, .3): cyl((x, y, -.74), (x, y, -1.12), .10, 'silver', .07, seg=16)
        for s in (-1, 1): panel((s*1.62, 0, .05), 1.75, .92, (5, 3), (62, 0, 0)); cyl((s*.5, 0, .05), (s*.76, 0, .05), .05, 'steel')
    m, _ = render(sq(7.4, el=6)); return over(m, over(f, b))


def place_geo():
    b = arc(2, 1.0, 3.6)
    with at((0, 0, .1), (0, 0, 0)):
        cyl((0, 0, -.85), (0, 0, .62), .80, 'blue')
        with one():
            for i in range(20): c, s = ang(18*i); cyl((.802*c, .802*s, -.83), (.802*c, .802*s, .60), .014, 'silver', seg=6)
            for z in (-.85, -.36, .13, .62): torus((0, 0, z), .805, .022, 'silver')
        lathe([(.80, .62), (.4, .72), (.16, .74), (.14, 1.0)], 'steel'); dish((0, 0, .98), (-1.1, -.75, .62), .66, 'white', .2)
    im, _ = render(sq(6.2, el=14)); b = beam(b, (196, 150), (40, 172), 4, 30, (.65, .88, 1), .50, .0, 3); return star4(over(im, b), 268, 150, 36, (1, 1, 1), .7)


def place_lagrange():
    b = blank(S, S); X, Y = grid(b); sq_ = .60; x = (X-220)/128; y = (Y-226)/128/sq_
    # potential of two bodies in the rotating frame, drawn as a well in perspective
    m = .26; a = (-.62-0, 0); c = (.98, 0); 
    def pot(x, y): return -(1-m)/np.hypot(x-a[0], y)-m/np.hypot(x-c[0], y)-.5*((x-(a[0]*(1-m)+c[0]*m))**2+y*y)/1.6**3
    f = pot(x, y); xs = np.linspace(a[0]+.2, c[0]-.2, 4000); L1 = xs[pot(xs, 0).argmax()]; f0 = pot(np.array([L1]), 0.)[0]; gy, gx = np.gradient(f); g = np.hypot(gx, gy)+1e-9
    e = np.clip(1.35-np.hypot((X-220)/220, (Y-220)/200)**2*1.35, 0, 1); A = 0*X
    for k, l in enumerate(np.concatenate([f0-np.array([.0, .16, .36, .62, .98, 1.5, 2.3, 3.6, 6]), f0+np.array([.10, .19, .27])])):
        d = np.abs(f-l)/g; w = 2.3 if k == 0 else 1.5; A = np.maximum(A, np.exp(-(d/w)**2)*(1 if k == 0 else .62))
    b = add(b, (A*e)[..., None]*np.array([.55, .82, 1]))
    b = over(P.globe(blank(S, S), 'earth', 220+a[0]*128, 226, 25, 25, 10, clouds=.5), b); b = over(P.globe(blank(S, S), 'moon', 220+c[0]*128, 226, 13), b)
    x0 = 220+L1*128; b = glow(b, x0, 226, 60, (.45, .75, 1), .55, 1.3); return star4(b, x0, 226, 82, (1, .98, .92), 1)


FRONT = (0, .70, .71)
def place_moon(): return disc('moon', 48, 0, -4, light=FRONT, edge=.55)
def place_mars(): return disc('mars', 41, 4, -58, light=FRONT, edge=.45)


def place_belt():
    rng = np.random.default_rng(6)
    for i, (x, z, r, sx) in enumerate([(-.55, .25, 1.18, 1.35), (1.55, -.62, .72, 1.2), (1.35, 1.35, .46, 1.3), (-1.95, -1.15, .52, 1.3), (-2.2, 1.6, .30, 1.2), (.1, -1.75, .34, 1.3), (2.75, .55, .26, 1.2), (.35, 2.15, .20, 1.2), (-2.95, .1, .20, 1.3), (2.6, -1.95, .24, 1.2), (-.95, -2.3, .15, 1.2), (2.3, 2.35, .13, 1)]):
        rock((x, rng.uniform(-.5, .5), z), r, ('rock', 'metalrock')[i % 3 == 1], 30+i, (sx, 1, .95), .5, 9, 4)
    im, _ = render(sq(7.2, el=6, power=4)); b = stars(blank(S, S), 60, 8, .8); X, Y = grid(b); return over(im, b*np.clip(1.6-np.hypot(X-220, Y-220)/150, 0, 1)[..., None])


def place_outer():
    b = P.globe(blank(S, S), 'jupiter', 352, 96, 46, 5, 10); return P.saturn_rings(b, 192, 236, 76, 19, 16)


# ------------------------------------------------------------------ rockets, 80 x 260
def fins(n, r, z0, z1, out, a0=0, mt='white', sweep=.4):
    for i in range(n):
        c, s = ang(a0+360/n*i); q = [(r*.9, z0), (r+out, z0-.0), (r+out, z0+(z1-z0)*sweep), (r*.9, z1)]; t = .03
        V = [(c*x-s*d, s*x+c*d, z) for d in (-t, t) for x, z in q]; mesh(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mt, smooth=0)


def bell(x, y, z, r, L, mt='steel'): nozzle((x, y, z+L), (x, y, z-9), r, L, mt)


def quarters(r, z0, z1, mt='dark', a0=0, n=2):
    """Painted roll pattern: quarter panels a hair above the skin."""
    for i in range(n): lathe([(r+.004, z0), (r+.004, z1)], mt, Matrix.Rotation(math.radians(a0+360/n*i), 4, 'Z'), arc=90, cap=False)


def band(r, z0, z1, mt): lathe([(r+.006, z0), (r+.006, z1)], mt, cap=False)


def r_satellite():
    bell(0, 0, 0, .40, .62); lathe([(.62, .5), (.62, 5.0)], 'white'); quarters(.62, .55, 1.9, 'dark', -90); quarters(.62, 3.6, 4.95, 'dark', 0); band(.62, 2.65, 2.78, 'red'); fins(4, .62, .5, 1.9, .55, 0, 'grey')
    truss((0, 0, 5.0), (0, 0, 5.5), .80, 2, .04, 'silver'); lathe([(.62, 5.5), (.62, 7.7)], 'silver'); band(.62, 5.9, 6.0, 'dark'); band(.62, 7.2, 7.3, 'dark'); lathe([(.62, 7.7), (.42, 8.05), (.42, 8.7), (.50, 8.85)], 'grey')
    lathe([(.50, 8.85), (.52, 8.95), (.52, 9.9), (.44, 10.5), (.24, 11.05), (0, 11.3)], 'white'); band(.52, 9.1, 9.2, 'red'); cyl((.60, -.15, .9), (.60, -.15, 4.7), .05, 'white', seg=12)


def r_crew():
    for x, y in ((-.55, -.3), (.55, -.3), (-.55, .4), (.55, .4), (0, -.1)): bell(x, y, 0, .30, .62)
    lathe([(.98, .55), (.98, 4.9)], 'white'); quarters(.98, .7, 1.7, 'dark', -90); quarters(.98, 3.9, 4.8, 'dark', 0); fins(4, .98, .55, 1.6, .42, 45, 'white', .3); band(.98, 2.0, 2.06, 'grey'); band(.98, 3.5, 3.56, 'grey'); band(.98, 4.9, 5.2, 'dark')
    lathe([(.98, 5.2), (.98, 7.6)], 'white'); quarters(.98, 6.9, 7.55, 'dark', -45); band(.98, 5.9, 5.96, 'grey'); lathe([(.98, 7.6), (.70, 8.1)], 'dark'); lathe([(.70, 8.1), (.70, 9.5)], 'white'); band(.70, 8.75, 8.88, 'red'); lathe([(.70, 9.5), (.50, 10.0)], 'grey')
    lathe([(.50, 10.0), (.50, 10.6)], 'silver'); lathe([(.52, 10.6), (.14, 11.35)], 'white'); truss((0, 0, 11.3), (0, 0, 12.0), .20, 3, .025, 'red'); lathe([(.09, 12.0), (.09, 12.62), (0, 12.85)], 'red'); lathe([(.16, 11.95), (.09, 12.05)], 'white')
    box((0, -.985, 6.4), (.46, .02, .28), 'red'); cyl((-.93, -.35, .8), (-.93, -.35, 4.7), .05, 'white', seg=12)


def r_heavy():
    for x in (-.32, .32): bell(x, 0, .05, .30, .60)
    lathe([(.78, .6), (.78, 7.7)], 'orange')
    for z in (1.6, 2.6, 3.6, 4.6, 5.6, 6.6): band(.78, z, z+.05, 'copper')
    band(.78, 7.1, 7.7, 'mid')
    for s in (-1, 1):
        x = s*1.28; bell(x, 0, 0, .34, .5); M = Matrix.Translation((x, 0, 0)); lathe([(.50, .42), (.50, 6.3), (.40, 6.75), (.18, 7.25), (0, 7.4)], 'white', M); lathe([(.506, .42), (.506, .72)], 'dark', M, cap=False)
        for z in (2.2, 4.2): lathe([(.506, z), (.506, z+.07)], 'dark', M, cap=False)
        lathe([(.506, 5.6), (.506, 5.95)], 'red', M, cap=False)
        for z in (1.1, 5.9): cyl((s*.75, 0, z), (s*.9, 0, z), .08, 'steel')
    lathe([(.78, 7.7), (1.22, 8.35)], 'grey'); lathe([(1.22, 8.35), (1.24, 8.45), (1.24, 10.9), (1.12, 11.65), (.80, 12.35), (.36, 12.8), (0, 12.92)], 'white'); band(1.24, 8.7, 8.82, 'blue'); cyl((0, -1.245, 8.85), (0, -1.245, 11.0), .018, 'grey', seg=6); box((0, -1.25, 9.85), (.62, .02, .40), 'blue')


def r_arms():
    lathe([(1.0, 0), (1.0, .35), (.92, .45)], 'mid'); bell(0, 0, .25, .55, .5, 'dark'); lathe([(.88, .7), (.88, 5.4)], 'olive'); lathe([(.88, 5.4), (.88, 5.62)], 'black'); lathe([(.88, 5.62), (.88, 8.3)], 'olive'); lathe([(.88, 8.3), (.72, 8.75)], 'dark'); lathe([(.72, 8.75), (.72, 9.6)], 'dark'); band(.72, 9.0, 9.14, 'red')
    lathe([(.72, 9.6), (.70, 9.9), (.52, 10.75), (.28, 11.45), (.12, 11.72), (0, 11.78)], 'black'); lathe([(.24, 11.52), (.125, 11.735), (0, 11.79)], 'red')
    for i in range(4):
        c, s = ang(90*i)
        with one():
            with at((c*1.12, s*1.12, 1.35), (0, 0, 90*i)):
                for k in (-.24, -.08, .08, .24): box((0, 0, k), (.52, .10, .035), 'steel')
                for k in (-.24, -.08, .08, .24): box((k, 0, 0), (.035, .10, .52), 'steel')
    for z in (2.4, 4.0, 6.9): band(.88, z, z+.05, 'dark')
    cyl((.62, -.66, .8), (.62, -.66, 8.1), .06, 'dark', seg=12); box((-.05, -.885, 4.7), (.30, .02, .30), 'red')


def r_nuclear():
    bell(0, 0, 0, .72, 1.05, 'dark'); lathe([(.30, .95), (.42, 1.1), (.42, 1.75), (.30, 1.9)], 'steel'); lathe([(.60, 1.9), (.72, 2.05), (.60, 2.2)], 'dark'); lathe([(.44, 1.32), (.44, 1.42)], 'glow:1,.42,.12,2.5')
    truss((0, 0, 2.2), (0, 0, 10.2), .44, 15, .035, 'silver')
    for s in (-1, 1):
        with one(): box((s*1.05, .0, 3.65), (1.30, .04, 2.3), 'mid'); [cyl((s*.44, -.03, 2.62+.26*i), (s*1.68, -.03, 2.62+.26*i), .035, 'copper', seg=8) for i in range(9)]
        cyl((s*.2, 0, 3.0), (s*.45, 0, 3.0), .05, 'steel'); cyl((s*.2, 0, 4.3), (s*.45, 0, 4.3), .05, 'steel')
    for z in (5.75, 7.35, 8.95):
        for s in (-1, 1): sphere((s*.82, 0, z), .74, 'white'); torus((s*.82, 0, z), .745, .03, 'gold')
    lathe([(.45, 10.2), (.62, 10.35), (.62, 11.6), (.42, 12.05), (.2, 12.3)], 'white'); band(.62, 10.75, 10.88, 'red'); lathe([(.2, 12.3), (.16, 12.5)], 'steel'); 
    for x in (-.28, 0, .28): sphere((x, -.60, 11.3), .075, 'glow:1,.8,.45,2', 14)
    dish((.62, -.2, 10.45), (1.8, -.6, 11.3), .34, 'white', .18)


def r_industry():
    for x in (-.6, 0, .6): bell(x, 0, 0, .27, .5)
    lathe([(1.12, .42), (1.12, 3.5)], 'grey'); band(1.12, .6, .75, 'yellow'); band(1.12, 2.9, 3.05, 'yellow'); quarters(1.12, 1.3, 2.4, 'dark', -90); lathe([(1.12, 3.5), (1.12, 3.85)], 'dark'); lathe([(1.12, 3.85), (1.34, 4.3), (1.34, 4.5)], 'mid')
    for i in range(4): c, s = ang(45+90*i); cyl((1.0*c, 1.0*s, 1.6), (1.62*c, 1.62*s, .08), .07, 'steel'); lathe([(.20, 0), (.16, .08)], 'steel', Matrix.Translation((1.62*c, 1.62*s, 0)))
    # fairing: rear half and nose closed, front open
    pr = [(1.34, 4.5), (1.34, 10.2), (1.18, 11.1), (.82, 11.95), (.36, 12.5), (0, 12.66)]
    lathe(pr, 'white', Matrix.Rotation(math.radians(-38), 4, 'Z'), arc=256, cap=False); lathe([(a*.96, z*1.0) for a, z in pr][::-1], 'mid', Matrix.Rotation(math.radians(-38), 4, 'Z'), arc=256, cap=False)
    lathe([(1.3, 4.5), (0, 4.52)], 'mid', cap=False); truss((0, .1, 4.5), (0, .1, 11.4), .62, 9, .045, 'silver')
    box((0, 0, 5.35), (1.45, .9, 1.0), 'gold', bevel=.04); box((0, 0, 8.25), (1.35, .8, .7), 'white', bevel=.05); box((0, -.41, 8.25), (.7, .02, .34), 'black')
    for s in (-1, 1):       # folded crane arms
        cyl((s*.35, -.5, 8.75), (s*.78, -.55, 10.5), .085, 'yellow'); sphere((s*.78, -.55, 10.5), .14, 'dark', 18); cyl((s*.78, -.55, 10.5), (s*.42, -.7, 9.3), .07, 'yellow'); cyl((s*.42, -.7, 9.3), (s*.30, -.7, 9.12), .10, 'dark', .04)
        panel((s*.72, -.45, 6.95), .55, 1.35, (2, 5), (90, 0, 0))
    cyl((0, -.62, 6.35), (0, -.62, 7.4), .22, 'orange')


def rocket(name):
    globals()['r_'+name](); sh = camera(80*2, 260*2, (0, 0, 6.5), 4, 0, 0, ortho=True, sun=(.80, .60), power=3.2, rim=1.4, fill=.6, amb=.9)
    im, ps = render(sh, outer=4.4, strong=3.0, weak=2.2, round_=.85); a = np.clip(ps['S']*.95+ps['O']*.60+ps['E']*.42, 0, 1)*.92; body = ps['al']*.055
    c = np.array([.66, .87, 1.0]); t = a+body*(1-a); return finish(im), finish(np.concatenate([c*t[..., None], t[..., None]], -1))


# ------------------------------------------------------------------ halls, 112 x 408 (25 px = 1 unit)
def hall_model(lamp):
    F = .9
    box((0, 3, F-.1), (7, 10, .2), 'mid'); box((0, 7.2, 11), (7, .2, 24), 'dark')
    for i in range(-6, 7): box((i*.46, 7.05, 11), (.07, .12, 24), 'mid')
    for z in (4.6, 8.4, 12.2, 16.0): box((0, 6.9, z), (6.4, .25, .22), 'steel')
    for a, b in ((F, 4.6), (4.6, 8.4), (8.4, 12.2), (12.2, 16), (16, 19.8)):
        for s in (-1, 1): cyl((s*-2.6, 6.85, a), (s*2.6, 6.85, b), .05, 'mid', seg=8)
    for s in (-1, 1):
        box((s*3.0, 3, 11), (.2, 10, 24), 'dark')
        for y in (-.2, 2.6, 5.6): truss((s*2.42, y, F), (s*2.42, y, 20.1), .36, 27, .045, 'steel')
        for z in (3.9, 7.0, 10.1, 13.2):   # work platforms
            box((s*2.18, 2.3, z), (.82, 4.6, .10), 'steel'); box((s*1.785, 2.3, z), (.05, 4.6, .16), 'yellow')
            with one():
                for y in (0, 1.1, 2.2, 3.3, 4.5): cyl((s*1.80, y, z), (s*1.80, y, z+.55), .022, 'yellow', seg=6)
                for q in (.28, .55): cyl((s*1.80, 0, z+q), (s*1.80, 4.5, z+q), .02, 'yellow', seg=6)
            cyl((s*2.55, 0, z-1.0), (s*1.9, 0, z-.05), .035, 'steel', seg=8); box((s*2.12, .0, z-.16), (.34, .10, .07), lamp)
    for y in (2.4, 4.6): truss((-2.9, y, 16.4), (2.9, y, 16.4), .42, 9, .05, 'steel')
    # travelling crane and lamps under the roof
    box((0, 2.0, 15.05), (5.2, .5, .38), 'yellow'); box((0, 1.75, 15.05), (5.2, .02, .08), 'dark'); box((.0, 1.9, 14.72), (.7, .7, .26), 'dark'); cyl((0, 1.9, 14.6), (0, 1.9, 14.05), .025, 'silver', seg=6); lathe([(.10, .0), (.13, .12), (.05, .25)], 'yellow', Matrix.Translation((0, 1.9, 13.85)))
    for x in (-1.25, 1.25): cyl((x, 3.6, 16.2), (x, 3.6, 15.0), .02, 'steel', seg=6); lathe([(.36, 0), (.12, .28)], 'mid', Matrix.Translation((x, 3.6, 14.75)), cap=False); lathe([(.33, .02), (0, .021)], lamp, Matrix.Translation((x, 3.6, 14.74)), cap=False)
    lathe([(1.25, F), (1.25, F+.14), (1.02, F+.14)], 'steel', Matrix.Translation((0, 1.5, 0))); lathe([(1.02, F+.03), (0, F+.03)], 'black', Matrix.Translation((0, 1.5, 0)), cap=False)
    for i in range(-9, 10): mesh([(i*.3, -.55, F+.012), (i*.3+.15, -.55, F+.012), (i*.3+.27, -.35, F+.012), (i*.3+.12, -.35, F+.012)], [(0, 1, 2, 3)], 'yellow', smooth=0, nocrease=True)


LIGHTS = dict(cold=((.40, .58, .80), .10, '.30,.42,.60,.25', .55), lit=((1, .90, .72), 1.3, '1,.92,.74,7', .55), amber=((1, .60, .16), .85, '1,.62,.18,6', .32), red=((1, .13, .08), .80, '1,.12,.07,6', .26))


def hall(mode):
    col, pw, lamp, amb = LIGHTS[mode]; hall_model('glow:'+lamp); Wp, Hp = 224, 816
    sh = camera(Wp, Hp, (0, 0, 8.16), 4.48, 0, 0, fov=11.2, power=0, rim=0, fill=0, amb=amb*(.42 if mode == 'cold' else .22), exposure=1.0); s = bpy.context.scene
    def area(p, size, e, tgt):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); o.location = p; o.rotation_euler = (Vector(p)-Vector(tgt)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
    for x in (-1.25, 1.25): area((x, 3.2, 14.6), .6, 700*pw, (x*.4, 2.6, 0))
    area((0, -5, 15.5), 3, 1500*pw, (0, 3, 6)); 
    if mode == 'cold':
        l = bpy.data.lights.new('m', 'AREA'); l.energy = 260; l.size = 2; l.color = (.45, .66, 1); o = bpy.data.objects.new('m', l); o.location = (0, 1, 15.8); s.collection.objects.link(o)
    im, _ = render(sh, outer_a=0, bloom=.5, line=ICE*.75 if mode == 'cold' else ICE*(.4+.6*np.array(col)), weak_a=.32, strong=2.6, weak=1.9, depth_t=.03)
    bg = np.zeros_like(im); bg[..., 3] = 1; im = over(im, bg)
    if mode != 'cold':
        for x in (-1.25, 1.25): p = sh.project((x, 3.6, 14.7)); im = beam(im, p, (p[0]*.75+224*.25, 1500), 16, 150, col, .17, 0, 40)
    X, Y = grid(im); v = 1-.42*np.clip(np.abs(X/448-.5)*2, 0, 1)**3; im[..., :3] *= (v*(1 if mode == 'cold' else (.78+.22*np.clip(1.2-Y/1632, 0, 1))))[..., None]; return finish(im)


def pad():
    Wp, Hp = 252, 816; G = 3.6; X0 = .84
    # deck and its front
    box((0, 4, G-.15), (14, 9, .3), 'grey'); box((0, -.45, 1.6), (14, .2, 3.6), 'mid')
    for z in (.7, 1.9, 3.0): box((0, -.56, z), (14, .03, .03), 'dark')
    box((X0, .8, G+.02), (2.5, 2.0, .06), 'dark'); lathe([(1.25, 0), (1.25, .18), (.95, .18)], 'steel', Matrix.Translation((X0, 1, G))); lathe([(.95, .08), (0, .09)], 'black', Matrix.Translation((X0, 1, G)), cap=False)
    mesh([(X0-.95, -.57, 2.9), (X0+.95, -.57, 2.9), (X0+.70, -.57, 2.35), (X0-.70, -.57, 2.35)], [(0, 3, 2, 1)], 'black', smooth=0)
    for i in range(-10, 11): mesh([(i*.3, -.555, G-.16), (i*.3+.15, -.555, G-.16), (i*.3+.24, -.555, G-.02), (i*.3+.09, -.555, G-.02)], [(0, 1, 2, 3)], 'yellow', smooth=0)
    # service tower with arms
    x = -.98; truss((x, 1.6, G), (x, 1.6, 14.6), .62, 15, .055, 'red')
    for i in range(6): z = G+1.7*i+.6; box((x, 1.6, z), (.86, .86, .07), 'steel'); box((x-.28, 1.12, z+.42), (.10, .05, .07), 'glow:1,.80,.45,5')
    for z in (8.4, 11.2, 13.4): truss((x+.3, 1.6, z), (X0-.55, 1.6, z), .22, 6, .03, 'steel'); cyl((x+.3, 1.6, z+.9), (X0-.8, 1.6, z+.12), .02, 'steel', seg=6)
    box((x, 1.6, 14.75), (.9, .9, .18), 'steel'); cyl((x, 1.6, 14.8), (x, 1.6, 15.9), .035, 'silver', seg=8); sphere((x, 1.6, 15.95), .08, 'glow:1,.10,.06,7', 14)
    for q in (-2.25, 2.25): box((q, -.1, G+.22), (.42, .3, .34), 'dark', bevel=.03); box((q, .06, G+.42), (.34, .2, .05), 'glow:1,.95,.82,9')
    sh = camera(Wp, Hp, (0, 0, 8.16), 5.04, 0, 0, fov=12.6, power=0, rim=0, fill=0, amb=.20); s = bpy.context.scene
    def spot(p, t, e, c=(1, .95, .84), a=34):
        l = bpy.data.lights.new('s', 'SPOT'); l.energy = e; l.spot_size = math.radians(a); l.spot_blend = .6; l.color = c; l.shadow_soft_size = .2; o = bpy.data.objects.new('s', l); o.location = p; o.rotation_euler = (Vector(p)-Vector(t)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
    spot((-3.0, -3, 15.8), (0, 1.5, 7), 5200, a=60); spot((3.0, -3, 15.8), (0, 1.5, 7), 5200, a=60); spot((0, -7, 16), (0, 0, 3.4), 3600, a=30); spot((0, 5, 15.5), (0, 2, 4), 1600, (.6, .78, 1), 50)
    im, _ = render(sh, outer=3.4, strong=2.6, weak=1.9, weak_a=.35, outer_a=.55)
    b = np.zeros_like(im); X, Y = grid(b); v = (Y/1632)[..., None]; b[..., :3] = np.array([.012, .020, .036])*(1-v)+np.array([.055, .095, .15])*np.clip(v*1.35, 0, 1)**1.6; b[..., 3] = 1; b = over(b, blank(Wp, Hp)); st = stars(blank(Wp, Hp), 46, 5, .6)*np.clip(1.1-Y/1100, 0, 1)[..., None]; b = over(st, b)
    for q, t in ((-2.25, 300), (2.25, 250)):
        p = sh.project((q, .06, G+.45)); b = beam(b, p, (t+(60 if q < 0 else -60), 90), 9, 95, (.80, .90, 1), .34, 0, 34)
    im = over(im, b); m = np.clip((Y-1272)/60, 0, 1)[..., None]; im[..., :3] = im[..., :3]*(1-.50*m); return finish(im)


# ------------------------------------------------------------------ late century: laid over the place pictures
def town(domes, glass=None, lamps=(), col='white', width=110/8.8, seed=3):
    """Little buildings, 8.8 pixels a unit, standing on the globe of the place picture."""
    from scenes import city
    for x, y, r in domes:
        lathe([(r, 0), (r, r*.18)], 'grey', Matrix.Translation((x, y, 0))); dome((x, y, r*.18), r, col)
        for a in (-38, 0, 38): c, s_ = ang(a-90); q = Vector((x+c*r*.93, y+s_*r*.93, r*.50)); sphere(q, r*.15, 'glow:1,.74,.36,3.5', 14)
    if glass:
        x, y, R = glass; rng = np.random.default_rng(seed)
        for i in range(17): a = rng.uniform(0, 6.3); d = R*.72*rng.uniform(0, 1)**.6; h = (R*.92-d*.75)*rng.uniform(.6, 1); w = R*.20; px, py = x+d*math.cos(a), y+d*math.sin(a); box((px, py, h/2), (w, w, h), ('white', 'cream', 'grey')[i % 3]); [box((px, py-w/2-.01, z), (w*.6, .02, .10), 'glow:1,.74,.36,3.5') for z in np.arange(.2, h-.1, .30)]
        with one():
            for k in range(4): c, s_ = ang(45*k); tube([(x+R*math.cos(b)*c, y+R*math.cos(b)*s_, R*math.sin(b)) for b in np.linspace(0, math.pi, 30)], .045, 'silver', 6)
            torus((x, y, R*.62), R*.785, .04, 'silver', seg=48, seg2=6)
        lathe([(R*1.05, -.05), (R*1.05, .15), (R*.95, .16)], 'grey', Matrix.Translation((x, y, 0)))
    for x, y in lamps: sphere((x, y, .05), .10, 'glow:1,.78,.42,6', 10)


def onto(tgt, el=24):
    """Camera whose picture lies on the place picture; tgt = point of the 110 box where the origin falls."""
    k = 8.8; sh = camera(S, S, (0, 0, 0), 110/k, 0, el, ortho=True); im, _ = render(sh, outer=3.6, strong=2.6, weak=2, bloom=.8)
    return ndi.shift(im, (round((tgt[1]-55)*4), round((tgt[0]-55)*4), 0), order=0)


def century_moonbase():
    town([(-1.35, .2, .72), (.05, -.15, .95), (1.45, .25, .62)], lamps=[(-2.6, -.4), (2.5, -.5), (.6, -1.6), (-1.0, -1.5), (3.3, .6)]); return onto((55, 90))


def century_mooncity():
    town([(-2.75, .1, .72), (2.8, .2, .80), (-1.9, 1.5, .5), (3.5, 1.5, .5)], (0, 0, 1.75), [(-3.8, -.6), (-2.2, -1.5), (-.9, -2.2), (.9, -2.2), (2.2, -1.5), (3.9, -.6), (-3.4, 1.4), (4.2, 1.2)]); return onto((55, 86))


def century_marsbase():
    town([(-1.6, .1, .80), (.05, -.1, 1.05), (1.7, .2, .72)], lamps=[(-2.8, -.5), (2.7, -.5), (.5, -1.7), (-1.0, -1.6)], col='rgb:.86,.70,.58,.6'); return onto((55, 80))


def cent(width, el=20, az=0, tgt=(0, 0, 0), **k): return camera(100, 100, tgt, width, az, el, **k)


def century_wheel():
    with at((0, 0, 0), (0, -16, 0)):
        torus((0, 0, 0), 2.1, .34, 'white', seg=72); torus((0, 0, .24), 2.0, .18, 'green'); cyl((0, 0, -.55), (0, 0, .6), .42, 'white'); lathe([(.43, .1), (.43, .25)], 'red')
        for i in range(4): c, s = ang(90*i+30); cyl((.3*c, .3*s, 0), (1.8*c, 1.8*s, 0), .11, 'silver')
    return finish(render(cent(5.6, 34), outer=4)[0])


def century_yard():
    r = .95
    for x in (-2.1, 0, 2.1):
        for s in (-r, r): cyl((x, -r, s), (x, r, s), .07, 'silver'); cyl((x, s, -r), (x, s, r), .07, 'silver')
    for y in (-r, r):
        for z in (-r, r): cyl((-2.1, y, z), (2.1, y, z), .07, 'silver')
    lathe([(0, 0), (.4, .5), (.5, 1.0), (.5, 2.6)], 'white', aim((-1.8, 0, 0), (3, 0, 0))); lathe([(.51, 1.5), (.51, 1.7)], 'red', aim((-1.8, 0, 0), (3, 0, 0))); nozzle((.8, 0, 0), (3, 0, 0), .42, .6)
    sh = cent(6.0, 18, 26); im, _ = render(sh, outer=4); p = sh.project((.5, -.5, .4)); return finish(star4(im, *p, 30, (.8, .92, 1), 1))


def century_panels():
    with at((0, 0, .1), (0, 0, 28)):
        for i in (-1.5, -.5, .5, 1.5):
            for j in (-1, 1): panel((i*1.15, j*.85, 0), 1.05, 1.35, (3, 4))
        cyl((-2.4, 0, 0), (2.4, 0, 0), .10, 'silver'); lathe([(.12, 0), (.42, .3)], 'white', aim((0, 0, -.1), (0, 0, -2)))
    im, _ = render(cent(6.2, 34), outer=4); return finish(beam(im, (100, 112), (104, 190), 12, 6, (.6, 1, .85), .65, .15, 3, under=True))


def century_tugs():
    P0 = [(-1.2, .95, 1), (1.0, .15, 1.15), (-.7, -1.05, .9)]
    for x, z, s in P0:
        with at((x, 0, z), (0, -14, 20), s): cyl((-.6, 0, 0), (.35, 0, 0), .34, 'white'); lathe([(.34, 0), (.14, .35)], 'orange', aim((.35, 0, 0), (2, 0, 0))); nozzle((-.6, 0, 0), (-2, 0, 0), .26, .34, 'steel'); [cyl((.45, 0, q*.2), (1.0, 0, q*.42), .05, 'yellow') for q in (-1, 1)]
    sh = cent(5.4, 8); im, _ = render(sh, outer=4)
    for x, z, s in P0: p = sh.project((x-.95*s, -.3, z-.22*s)); q = sh.project((x-2.0*s, -.6, z-.5*s)); im = beam(im, p, q, 6, 2, (.5, .8, 1), .95, 0, 5, under=True)
    return finish(im)


def haze(level):
    n = (0, 34, 100, 250)[level]; rng = np.random.default_rng(77); im = blank(S, S); import cairo
    srf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S*2, S*2); c = cairo.Context(srf); x0, y0 = 235-55, 95
    for i in range(n):
        y = rng.uniform(4, 106); a = math.asin((y+y0-EC[1])/RINGS[0]); d = rng.normal(0, 7+5*level); x = EC[0]+(RINGS[0]+d)*math.cos(a)-x0
        if not 2 < x < 108: continue
        e = min(1, min(y, 110-y)/16); s = rng.uniform(1.3, 3.2)*(1.0+.12*level); t = rng.uniform(0, 3.14); v = rng.uniform(.55, 1); w = rng.uniform(.25, .7)
        col = [(.93, .88, .78), (.75, .80, .84), (.95, .66, .36)][rng.choice(3, p=(.5, .35, .15))]; c.set_source_rgba(*[q*v for q in col], e*(.75+.25*v)); c.save(); c.translate(x*4, y*4); c.rotate(t); k = rng.integers(3)
        if k == 0: c.rectangle(-s*2, -s*w, s*4, s*2*w)
        elif k == 1: c.move_to(-s*1.6, s); c.line_to(s*1.7, s*.4); c.line_to(-s*.2, -s*1.3)
        else: c.arc(0, 0, s*.8, 0, 6.3)
        c.fill(); c.restore()
    a = np.frombuffer(srf.get_data(), np.uint8).reshape(S*2, S*2, 4)[..., [2, 1, 0, 3]]/255.; X, Y = grid(im); D = np.hypot(X/4+x0-EC[0], Y/4+y0-EC[1])-RINGS[0]
    f = np.exp(-(D/(9+4*level))**2)*(.05, .05, .13, .25)[level]*np.clip(1.25-np.abs(Y/440-.5)*2.4, 0, 1)*(1+.8*P.fbm(np.stack([X/40, Y/40, 0*X], -1), 4, 530)); f = np.clip(f, 0, 1)
    return finish(over(a, np.concatenate([np.array([.80, .66, .48])*f[..., None], f[..., None]], -1)))


ROCKETS = 'satellite crew heavy arms nuclear industry'.split()
PLACES = 'low medium geo lagrange moon mars belt outer'.split()


def draw(key):
    """key -> {file name: RGBA uint8}"""
    reset()
    if key == 'sky': return {'sky': sky()}
    if key == 'pad': return {'pad': pad()}
    a, b = key.split('_', 1)
    if a == 'rocket': f, l = rocket(b); return {key+'_full': f, key+'_line': l}
    if a == 'hall': return {key: hall(b)}
    if a == 'haze': return {key: haze(int(b))}
    r = globals()[key](); return {key: r if r.dtype == np.uint8 else finish(r)}


ALL = (['sky', 'pad']+['hall_'+k for k in LIGHTS]+['rocket_'+k for k in ROCKETS]+['place_'+k for k in PLACES]
       + ['century_'+k for k in 'moonbase mooncity marsbase wheel yard panels tugs'.split()]+['haze_1', 'haze_2', 'haze_3'])
