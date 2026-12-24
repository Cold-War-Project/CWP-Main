"""Small modelling and line-art kit on top of Blender's Python module (bpy).

A picture = 3D model rendered by Cycles (painted shading) + ink and light lines found in the
depth / normal / object passes of a second, sharper render + 2D glows. Light comes from
straight above in every picture.  Units are free; the camera frames `width` units.
"""
import math, os, tempfile
import numpy as np
import bpy, OpenEXR
from mathutils import Matrix, Vector, Euler
from scipy import ndimage as ndi

TMP = tempfile.mkdtemp(prefix='cwp_space_')
_stack = [Matrix.Identity(4)]
_mats = {}
_state = dict(idx=0, nocrease=set(), ground=set(), merge=None)


# ------------------------------------------------------------------ scene
def reset(samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); _stack[:] = [Matrix.Identity(4)]
    _state.update(idx=0, nocrease=set(), ground=set(), merge=None)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.seed = 7
    s.cycles.max_bounces = 5; s.cycles.caustics_reflective = False
    s.render.film_transparent = True
    s.render.use_persistent_data = False
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); mp = n.new('ShaderNodeMapRange')
    mp.inputs[1].default_value = -1; mp.inputs[2].default_value = 1
    cr = n.new('ShaderNodeValToRGB'); bg = n.new('ShaderNodeBackground'); out = n.new('ShaderNodeOutputWorld')
    e = cr.color_ramp.elements
    e[0].position = 0; e[0].color = (.012, .02, .035, 1); e[1].position = 1; e[1].color = (1.3, 1.35, 1.4, 1)
    for p, c in ((.42, (.03, .05, .08, 1)), (.52, (.16, .21, .27, 1)), (.60, (.07, .10, .14, 1)), (.78, (.22, .27, .33, 1)), (.86, (1.1, 1.15, 1.2, 1))):
        q = e.new(p); q.color = c
    l.new(tc.outputs['Generated'], sx.inputs[0]); l.new(sx.outputs[2], mp.inputs[0])
    l.new(mp.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], bg.inputs[0]); l.new(bg.outputs[0], out.inputs[0])
    bg.inputs[1].default_value = .75
    _state['bg'] = bg
    return s


def mat(name):
    """Material by name; see PAL.  'glow:r,g,b,strength' makes a light."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if name.startswith('glow:'):
        r, g, bl, st = map(float, name[5:].split(','))
        b.inputs['Base Color'].default_value = (r*.3, g*.3, bl*.3, 1)
        b.inputs['Emission Color'].default_value = (r, g, bl, 1); b.inputs['Emission Strength'].default_value = st
    elif name.startswith('rgb:'):
        v = list(map(float, name[4:].split(',')))
        b.inputs['Base Color'].default_value = (*v[:3], 1); b.inputs['Roughness'].default_value = v[3] if len(v) > 3 else .6
    elif name in ('solar', 'solargold', 'glass'):
        if name == 'glass':
            b.inputs['Base Color'].default_value = (.55, .8, .85, 1); b.inputs['Alpha'].default_value = .16
            b.inputs['Roughness'].default_value = .05; b.inputs['Coat Weight'].default_value = 1
        else:
            uv = nt.nodes.new('ShaderNodeUVMap'); br = nt.nodes.new('ShaderNodeTexBrick')
            br.offset = 0; br.squash = 1
            c1, c2, cm = ((.012, .045, .16), (.018, .065, .22), (.30, .42, .52)) if name == 'solar' else ((.16, .06, .015), (.22, .085, .02), (.6, .42, .2))
            br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1); br.inputs['Mortar'].default_value = (*cm, 1)
            br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .045; br.inputs['Mortar Smooth'].default_value = .1
            br.inputs['Brick Width'].default_value = 1; br.inputs['Row Height'].default_value = 1
            nt.links.new(uv.outputs[0], br.inputs['Vector']); nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
            b.inputs['Roughness'].default_value = .22; b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .12
    else:
        col, metal, rough, bump = PAL[name]
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
        if bump:
            sc, st = bump
            tc = nt.nodes.new('ShaderNodeTexCoord')
            tx = nt.nodes.new('ShaderNodeTexVoronoi' if metal else 'ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = sc
            if not metal: tx.inputs['Detail'].default_value = 8
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = .1
            nt.links.new(tc.outputs['Object'], tx.inputs['Vector']); nt.links.new(tx.outputs[0], bp.inputs['Height'])
            nt.links.new(bp.outputs[0], b.inputs['Normal'])
            if not metal:
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
                mx.inputs[6].default_value = (*[c*.55 for c in col], 1); mx.inputs[7].default_value = (*[min(1, c*1.4) for c in col], 1)
                nt.links.new(tx.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    _mats[name] = m
    return m


PAL = {  # colour (linear), metallic, roughness, bump (scale, strength)
    'white': ((.78, .77, .73), 0, .45, None), 'cream': ((.70, .64, .50), 0, .55, None),
    'grey': ((.30, .33, .35), 0, .5, None), 'mid': ((.14, .16, .18), .2, .45, None),
    'dark': ((.045, .052, .06), .2, .45, None), 'black': ((.012, .014, .017), 0, .35, None),
    'silver': ((.72, .75, .78), 1, .28, None), 'steel': ((.42, .46, .5), 1, .35, None),
    'gold': ((.95, .58, .17), 1, .34, (13, .35)), 'goldplain': ((.95, .62, .22), 1, .25, None),
    'copper': ((.75, .32, .14), 1, .35, None),
    'red': ((.62, .055, .035), 0, .4, None), 'orange': ((.85, .24, .03), 0, .45, None),
    'yellow': ((.85, .52, .05), 0, .45, None), 'blue': ((.05, .16, .42), 0, .4, None),
    'green': ((.10, .30, .08), 0, .8, (3, .5)), 'olive': ((.11, .13, .075), 0, .55, None),
    'moon': ((.30, .30, .295), 0, 1, (2.2, .6)), 'mars': ((.42, .135, .055), 0, 1, (2.2, .6)),
    'rock': ((.17, .16, .15), 0, .95, (2.5, .9)), 'metalrock': ((.36, .27, .20), .5, .55, (2.5, .7)),
    'water': ((.03, .16, .25), 0, .1, None), 'suit': ((.80, .80, .78), 0, .7, None),
    'visor': ((.95, .55, .15), 1, .12, None), 'ceres': ((.12, .118, .115), 0, 1, (2.2, .7)),
}


class at:
    """with at(loc, rot in degrees, scale): nested placement."""
    def __init__(self, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
        s = scale if hasattr(scale, '__len__') else (scale,)*3
        self.m = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*s, 1))
    def __enter__(self): _stack.append(_stack[-1] @ self.m)
    def __exit__(self, *a): _stack.pop()


class one:
    """Objects made inside share one outline id (no lines between them)."""
    def __enter__(self): _state['idx'] += 1; _state['merge'] = _state['idx']
    def __exit__(self, *a): _state['merge'] = None


def mesh(verts, faces, material='white', m=None, smooth=35, uvs=None, nocrease=False, ground=False):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    if uvs is not None:
        lay = me.uv_layers.new()
        for i, uv in enumerate(uvs): lay.data[i].uv = uv
    me.polygons.foreach_set('use_smooth', [bool(smooth)]*len(me.polygons))
    if smooth and smooth < 180: me.set_sharp_from_angle(angle=math.radians(smooth))
    me.update()
    o = bpy.data.objects.new('o', me); me.materials.append(mat(material))
    o.matrix_world = _stack[-1] @ (m or Matrix.Identity(4))
    if _state['merge']: k = _state['merge']
    else: _state['idx'] += 1; k = _state['idx']
    o.pass_index = k
    if nocrease or material in ('gold', 'moon', 'mars', 'rock', 'metalrock', 'ceres', 'green'): _state['nocrease'].add(k)
    if ground: _state['ground'].add(k)
    bpy.context.scene.collection.objects.link(o)
    return o


def aim(p, q):
    """Matrix that puts local z along p->q, origin at p."""
    p, q = Vector(p), Vector(q)
    return Matrix.Translation(p) @ (q-p).to_track_quat('Z', 'Y').to_matrix().to_4x4()


# ------------------------------------------------------------------ primitives
def lathe(prof, material='white', m=None, seg=64, cap=True, smooth=35, arc=360, **kw):
    """Turn a list of (radius, z) round the z axis."""
    n = len(prof); full = arc >= 360; k = seg if full else seg+1
    a = np.radians(arc)*np.arange(k)/seg
    v = [(r*math.cos(t), r*math.sin(t), z) for r, z in prof for t in a]
    f = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n-1) for j in range(seg)]
    if cap and full:
        if prof[0][0] > 1e-6: f.append(tuple(range(k))[::-1])
        if prof[-1][0] > 1e-6: f.append(tuple((n-1)*k+j for j in range(k)))
    return mesh(v, f, material, m, smooth, **kw)


def cyl(p, q, r, material='white', r2=None, seg=48, **kw):
    L = (Vector(q)-Vector(p)).length
    return lathe([(r, 0), (r if r2 is None else r2, L)], material, aim(p, q), seg, **kw)


def sphere(c, r, material='white', seg=64, lo=-90, hi=90, m=None, **kw):
    n = 24
    pr = [(max(r*math.cos(t), 0), r*math.sin(t)) for t in np.radians(np.linspace(lo, hi, n))]
    return lathe(pr, material, Matrix.Translation(c) @ (m or Matrix.Identity(4)), seg, smooth=40 if hi < 90 or lo > -90 else 180, **kw)


def dome(c, r, material='white', m=None, **kw): return sphere(c, r, material, lo=0, m=m, **kw)


def box(c, size, material='white', rot=(0, 0, 0), bevel=0, uv=None, **kw):
    x, y, z = [s/2 for s in size]
    M = Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    v = [(sx*x, sy*y, sz*z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    uvs = None
    if uv: uvs = [(0, 0)]*16+[(0, 0), (0, uv[1]), (uv[0], uv[1]), (uv[0], 0)]+[(0, 0), (uv[0], 0), (uv[0], uv[1]), (0, uv[1])]
    o = mesh(v, f, material, M, 30, uvs, **kw)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    return o


def panel(c, w, h, cells=(4, 2), rot=(0, 0, 0), t=.03, material='solar', frame='silver'):
    """Solar panel lying in its local xy plane."""
    with at(c, rot):
        with one():
            box((0, 0, 0), (w, h, t), material, uv=cells)
            if frame:
                e = min(w, h)*.035
                for s in (-1, 1):
                    box((s*w/2, 0, 0), (e, h+e, t*2), frame); box((0, s*h/2, 0), (w+e, e, t*2), frame)


def tube(pts, r, material='silver', seg=10, closed=False):
    P = [Vector(p) for p in pts]; n = len(P); v = []; f = []; up = None
    for i, p in enumerate(P):
        d = (P[(i+1) % n]-P[i-1]) if closed or 0 < i < n-1 else (P[1]-P[0] if i == 0 else P[-1]-P[-2])
        d.normalize()
        if up is None: up = d.orthogonal()
        up = (up-d*up.dot(d)).normalized(); s = d.cross(up)
        for j in range(seg):
            a = 2*math.pi*j/seg; v.append(p+up*(r*math.cos(a))+s*(r*math.sin(a)))
    for i in range(n if closed else n-1):
        k = (i+1) % n
        f += [(i*seg+j, i*seg+(j+1) % seg, k*seg+(j+1) % seg, k*seg+j) for j in range(seg)]
    if not closed: f += [tuple(range(seg))[::-1], tuple((n-1)*seg+j for j in range(seg))]
    return mesh(v, f, material, None, 60)


def torus(c, R, r, material='white', rot=(0, 0, 0), seg=96, seg2=20):
    with at(c, rot):
        return tube([(R*math.cos(a), R*math.sin(a), 0) for a in np.linspace(0, 2*math.pi, seg, endpoint=False)], r, material, seg2, True)


def truss(p, q, w, n, r=.02, material='steel', tri=False):
    """Lattice beam from p to q."""
    M = aim(p, q); L = (Vector(q)-Vector(p)).length
    c = [(-w/2, -w/2), (w/2, -w/2), (w/2, w/2), (-w/2, w/2)] if not tri else [(-w/2, -w*.29), (w/2, -w*.29), (0, w*.58)]
    k = len(c)
    with one():
        for x, y in c: cyl(M @ Vector((x, y, 0)), M @ Vector((x, y, L)), r, material, seg=8)
        for i in range(n+1):
            z = L*i/n
            for j in range(k):
                a, b = c[j], c[(j+1) % k]
                cyl(M @ Vector((*a, z)), M @ Vector((*b, z)), r*.8, material, seg=6)
                if i < n:
                    if (i+j) % 2: a, b = b, a
                    cyl(M @ Vector((*a, z)), M @ Vector((*b, L*(i+1)/n)), r*.7, material, seg=6)


def dish(c, to, R, material='white', depth=.28, feed=True, back='grey'):
    """Parabolic antenna at c looking toward `to`."""
    M = aim(c, to); n = 12
    pr = [(R*i/n, depth*R*2*(i/n)**2*.8) for i in range(n+1)]
    rim = pr[-1][1]
    prof = pr+[(R*1.0, rim+.02*R)]+[(r, z-.03*R) for r, z in pr[::-1]]
    lathe(prof, material, M, 56, cap=False, smooth=60)
    if feed:
        with one():
            f = Vector((0, 0, rim+R*.45))
            for a in (90, 210, 330):
                p = Vector((R*.8*math.cos(math.radians(a)), R*.8*math.sin(math.radians(a)), rim*.7))
                cyl(M @ p, M @ f, R*.022, back, seg=8)
            cyl(M @ (f-Vector((0, 0, R*.1))), M @ (f+Vector((0, 0, R*.08))), R*.09, back, seg=16)


def nozzle(c, to, r, L, material='steel', inner=None):
    M = aim(c, to)
    pr = [(r*(.32+.68*(i/10)**.6), L*i/10) for i in range(11)]
    lathe(pr+[(a*.93, z) for a, z in pr[::-1]], material, M, 40, cap=False, smooth=60)
    if inner: lathe([(r*.5, L*.35), (0, L*.36)], inner, M, 24, cap=False)


def rock(c, r, material='rock', seed=0, stretch=(1, 1, 1), rough=.35, craters=10, detail=5, **kw):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    rng = np.random.default_rng(seed); V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    d = np.zeros(len(V))
    for o in range(4):
        for _ in range(5):
            k = rng.normal(size=3)*(1.3*1.9**o); d += np.sin(V @ k+rng.uniform(0, 6.3))*.36/1.9**o
    h = 1+rough*d*.5
    for _ in range(craters):
        q = rng.normal(size=3); q /= np.linalg.norm(q); a = rng.uniform(.12, .34)
        t = np.arccos(np.clip(V @ q, -1, 1))/a
        h += a*.5*np.where(t < 1, .6*t**2-.6, 0)+a*.16*np.exp(-((t-1.05)/.22)**2)
    P = V*h[:, None]*np.array(stretch)*r+np.array(c)
    return mesh(P, F, material, None, 180, **kw)


def terrain(material='moon', size=(16, 10), y0=-4, n=(260, 170), amp=.10, craters=26, seed=1, hills=0, flat=None, big=(), level=0):
    """Ground mesh, x across, y away from the viewer, z up. flat = list of (x, y, r) kept level."""
    rng = np.random.default_rng(seed)
    X, Y = np.meshgrid(np.linspace(-size[0]/2, size[0]/2, n[0]), y0+size[1]*np.linspace(0, 1, n[1])**1.2)
    Z = np.zeros_like(X)
    for o in range(6):
        for _ in range(4):
            k = rng.normal(size=2)*(.45*1.9**o); Z += np.sin(X*k[0]+Y*k[1]+rng.uniform(0, 6.3))*amp*.5/1.75**o
    if hills:
        t = np.clip((Y-(y0+size[1]*.45))/(size[1]*.55), 0, 1)
        H = sum(np.sin(X*rng.uniform(.4, .9)*1.7**o+rng.uniform(0, 6.3))*.5/1.5**o for o in range(6))
        Z += hills*t**1.5*(1+.55*H)
    cs = [(rng.uniform(-size[0]/2, size[0]/2), y0+size[1]*rng.uniform(0, 1), rng.uniform(.12, .5)**1.3) for _ in range(craters)]+list(big)
    for x, y, r in cs:
        t = np.hypot(X-x, Y-y)/r
        Z += r*.33*np.where(t < 1, t**2.5-1, 0)+r*.13*np.exp(-((t-1.08)/.25)**2)
    for x, y, r in (flat or ()):
        t = np.clip((np.hypot(X-x, Y-y)/r-.7)/.5, 0, 1); Z *= t
    Z += level
    ny, nx = X.shape; I = np.arange(ny*nx).reshape(ny, nx)
    F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    return mesh(np.stack([X, Y, Z], -1).reshape(-1, 3), F, material, None, 180, ground=True)


def person(c, h=1.8, rot=0, pose=0, suit='suit', stripe=None):
    """Astronaut, feet at c, facing -y before rot."""
    with at(c, (0, 0, rot), h/1.95):
        with one():
            for sx in (-1, 1):
                box((sx*.16, -.06, .07), (.19, .38, .14), 'mid', bevel=.05)
                cyl((sx*.16, 0, .10), (sx*.135, -.04, .52), .098, suit, .115, seg=20); sphere((sx*.135, -.04, .52), .115, suit, 20)
                cyl((sx*.135, -.04, .52), (sx*.115, 0, .95), .118, suit, .145, seg=20)
            flat = Matrix.Diagonal((1, .8, 1, 1))
            lathe([(.05, .84), (.235, .88), (.25, 1.02), (.235, 1.15), (.265, 1.35), (.25, 1.48), (.16, 1.58), (.1, 1.6)], suit, flat, seg=28)
            if stripe: lathe([(.262, 1.02), (.258, 1.10)], stripe, Matrix.Diagonal((1, .83, 1, 1)), seg=28)
            arms = {0: ((-.47, -.12, .92), (.47, -.12, .92)), 1: ((-.45, -.16, .92), (.60, -.08, 1.86))}[pose]
            for sx, p in zip((-1, 1), arms):
                e = Vector((sx*.42, .02, 1.19)) if p[2] < 1.5 else Vector((.52, 0, 1.45))
                cyl((sx*.24, 0, 1.45), e, .098, suit, .09, seg=16); sphere(e, .092, suit, 16); sphere((sx*.24, 0, 1.45), .10, suit, 16)
                cyl(e, p, .088, suit, .075, seg=16); sphere(p, .082, 'mid', 16)
        box((0, .30, 1.30), (.44, .24, .72), suit, bevel=.05)
        box((0, -.21, 1.32), (.22, .08, .14), 'mid', bevel=.02)
        sphere((0, 0, 1.75), .195, suit, 32)
        sphere((0, -.05, 1.76), .17, 'visor', 32)


# ------------------------------------------------------------------ camera, light, render
class Shot:
    pass


def camera(W, H, target=(0, 0, 0), width=10, az=0, el=10, fov=22, ortho=False, sun=(.88, .47), power=3.4, rim=1.6, fill=.35, amb=.75, exposure=1.0):
    """W, H: final texture pixels.  az, el in degrees; az 0 looks along +y.  sun = (up, towards viewer)."""
    s = bpy.context.scene; cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); s.collection.objects.link(co); s.camera = co
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    dist = width/2/math.tan(math.radians(fov)/2) if not ortho else 60
    co.location = Vector(target)+d*dist; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = width if W >= H else width*H/W
    else: cd.sensor_fit = 'HORIZONTAL'; cd.angle = math.radians(fov)
    cd.clip_start = .01; cd.clip_end = 5000
    R = co.rotation_euler.to_matrix()
    def sunl(v, p, col, ang):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = p; l.color = col; l.angle = math.radians(ang)
        o = bpy.data.objects.new('s', l); o.rotation_euler = (R @ Vector(v)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
    sunl((0, sun[0], sun[1]), power, (1, .95, .86), 3)
    if rim: sunl((0, .45, -.9), rim, (.62, .80, 1), 6)
    if fill: sunl((0, -.35, .95), fill, (.50, .70, 1), 40)
    _state['bg'].inputs[1].default_value = amb
    sh = Shot(); sh.W, sh.H, sh.exposure = W, H, exposure
    bpy.context.view_layer.update()
    P = co.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=W, y=H) @ co.matrix_world.inverted()
    def project(p):
        q = P @ Vector((*p, 1)); return ((q.x/q.w*.5+.5)*W*2, (.5-q.y/q.w*.5)*H*2)
    sh.project = project
    return sh


def _exr(w, h, spp, data):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100
    old = s.cycles.samples, s.cycles.use_denoising
    vl = s.view_layers[0]
    vl.use_pass_z = vl.use_pass_normal = vl.use_pass_object_index = data
    vl.use_pass_emit = not data
    if data: s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; mb = s.cycles.max_bounces; s.cycles.max_bounces = 0
    else: s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.5
    f = os.path.join(TMP, 'r.exr'); i = s.render.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'
    s.render.filepath = f; bpy.ops.render.render(write_still=True)
    if data: s.cycles.samples, s.cycles.use_denoising = old; s.cycles.max_bounces = mb
    r = {}
    for p in OpenEXR.File(f).parts:
        for k, v in p.channels.items(): r[k.split('ViewLayer.')[-1]] = np.array(v.pixels)
    os.remove(f)
    return r


def srgb(x): x = np.clip(x, 0, None); return np.where(x <= .0031308, 12.92*x, 1.055*np.power(x, 1/2.4)-.055)


def tone(rgb, exposure=1):
    """Soft shoulder, cool shadows, warm lights: gouache rather than photo."""
    x = np.clip(rgb*exposure, 0, None)
    x = x*(1+x/6.0)/(1+x*.75)*1.22
    y = np.clip(srgb(x), 0, 1)
    L = (y @ np.array([.3, .59, .11]))[..., None]
    y = L+(y-L)*1.12
    y += (1-L)**3*np.array([-.004, .010, .026])+L**2*np.array([.012, .004, -.016])
    y = y+.10*(y-.5)*(1-np.abs(2*y-1))
    return np.clip(y, 0, 1)


ICE = np.array([.84, .92, .95]); INK = np.array([.035, .06, .085])


def render(sh, outer=5, strong=3.4, weak=2.4, crease=.72, weak_a=.55, line=ICE, outer_a=.92, bloom=.55, ground_mask=None, depth_t=.035, round_=0):
    """Returns premultiplied sRGB float RGBA at twice the texture size, and the passes."""
    W2, H2 = sh.W*2, sh.H*2
    c = _exr(W2, H2, None, False); d = _exr(W2*2, H2*2, 1, True)
    col = c['Combined']; al = np.clip(col[..., 3], 0, 1); st = col[..., :3]/np.maximum(al, 1e-4)[..., None]
    pic = tone(st, sh.exposure)
    idx = np.rint(d['Object Index.X']).astype(int); z = np.minimum(d['Depth.Z'], 1e5); N = np.stack([d['Normal.X'], d['Normal.Y'], d['Normal.Z']], -1)
    nc = np.isin(idx, list(_state['nocrease'])); gr = np.isin(idx, list(_state['ground']))
    S = np.zeros(idx.shape, bool); O = S.copy(); E = S.copy()
    for ax in (0, 1):
        a = [slice(None)]*2; b = [slice(None)]*2; a[ax] = slice(0, -1); b[ax] = slice(1, None); a, b = tuple(a), tuple(b)
        ia, ib = idx[a], idx[b]; za, zb = z[a], z[b]; near = np.minimum(za, zb)
        out = (ia == 0) != (ib == 0); jump = np.abs(za-zb)/near > depth_t*sh_scale(sh)
        both = (ia > 0) & (ib > 0); dif = both & (ia != ib)
        dot = (N[a]*N[b]).sum(-1)
        ob = (dif & jump) | (both & ~dif & jump & ~(nc[a] & nc[b])); cr = (dif & ~jump) | (both & ~dif & (dot < crease) & ~nc[a])
        for M, m in ((S, out), (O, ob), (E, cr)):
            M[a] |= m; M[b] |= m
    def thick(M, w):
        if not M.any(): return np.zeros(M.shape)
        return np.clip(w/2+.5-ndi.distance_transform_edt(~M), 0, 1)
    def down(x): return x.reshape(x.shape[0]//2, 2, x.shape[1]//2, 2).mean((1, 3))
    so, ob, cr = down(thick(S, outer)), down(thick(O, strong)), down(thick(E, weak))
    g2 = down(gr.astype(float))
    if round_:      # edges of tanks and stages turn away into shade
        co = bpy.context.scene.camera.matrix_world.to_3x3().col[2]; f = down(np.abs(N @ np.array(co))); pic = pic*(1-round_*(1-np.clip(f, 0, 1))**1.6)[..., None]
    lum = ndi.gaussian_filter((pic @ np.array([.3, .59, .11]))*al, 2)/np.maximum(ndi.gaussian_filter(al, 2), .02)
    inkw = np.clip((lum-.30)/.16, 0, 1)[..., None]
    lc = INK*inkw+line*(1-inkw)
    ia = np.maximum(ob*(.55+.30*inkw[..., 0]), cr*weak_a*(.55+.45*inkw[..., 0]))[..., None]*al[..., None]
    pic = pic*(1-ia)+lc*ia
    # light outline sits on the edge
    oa = so*outer_a*(1-.55*g2)
    P = pic*al[..., None]; A = al
    if ground_mask is not None:
        k = 1-g2*(1-ground_mask); P = P*k[..., None]; A = A*k; oa = oa*(1-(ndi.grey_dilation(g2, 5))*(1-ground_mask))
    P = P*(1-oa[..., None])+line*oa[..., None]; A = A*(1-oa)+oa
    # bloom of lamps
    em = c.get('Emission')
    if em is None: em = np.stack([c.get('Emission.'+k, np.zeros(al.shape)) for k in 'RGB'], -1)
    em = np.clip(em[..., :3], 0, 6)
    img = np.concatenate([P, A[..., None]], -1)
    if em.max() > .5 and bloom:
        b = sum(np.stack([ndi.gaussian_filter(em[..., i], s) for i in range(3)], -1)*w for s, w in ((4, .30), (12, .28), (30, .22)))*bloom
        img = add(img, np.clip(1-np.exp(-b*1.3), 0, 1))
    return img, dict(idx=idx, S=so, O=ob, E=cr, al=al)


def sh_scale(sh): return 1.0


# ------------------------------------------------------------------ 2D layers (premultiplied sRGB float)
def add(img, light):
    """Add light (premultiplied rgb) so that it also shows over transparency."""
    a = light.max(-1); rgb = 1-(1-np.clip(img[..., :3], 0, 1))*(1-light)
    al = 1-(1-img[..., 3])*(1-a)
    return np.concatenate([np.minimum(rgb, al[..., None]), al[..., None]], -1)


def over(top, bot): return top+bot*(1-top[..., 3:4])


def blank(W, H): return np.zeros((H*2, W*2, 4))


def grid(img): return np.meshgrid(np.arange(img.shape[1])+.5, np.arange(img.shape[0])+.5)


def glow(img, x, y, r, col, a=1, p=2.0, sx=1, sy=1):
    X, Y = grid(img); t = np.hypot((X-x)/sx, (Y-y)/sy)/r
    g = a*np.exp(-(t*1.6)**p); g[t > 3] = 0
    return add(img, g[..., None]*np.array(col))


def star4(img, x, y, r, col=(1, 1, 1), a=1):
    X, Y = grid(img); dx, dy = np.abs(X-x), np.abs(Y-y)
    g = np.exp(-(dy/(r*.03+.7))**2)*np.exp(-dx/(r*.30))+np.exp(-(dx/(r*.03+.7))**2)*np.exp(-dy/(r*.30))
    img = add(img, np.clip(g*a, 0, 1)[..., None]*np.array(col))
    return glow(img, x, y, r*.35, col, a*.8)


def beam(img, p, q, w0, w1, col, a0=.6, a1=0.05, edge=1.5, under=False):
    """Light cone from p to q (canvas pixels), w0/w1 half widths."""
    X, Y = grid(img); d = np.array(q, float)-np.array(p, float); L = np.hypot(*d); d /= L
    t = ((X-p[0])*d[0]+(Y-p[1])*d[1])/L; s = np.abs((X-p[0])*-d[1]+(Y-p[1])*d[0])
    w = w0+(w1-w0)*np.clip(t, 0, 1)
    g = np.clip((w-s)/edge+.5, 0, 1)*np.clip(t*L/2, 0, 1)*np.clip((1-t)*L/3, 0, 1)*(a0+(a1-a0)*np.clip(t, 0, 1))
    if under: L = add(np.zeros_like(img), g[..., None]*np.array(col)); return over(img, L)
    return add(img, g[..., None]*np.array(col))


def stars(img, n, seed, bright=.8, box=None):
    rng = np.random.default_rng(seed); H, W = img.shape[:2]
    L = np.zeros_like(img)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H); m = rng.uniform(.25, 1)**2.2*bright; r = .8+m*1.1
        c = np.array([(1, .93, .82), (.82, .90, 1), (1, 1, 1)][rng.integers(3)])
        x0, x1, y0, y1 = int(max(x-7, 0)), int(min(x+8, W)), int(max(y-7, 0)), int(min(y+8, H))
        yy, xx = np.mgrid[y0:y1, x0:x1]; g = m*np.exp(-((xx-x)**2+(yy-y)**2)/r**2/1.4)
        L[y0:y1, x0:x1, :3] += g[..., None]*c; L[y0:y1, x0:x1, 3] += g
    L = np.clip(L, 0, 1)
    return over(img, L)


def edge_fade(W, H, x=.12, bottom=.25, top=0):
    X, Y = np.meshgrid((np.arange(W*2)+.5)/(W*2), (np.arange(H*2)+.5)/(H*2))
    f = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
    m = f(np.minimum(X, 1-X)/x)
    if bottom: m = m*f((1-Y)/bottom)
    if top: m = m*f(Y/top)
    return m


def finish(img):
    """Premultiplied 2x canvas -> straight 8-bit RGBA at texture size, colour bled under the edges."""
    a = np.clip(img, 0, 1); H, W = a.shape[0]//2, a.shape[1]//2
    a = a.reshape(H, 2, W, 2, 4).mean((1, 3)); al = a[..., 3:4]
    rgb = np.where(al > .004, a[..., :3]/np.maximum(al, .004), 0)
    # small unsharp keeps lines crisp after the filter
    A = al[..., 0]; bl = np.stack([ndi.gaussian_filter(a[..., i], .8) for i in range(3)], -1)/np.maximum(ndi.gaussian_filter(A, .8), .004)[..., None]
    rgb = np.where(al > .3, rgb+.35*(rgb-bl), rgb)
    miss = A <= .004
    if miss.any() and not miss.all():
        i = ndi.distance_transform_edt(miss, return_distances=False, return_indices=True); rgb = rgb[tuple(i)]
    out = np.concatenate([np.clip(rgb, 0, 1), al], -1)
    return (out*255+.5).astype(np.uint8)
