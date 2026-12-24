"""Painted globes in numpy: Earth (coast lines, relief and city places come from the mod's own map),
Moon and Mars (seas, craters, volcanoes placed by latitude and longitude), Jupiter, Saturn, Ceres."""
import os, re, glob
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
LIGHT = np.array([0, .80, .60])
_c = {}


# ---------------------------------------------------------------- noise
def _perm(seed):
    if ('p', seed) not in _c:
        r = np.random.default_rng(seed); _c['p', seed] = (r.permutation(256), r.normal(size=(256, 3)))
    return _c['p', seed]


def noise(P, seed=0):
    """Gradient noise at points (..., 3)."""
    p, g = _perm(seed); g = g/np.linalg.norm(g, axis=1, keepdims=True)
    i = np.floor(P).astype(int); f = P-i; u = f*f*f*(f*(f*6-15)+10); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = p[(p[(p[(i[..., 0]+dx) & 255]+i[..., 1]+dy) & 255]+i[..., 2]+dz) & 255]
                w = (u[..., 0] if dx else 1-u[..., 0])*(u[..., 1] if dy else 1-u[..., 1])*(u[..., 2] if dz else 1-u[..., 2])
                r = r+w*((f[..., 0]-dx)*g[h, 0]+(f[..., 1]-dy)*g[h, 1]+(f[..., 2]-dz)*g[h, 2])
    return r*1.6


def fbm(P, o=6, seed=0, gain=.5, lac=2.03, ridge=False):
    r = 0; a = 1; s = 0
    for k in range(o):
        n = noise(P*lac**k, seed+k); r = r+a*((1-2*np.abs(n)) if ridge else n); s += a; a *= gain
    return r/s


def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)


def ll(lat, lon):
    a, o = np.radians(lat), np.radians(lon); return np.array([np.cos(a)*np.sin(o), np.sin(a), np.cos(a)*np.cos(o)])


# ---------------------------------------------------------------- Earth data from the mod's map (Miller projection)
def earth_data():
    if 'earth' in _c: return _c['earth']
    M = os.path.join(ROOT, 'map_data')
    h = np.asarray(Image.open(os.path.join(M, 'heightmap.png')))[2::4, 2::4].astype(np.float32)
    land = ndi.gaussian_filter((h > 3500).astype(np.float32), .7); el = np.clip((h-4600)/20000, 0, 1)
    prov = np.asarray(Image.open(os.path.join(M, 'provinces.png')))[::2, ::2].astype(np.uint32)
    code = prov[..., 0] << 16 | prov[..., 1] << 8 | prov[..., 2]
    pts = []
    for f in sorted(glob.glob(os.path.join(M, 'state_regions', '*.txt'))):
        t = open(f, encoding='utf-8-sig').read()
        for b in re.split(r'\n(?=STATE_)', t):
            al = re.search(r'arable_land\s*=\s*(\d+)', b); w = int(al.group(1)) if al else 5
            for kind, q in (('city', 1.), ('port', .55), ('farm', .4), ('mine', .35), ('wood', .2)):
                m = re.search(kind+r'\s*=\s*"?x([0-9A-Fa-f]{6})', b)
                if m: pts.append((int(m.group(1), 16), w**.6*q))
    keys = np.array([p[0] for p in pts], np.uint32); u, inv = np.unique(code, return_inverse=True); inv = inv.reshape(code.shape)
    cnt = np.bincount(inv.ravel()); yy, xx = np.indices(code.shape)
    cy = np.bincount(inv.ravel(), yy.ravel())/cnt; cx = np.bincount(inv.ravel(), xx.ravel())/cnt
    L = np.zeros(code.shape, np.float32); rng = np.random.default_rng(4); road = []
    for (k, w) in pts:
        i = np.searchsorted(u, k)
        if i >= len(u) or u[i] != k: continue
        x, y = cx[i], cy[i]; road.append((x, y, w))
        for _ in range(int(3+w*3)):
            a = rng.exponential(2.5+w*.45); t = rng.uniform(0, 6.3); X, Y = int(x+a*np.cos(t)) % L.shape[1], int(np.clip(y+a*np.sin(t), 0, L.shape[0]-1))
            L[Y, X] += rng.uniform(.3, 1)*w*.075
        L[int(y), int(x) % L.shape[1]] += w*.5
    R = np.array(road)
    for i in range(len(R)):  # lights strung along roads to the two nearest hubs
        d = np.hypot(R[:, 0]-R[i, 0], R[:, 1]-R[i, 1]); d[d < 1] = 1e9
        for j in np.argsort(d)[:3]:
            if d[j] > 70: continue
            n = int(d[j]/2.2); t = rng.uniform(0, 1, n); X = (R[i, 0]+(R[j, 0]-R[i, 0])*t+rng.normal(0, .8, n)).astype(int) % L.shape[1]; Y = np.clip((R[i, 1]+(R[j, 1]-R[i, 1])*t+rng.normal(0, .8, n)).astype(int), 0, L.shape[0]-1)
            L[Y, X] += .12*rng.uniform(.2, 1, n)
    L *= (h[:L.shape[0], :L.shape[1]] > 3500)
    L = .75*L+.55*ndi.gaussian_filter(L, .9)+.42*ndi.gaussian_filter(L, 3)
    _c['earth'] = land, el, L
    return _c['earth']


def _sample(img, B):
    """Look the map up at body points."""
    lat = np.arcsin(np.clip(B[..., 1], -1, 1)); lon = np.arctan2(B[..., 0], B[..., 2]); H, W = img.shape; k = W/2/np.pi
    y = 1.25*np.log(np.tan(np.pi/4+.4*np.clip(lat, -1.45, 1.45)))
    Y = 514/2000*W*1.0-y*k; X = (lon*k+W/2+.6/2000*W) % W
    return ndi.map_coordinates(img, [np.clip(Y, 0, H-1), X], order=1, mode='grid-wrap')


# ---------------------------------------------------------------- crater fields
def craters(B, r_px, seed, n, rmin, rmax, extra=(), density=None):
    """Height and bright-ray fields for craters on the visible side. B body points (NaN outside)."""
    rng = np.random.default_rng(seed); H = np.zeros(B.shape[:2]); R = np.zeros(B.shape[:2]); FL = np.zeros(B.shape[:2])
    v = rng.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True)
    rad = rmin*(rng.uniform(0, 1, n)*(1-(rmin/rmax)**2)+(rmin/rmax)**2)**-.5
    age = rng.beta(1.3, 2.2, n)*.95+.12; L = [(v[i], rad[i], 0, age[i]) for i in range(n)]+[(ll(a, o), q, ray, dep) for a, o, q, ray, dep in extra]
    ok = np.isfinite(B[..., 0]); BB = np.where(ok[..., None], B, 0)
    # screen position of a body vector by nearest search on a coarse grid
    s = 8; C = BB[::s, ::s].reshape(-1, 3); hh, ww = BB[::s, ::s].shape[:2]
    for c, q, ray, dep in L:
        d = C @ c; k = d.argmax()
        if d[k] < np.cos(max(q*2, .05)): continue
        if density is not None and ray == 0 and density(c) < rng.uniform(): continue
        y, x = divmod(k, ww); m = int(r_px*(q*(2.2 if not ray else 14))+s*2)
        sl = (slice(max(y*s-m, 0), y*s+m), slice(max(x*s-m, 0), x*s+m)); P = BB[sl]
        ang = np.arccos(np.clip(P @ c, -1, 1)); t = ang/q; t = t*(1+.035*np.sin(3*c[0]*50+P @ (c[[1, 2, 0]]*5/q))*(q > .02))
        flat = q > .05
        bowl = np.where(t < 1, (np.clip(t, .72, 1)-1)*3.2 if flat else t**2-1, 0)
        H[sl] += dep*q*(bowl*.34+.15*np.exp(-(np.maximum(t-1, 0)/.42+np.maximum(1-t, 0)/.13)**1.5)+(.12*np.exp(-(t/.16)**2) if flat else 0))*(t < 2.2)
        FL[sl] += (t < .8)*.5*(q > .03)
        if ray:
            e1 = np.cross(c, [0, 1, .01]); e1 /= np.linalg.norm(e1); e2 = np.cross(c, e1); th = np.arctan2(P @ e2, P @ e1)
            f = .5+.5*np.sin(th*5+2.6*np.sin(th*2+q*60)+1.7*np.sin(th*3-q*200)); f = f**3+.7*(.5+.5*np.sin(th*11+3*np.sin(th*4+q*99)))**6; f = f*np.clip(.75+1.3*fbm(P*16, 4, 65), 0, 1.6)
            R[sl] += ray*np.exp(-t/4.2)*(.35+.9*f)*smooth(.8, 1.4, t)+ray*.5*np.exp(-(t/1.2)**4)
    return H, R, FL


MARIA = [  # lat, lon, half height, half width (degrees), depth
    (34, -16, 18, 22, 1), (28, 18, 12, 13, 1), (9, 31, 13, 16, 1), (17, 59, 8, 10, 1), (-5, 51, 13, 10, .85), (-15, 34, 8, 8, .85), (0, 24, 8, 12, .9), (2, 42, 8, 10, .85), (20, 27, 8, 10, .9),
    (18, -57, 26, 21, .9), (-2, -48, 16, 20, .8), (-20, -15, 13, 16, .85), (-24, -39, 9, 9, .95), (57, -8, 4, 30, .6), (13, 4, 7, 10, .7), (6, -30, 11, 18, .75), (52, -36, 6, 14, .7), (-9, -26, 12, 14, .8), (30, -42, 14, 14, .8), (3, -4, 6, 10, .5)]
RAYS = [(-43, -11, .050, .85, 1.5), (10, -20, .055, .55, 1.2), (8, -38, .024, .5, 1), (23, -47, .026, .8, 1), (-9, 61, .05, .25, 1), (51, -9, .055, 0, .7), (-58, -14, .10, 0, .9), (-14, -2, .075, 0, .8),
        (-9, -2, .06, 0, .9), (-11, 26, .05, .15, 1), (-32, -6, .06, 0, .7), (17, -29, .02, .2, 1), (46, 44, .05, 0, .8), (-18, -39, .055, 0, .9), (-51, -39, .08, 0, .9), (-66, 10, .08, 0, .8), (-41, 14, .06, 0, .8), (-30, 24, .05, 0, .8)]


def moon(B, r_px):
    Bn = np.nan_to_num(B); w = np.stack([fbm(Bn*2.2+7*k, 5, 40+10*k) for k in range(3)], -1)
    Q = Bn+w*.34; m = np.zeros(B.shape[:2])
    lat = np.degrees(np.arcsin(np.clip(Q[..., 1]/np.linalg.norm(Q, axis=-1).clip(.2), -1, 1))); lon = np.degrees(np.arctan2(Q[..., 0], Q[..., 2]))
    for a, o, ha, ho, dp in MARIA:
        t = np.hypot((lat-a)/ha, (lon-o)*np.cos(np.radians(a))/ho); m = np.maximum(m, dp*(1-smooth(.80, 1.12, t)))
    n = fbm(Bn*9, 6, 60); m = m*(.86+.35*n)
    def dens(c):
        a, o = np.degrees(np.arcsin(c[1])), np.degrees(np.arctan2(c[0], c[2]))
        return .10 if any(np.hypot((a-A)/ha, (o-O)*np.cos(np.radians(A))/ho) < .95 for A, O, ha, ho, d in MARIA) else 1
    H, R, FL = craters(B, r_px, 5, 5200, max(.006, 1.6/r_px), .085, RAYS, dens)
    h = H+.010*fbm(Bn*14, 5, 70)*(1-.7*np.clip(m, 0, 1))+.008*(1-np.clip(m, 0, 1))
    base = np.array([.86, .85, .82])*(1+.22*n[..., None]); sea = np.array([.25, .27, .30])*(1+.30*n[..., None])
    mm = np.clip(m, 0, 1)[..., None]
    col = base*(1-mm)+sea*mm; col = col*(1-.10*FL[..., None])
    col = col+(np.array([.93, .92, .89])-col)*np.clip(R*(.8+.5*n), 0, .85)[..., None]
    return col, h, 0


def mars(B, r_px):
    Bn = np.nan_to_num(B); n = fbm(Bn*3.1, 7, 80); n2 = fbm(Bn*10+3, 6, 90)
    w = np.stack([fbm(Bn*2.6+5*k, 5, 100+10*k) for k in range(3)], -1); Q = Bn+w*.20
    lat = np.degrees(np.arcsin(np.clip(Q[..., 1]/np.linalg.norm(Q, axis=-1).clip(.2), -1, 1))); lon = np.degrees(np.arctan2(Q[..., 0], Q[..., 2]))
    dark = np.zeros(B.shape[:2])
    # dark regions, longitudes east
    for a, o, ha, ho, dp in [(8, 69, 15, 8, 1), (-6, 20, 5, 20, .8), (-24, -28, 13, 26, .95), (-27, -84, 8, 12, .95), (-40, -120, 10, 30, .75), (-32, 100, 9, 35, .85), (-22, 45, 7, 25, .6), (45, -30, 13, 24, 1), (-5, -55, 5, 22, .6), (-55, -40, 8, 40, .6), (-38, -165, 9, 26, .8), (-14, -5, 5, 12, .9), (52, 60, 6, 40, .5), (-45, 30, 8, 30, .6), (3, -28, 6, 12, .55)]:
        d = (lon-o+180) % 360-180; t = np.hypot((lat-a)/ha, d*np.cos(np.radians(a))/ho); dark = np.maximum(dark, dp*(1-smooth(.6, 1.15, t)))
    dark = np.clip(dark*(1+1.1*n2)+1.1*np.clip(n-.10, 0, .5), 0, 1)
    H, R, FL = craters(B, r_px, 9, 900, max(.008, 1.8/r_px), .05)
    h = H*.7+.018*n+.008*n2
    latt = np.degrees(np.arcsin(np.clip(Bn[..., 1], -1, 1))); lont = np.degrees(np.arctan2(Bn[..., 0], Bn[..., 2]))
    # Valles Marineris: a branching cut
    c = -9+2.2*np.sin(np.radians((lont+90)*4))+9*fbm(Bn*7, 4, 120)
    wv = (1.9+1.6*np.exp(-((lont+72)/9)**2))*smooth(-98, -90, lont)*(1-smooth(-42, -30, lont))+1e-3
    v = np.exp(-(np.abs(latt-c)/wv)**2.2)*(wv > .3); h = h-.05*v
    v2 = np.exp(-(np.abs(latt-(c+5.5))/(wv*.45))**2)*smooth(-86, -78, lont)*(1-smooth(-64, -58, lont)); h = h-.03*v2
    vol = np.zeros_like(h)
    for a, o, q in [(18.6, -134, .085), (-8.5, -120.5, .055), (1, -113, .05), (11.5, -104.5, .055), (40, -110, .08)]:
        t = np.arccos(np.clip(Bn @ ll(a, o), -1, 1))/q
        h += 1.1*q*(np.clip(1-t, 0, 1)**.7*(t > .24)+.70*(t <= .24)); vol = np.maximum(vol, np.exp(-(t/1.1)**4))
    base = np.array([.76, .43, .26])*(1+.26*n+.12*n2)[..., None]; dk = np.array([.20, .13, .115])
    col = base*(1-dark[..., None]*.95)+dk*dark[..., None]*.95
    col = col*(1-.42*np.clip(v+v2*.7, 0, 1)[..., None])+np.array([.10, .05, .02])*vol[..., None]*.6
    hell = np.exp(-(np.arccos(np.clip(Bn @ ll(-42, 70), -1, 1))/.26)**4); col = col+(np.array([.86, .56, .36])-col)*.5*hell[..., None]
    cap = smooth(68.0, 71, latt+18*fbm(Bn*6, 5, 130)); caps = smooth(80, 82, -latt+9*fbm(Bn*8, 4, 140))
    sw = .82+.18*np.sin(latt*2.3+5*n)
    col = col+(np.array([.95, .95, .95])*sw[..., None]-col)*np.maximum(cap, caps)[..., None]; h = h+.02*np.maximum(cap, caps)
    haze = smooth(48, 75, latt+10*n)*.16; col = col+(np.array([.85, .80, .78])-col)*haze[..., None]
    return col, h, 0


def earth(B, r_px, clouds=1.0):
    land, el, Lt = earth_data(); Bn = np.nan_to_num(B)
    ld = np.clip(_sample(land, Bn)*2.2-.6, 0, 1); e = _sample(el, Bn); lat = np.degrees(np.arcsin(np.clip(Bn[..., 1], -1, 1)))
    ld = np.where(lat > 72.5, 0, ld)
    n = fbm(Bn*6, 6, 200); n2 = fbm(Bn*22, 5, 210)
    al = np.abs(lat+6*n)
    des = np.exp(-((al-23)/9)**2)*smooth(-.45, .25, n+.35*np.where(np.abs(np.degrees(np.arctan2(Bn[..., 0], Bn[..., 2]))-25) < 45, 1, -.1))
    cols = [np.array(c) for c in ((.085, .20, .085), (.60, .46, .27), (.17, .27, .12), (.24, .27, .20), (.86, .89, .92))]
    g = cols[0]*np.exp(-(al/14)**2)[..., None]; g = g+cols[2]*(smooth(10, 25, al)*(1-smooth(50, 62, al)))[..., None]+cols[3]*smooth(48, 62, al)[..., None]
    g = g*(1-des[..., None])+cols[1]*des[..., None]; g = g*(1+.35*n2+.2*n)[..., None]
    g = g+(np.array([.42, .35, .27])-g)*smooth(.10, .4, e)[..., None]*.7
    snow = np.clip(smooth(66, 74, al+8*n2)+smooth(.42, .7, e+.008*(al-20)), 0, 1); g = g+(cols[4]-g)*snow[..., None]
    sea = np.array([.022, .10, .235])*(1+.35*n)[..., None]+np.array([.02, .10, .12])*np.exp(-((ld-.0)/.3)**2)[..., None]*0
    ice = smooth(74, 78, al+6*n)
    sea = sea+(np.array([.80, .86, .90])-sea)*ice[..., None]
    col = sea*(1-ld[..., None])+g*ld[..., None]
    # clouds: warped, banded by latitude
    w = np.stack([fbm(Bn*2.3+9*k, 4, 220+10*k) for k in range(3)], -1); Q = Bn*np.array([1, 1.9, 1])+w*.55
    c = fbm(Q*3.3, 8, 260, gain=.56); band = .10*np.cos(np.radians(lat*6))+.10*smooth(38, 60, al)
    c = smooth(-.02, .50, c+band-.03)**1.2*clouds
    shade = ndi.shift(c, (3, 0), order=1); col = col*(1-.35*shade[..., None]); col = col+(np.array([.93, .95, .97])-col)*(c*.93)[..., None]
    lights = _sample(np.clip(Lt, 0, 6), Bn)*(1-.75*c)*(lat < 72.5)
    return col, .010*e*3+.0035*ndi.gaussian_filter(c, 1.5)+.002*n2*ld, lights


def ceres(B, r_px):
    Bn = np.nan_to_num(B); H, R, FL = craters(B, r_px, 21, 1500, .02, .16); n = fbm(Bn*5, 5, 300)
    return np.array([.36, .355, .345])*(1+.3*n)[..., None], H, 0


def jupiter(B, r_px):
    Bn = np.nan_to_num(B); lat = np.degrees(np.arcsin(np.clip(Bn[..., 1], -1, 1))); lon = np.arctan2(Bn[..., 0], Bn[..., 2])
    s = np.array([2.2, 7, 2.2]); t = fbm(Bn*s+fbm(Bn*4, 4, 310)[..., None]*.9, 6, 320); L = lat+5*t
    x = [-90, -62, -50, -40, -32, -24, -17, -8, -3, 4, 8, 17, 22, 28, 36, 46, 60, 90]
    pal = dict(a=(.50, .44, .40), b=(.88, .82, .71), c=(.62, .36, .22), d=(.95, .91, .82), e=(.74, .55, .38))
    k = 'aaebebcdbdcecbebaa'[:len(x)]; col = np.stack([np.interp(L, x, [pal[q][i] for q in k]) for i in range(3)], -1)
    d = np.hypot((lat+22)/7, (np.degrees(lon)-24)/12); col = col+(np.array([.76, .26, .13])-col)*(1-smooth(.75, 1.05, d))[..., None]*.9; col = col+(np.array([.95, .9, .8])-col)*(np.exp(-((d-1.25)/.16)**2)*.6)[..., None]
    return col*(1+.18*t)[..., None], 0*lat, 0


def saturn(B, r_px):
    Bn = np.nan_to_num(B); lat = np.degrees(np.arcsin(np.clip(Bn[..., 1], -1, 1))); t = fbm(Bn*np.array([1.5, 9, 1.5]), 5, 340)
    x = [-90, -60, -40, -25, -12, 0, 10, 22, 35, 50, 65, 90]; c = np.array([(.55, .45, .31), (.70, .57, .37), (.82, .69, .46), (.72, .56, .34), (.88, .76, .53), (.95, .86, .66), (.86, .72, .48), (.76, .60, .38), (.84, .72, .50), (.66, .57, .40), (.58, .55, .44), (.45, .50, .48)])
    return np.stack([np.interp(lat+3*t, x, c[:, i]) for i in range(3)], -1)*(1+.10*t)[..., None], 0*lat, 0


FN = dict(moon=moon, mars=mars, earth=earth, ceres=ceres, jupiter=jupiter, saturn=saturn)
AIR = dict(earth=((.30, .62, 1.0), .055), mars=((.95, .62, .42), .018))


def globe(img, kind, cx, cy, r, lat0=0, lon0=0, roll=0, light=LIGHT, bump=1.0, ambient=.035, alpha=1.0, night=(.035, .065, .11), rim=True, edge=0, **kw):
    """Paint a globe on a premultiplied canvas (canvas pixels). lat0/lon0 = point facing us, roll in degrees."""
    H, W = img.shape[:2]; x0, x1 = max(int(cx-r-3), 0), min(int(cx+r+4), W); y0, y1 = max(int(cy-r-3), 0), min(int(cy+r+4), H)
    X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); x, y = (X-cx)/r, (cy-Y)/r; q = x*x+y*y
    z = np.sqrt(np.clip(1-q, 0, 1)); rr = np.sqrt(np.maximum(q, 1e-9)); k = np.where(q > 1, 1/rr, 1); x, y = x*k, y*k
    N = np.stack([x, y, z], -1); a, o, t = np.radians([lat0, lon0, roll])
    Rz = np.array([[np.cos(t), np.sin(t), 0], [-np.sin(t), np.cos(t), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]]); Ry = np.array([[np.cos(o), 0, np.sin(o)], [0, 1, 0], [-np.sin(o), 0, np.cos(o)]])
    B = N @ (Ry @ Rx @ Rz).T
    col, h, lights = FN[kind](B, r, **kw)
    if bump and np.ndim(h) and np.ptp(h) > 0:
        gy, gx = np.gradient(h*r); f = bump*np.clip(z*3, 0, 1)
        n = N+np.stack([-gx*f, gy*f, 0*gx], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    else: n = N
    L = np.array(light)/np.linalg.norm(light); g = N @ L; d = n @ L
    if kind in AIR: lit = (smooth(-.10, .55, d)*.92+.08*smooth(0, .1, g))*smooth(-.12, .12, g)
    else: lit = np.clip(d, 0, 1)**.72*smooth(-.04, .10, g)
    if kind in ('jupiter', 'saturn'): lit = lit*(.55+.45*z**.5)
    cool = np.array(night)
    c = col*(lit[..., None]*np.array([1.10, 1.06, 1.0])+ambient*np.array([.55, .8, 1.25]))+cool*(1-lit[..., None])*(.25+.75*col.mean(-1, keepdims=True))
    if kind == 'earth':
        term = np.exp(-((g-.02)/.10)**2); c = c+term[..., None]*np.array([.16, .06, .01])*(.4+col.mean(-1, keepdims=True))
        nl = (1-smooth(-.10, .08, g))[..., None]; c = c+nl*(1-np.exp(-lights[..., None]*np.array([1.5, 1.0, .48])*.85))
        fr = (1-z)**2.4; c = c+fr[..., None]*np.array([.30, .60, 1.0])*(smooth(-.25, .5, g)*.75+.10)[..., None]
    if kind == 'mars': c = c+((1-z)**3*smooth(-.1, .5, g))[..., None]*np.array([.45, .32, .25])
    if rim: c = c+(np.exp(-(z/.16)**2)*smooth(.2, 1, N[..., 1]))[..., None]*np.array([.25, .27, .28])*(kind not in AIR)
    if edge: e = (np.clip((rr-1)*r+3.2, 0, 1)*edge*(.45+.55*smooth(-.9, .6, N[..., 1])))[..., None]; c = np.clip(c, 0, 1)*(1-e)+np.array([.84, .92, .95])*e
    A = np.clip((1-rr)*r+.5, 0, 1)*alpha
    lay = np.zeros((y1-y0, x1-x0, 4)); lay[..., :3] = np.clip(c, 0, 1)*A[..., None]; lay[..., 3] = A
    out = img.copy()
    if kind in AIR:
        ac, th = AIR[kind]; XX, YY = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5); D = np.hypot(XX-cx, YY-cy)/r-1; gg = ((cy-YY)/(r*(D+1)))*L[1]
        s = smooth(-.45, .7, gg)*.9+.10; ha = np.exp(-np.maximum(D, 0)/(th*.35))*.75+np.exp(-np.maximum(D, 0)/(th*1.2))*.28
        a_ = np.clip(ha*s, 0, 1)*alpha; bright = np.clip(np.exp(-np.maximum(D, 0)/(th*.12))*s*.6, 0, 1)[..., None]
        acol = np.array(ac)*(1-bright)+np.array([.85, .95, 1])*bright
        out = add(out, a_[..., None]*acol)
    out[y0:y1, x0:x1] = lay+out[y0:y1, x0:x1]*(1-lay[..., 3:])
    return out


def add(img, light):
    a = light.max(-1); rgb = 1-(1-np.clip(img[..., :3], 0, 1))*(1-light); al = 1-(1-img[..., 3])*(1-a)
    return np.concatenate([np.minimum(rgb, al[..., None]), al[..., None]], -1)


def saturn_rings(img, cx, cy, r, tilt=20, roll=0, light=LIGHT, lat0=None, **kw):
    """Saturn with its rings; tilt = opening angle."""
    H, W = img.shape[:2]; X, Y = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5); t = np.radians(roll); s = np.sin(np.radians(tilt)); co = np.cos(np.radians(tilt))
    u = ((X-cx)*np.cos(t)-(cy-Y)*np.sin(t))/r; v = ((X-cx)*np.sin(t)+(cy-Y)*np.cos(t))/r
    yy = v/s; q = np.hypot(u, yy)  # ring plane radius
    rng = np.random.default_rng(3); xs = np.linspace(1.1, 2.4, 260); br = ndi.gaussian_filter1d(rng.normal(size=260), 1.2)*.10
    op = np.interp(q, [1.20, 1.24, 1.50, 1.53, 1.94, 1.95, 2.02, 2.03, 2.26, 2.28], [0, .22, .34, .85, .92, .05, .05, .72, .62, 0], 0, 0)
    val = np.interp(q, [1.2, 1.5, 1.55, 1.75, 1.94, 2.03, 2.27], [.35, .45, .78, .95, .86, .66, .60])+np.interp(q, xs, br)
    ringc = np.array([.93, .83, .66])*val[..., None]
    # shadow of the globe on the rings: light direction in the ring frame
    L = np.array(light)/np.linalg.norm(light)
    P = np.stack([u, v, -yy*co], -1); along = P @ L; perp = np.linalg.norm(P-along[..., None]*L, axis=-1); sh = (along < 0)*(1-smooth(.96, 1.02, perp)); ringc = ringc*(1-.86*sh[..., None])
    lay = np.concatenate([np.clip(ringc, 0, 1)*op[..., None], op[..., None]], -1); front = (v < 0)[..., None]
    out = lay*(1-front)+img*(1-lay[..., 3:]*(1-front)); g = globe(np.zeros_like(img), 'saturn', cx, cy, r, lat0=tilt, roll=-roll, light=light)
    # ring shadow on the globe
    z = np.sqrt(np.clip(1-u*u-v*v, 0, 1)); n = np.array([0, co, s]); PP = np.stack([u, v, z], -1); d = (PP @ n)/(L @ n); hit = PP-d[..., None]*L; hr = np.linalg.norm(hit, axis=-1)
    so = np.interp(hr, [1.22, 1.52, 1.55, 1.94, 1.96, 2.02, 2.27, 2.28], [.2, .3, .8, .8, .05, .6, .5, 0], 0, 0)*(d < 0); g[..., :3] *= (1-.75*so[..., None])
    out = g+out*(1-g[..., 3:]); return lay*front+out*(1-lay[..., 3:]*front)
