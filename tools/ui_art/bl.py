"""Blender side of the interface pictures: scene, light, painted-metal materials, small modelling
helpers and the render to a raw .npz file (see post.py for what happens with it).

Everything is built from code; no model, texture or photo is loaded. View: the camera looks along
+Y, X is right, Z is up. The light always comes from straight above and slightly in front.
"""
import math
import os
import tempfile

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

TAU = math.tau
rad = math.radians


# ---------------------------------------------------------------- scene and light

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    return sc


def world(top=(1.0, 0.97, 0.92), horizon=(0.20, 0.22, 0.25), floor=(0.05, 0.035, 0.025), strength=1.0,
          band=0.55, soft=0.04):
    """Studio around the object: bright ceiling, dim walls, dark warm floor. Metals mirror it.
    `band` is the height of the walls, `soft` the width of the change from floor to wall."""
    w = bpy.data.worlds.new('studio')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    geo = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    m = nt.nodes.new('ShaderNodeMapRange')
    m.inputs['From Min'].default_value = -1
    m.inputs['From Max'].default_value = 1
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*floor, 1)
    e[1].position, e[1].color = 1.0, (*top, 1)
    for pos, col in ((0.5 - soft, floor), (0.5 + soft / 2, horizon), (0.5 + band * 0.5, horizon),
                     (0.5 + band * 0.5 + 0.10, tuple(0.8 * c for c in top))):
        n = e.new(pos)
        n.color = (*col, 1)
    nt.links.new(geo.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], m.inputs['Value'])
    nt.links.new(m.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w


def area(loc, target=(0, 0, 0), size=3.0, power=300, colour=(1, 1, 1), size_y=None):
    d = bpy.data.lights.new('area', 'AREA')
    d.energy, d.color, d.size = power, colour, size
    if size_y:
        d.shape, d.size_y = 'RECTANGLE', size_y
    o = bpy.data.objects.new('area', d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def studio(key=420, fill=45, warm=(1.0, 0.95, 0.86), cool=(0.82, 0.90, 1.0), size=2.6):
    """Main light above and slightly in front, a weak wide light from the front."""
    area((0, -2.4, 5.2), size=size, power=key, colour=warm)
    area((0, -7.5, 1.6), size=5.0, power=fill, colour=cool)


def camera(ortho=2.4, loc=(0, -12, 0), target=(0, 0, 0), lens=None):
    d = bpy.data.cameras.new('cam')
    o = bpy.data.objects.new('cam', d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if lens:
        d.lens = lens
    else:
        d.type, d.ortho_scale = 'ORTHO', ortho
    d.clip_end = 100
    bpy.context.scene.camera = o
    return o


# ---------------------------------------------------------------- materials

class Nodes:
    """Tiny helper to write shader nodes in few lines."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nt = self.mat.node_tree
        self.nt.nodes.clear()

    def new(self, kind, **props):
        n = self.nt.nodes.new('ShaderNode' + kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def set(self, node, **inputs):
        for k, v in inputs.items():
            sock = node.inputs[k.replace('_', ' ')]
            if hasattr(v, 'is_output') or isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, sock)
            else:
                if sock.type == 'RGBA' and len(v) == 3:
                    v = (*v, 1)
                sock.default_value = v
        return node

    def link(self, a, b):
        self.nt.links.new(a, b)

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.new('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.link(v, n.inputs[i])
        return n.outputs[0]

    def mix(self, fac, a, b, blend='MIX'):
        n = self.new('Mix', data_type='RGBA', blend_type=blend)
        for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.link(v, sock)
            elif isinstance(v, (int, float)):
                sock.default_value = v
            else:
                sock.default_value = (*v[:3], 1)
        return n.outputs[2]

    def ramp(self, fac, stops, interp='LINEAR'):
        n = self.new('ValToRGB')
        n.color_ramp.interpolation = interp
        e = n.color_ramp.elements
        while len(e) > 1:
            e.remove(e[-1])
        e[0].position, e[0].color = stops[0][0], self._rgba(stops[0][1])
        for p, col in stops[1:]:
            x = e.new(p)
            x.color = self._rgba(col)
        self.link(fac, n.inputs[0])
        return n.outputs[0]

    @staticmethod
    def _rgba(c):
        return (c, c, c, 1) if isinstance(c, (int, float)) else (*c[:3], 1)

    def noise(self, scale=5.0, detail=3.0, stretch=None, rough=0.55, coords='Object', distortion=0.0):
        co = self.new('TexCoord').outputs[coords]
        if stretch:
            mp = self.new('Mapping')
            mp.inputs['Scale'].default_value = stretch
            self.link(co, mp.inputs[0])
            co = mp.outputs[0]
        n = self.new('TexNoise')
        self.set(n, Vector=co, Scale=scale, Detail=detail, Roughness=rough, Distortion=distortion)
        return n.outputs[0]

    def out(self, shader):
        o = self.new('OutputMaterial')
        self.link(shader, o.inputs[0])
        return self.mat


def painted(name, colour, metallic=0.0, roughness=0.45, brush=0.16, crease=0.75, edge=0.35,
            edge_colour=None, dist=0.12, coat=0.0, bump=0.0, brush_scale=4.0, emission=None,
            emission_strength=0.0, colour_socket=None, spec=0.5, stretch=(1, 1, 3), nodes=None,
            aniso=0.0, second=None):
    """The house material: a base colour with broad brush marks, dark creases between the parts and
    lighter worn edges. `colour_socket` may be a function (Nodes) -> socket for own patterns."""
    n = nodes or Nodes(name)
    base = colour_socket(n) if colour_socket else None
    if base is None:
        c = n.new('RGB')
        c.outputs[0].default_value = (*colour, 1)
        base = c.outputs[0]
    if second:
        f = n.ramp(n.noise(brush_scale * 0.6, 4, stretch), [(0.42, 0.0), (0.62, 1.0)])
        base = n.mix(f, base, second)
    if brush:
        f = n.noise(brush_scale, 4.0, stretch, 0.6)
        f = n.math('MULTIPLY_ADD', f, 2 * brush * 2, 1 - brush * 2)
        g = n.new('CombineColor')
        for i in range(3):
            n.link(f, g.inputs[i])
        base = n.mix(1.0, base, g.outputs[0], 'MULTIPLY')
    if crease:
        ao = n.new('AmbientOcclusion', samples=4)
        ao.inputs['Distance'].default_value = dist
        f = n.math('POWER', ao.outputs['AO'], 1.4)
        f = n.math('MULTIPLY_ADD', f, crease, 1 - crease)
        g = n.new('CombineColor')
        for i in range(3):
            n.link(f, g.inputs[i])
        base = n.mix(1.0, base, g.outputs[0], 'MULTIPLY')
    if edge:
        ao = n.new('AmbientOcclusion', samples=4, inside=True, only_local=True)
        ao.inputs['Distance'].default_value = dist * 0.35
        f = n.math('SUBTRACT', 1.0, ao.outputs['AO'])
        f = n.math('MULTIPLY', n.math('SUBTRACT', f, 0.25, clamp=True), edge * 1.6, clamp=True)
        lighter = edge_colour or tuple(min(1.0, 0.35 + c * 0.9) for c in colour)
        base = n.mix(f, base, lighter)
    p = n.new('BsdfPrincipled')
    n.set(p, Base_Color=base, Metallic=metallic, Roughness=roughness, Coat_Weight=coat,
          Coat_Roughness=0.08, Specular_IOR_Level=spec, Anisotropic=aniso)
    if emission:
        n.set(p, Emission_Color=emission, Emission_Strength=emission_strength)
    if bump:
        b = n.new('Bump')
        n.set(b, Strength=bump, Distance=0.02, Height=n.noise(brush_scale * 2.4, 5, stretch, 0.6))
        n.link(b.outputs[0], p.inputs['Normal'])
    return n.out(p.outputs[0])


def steel(name='steel', colour=(0.50, 0.53, 0.56), roughness=0.30, **k):
    return painted(name, colour, 1.0, roughness, **{'brush': 0.12, 'edge_colour': (0.95, 0.97, 1.0), **k})


def bronze(name='bronze', colour=(0.62, 0.36, 0.17), roughness=0.34, **k):
    return painted(name, colour, 1.0, roughness, **{'brush': 0.16, 'edge_colour': (1.0, 0.80, 0.50), **k})


def gold(name='gold', colour=(0.86, 0.56, 0.17), roughness=0.27, **k):
    return painted(name, colour, 1.0, roughness, **{'brush': 0.10, 'edge_colour': (1.0, 0.90, 0.58), **k})


def enamel(name, colour, roughness=0.22, **k):
    return painted(name, colour, 0.0, roughness, **{'coat': 0.6, 'brush': 0.10, 'edge': 0.25, **k})


def glow(name, colour, strength=5.0):
    n = Nodes(name)
    e = n.new('Emission')
    n.set(e, Color=colour, Strength=strength)
    return n.out(e.outputs[0])


# ---------------------------------------------------------------- modelling

def obj(name, mesh, mat=None, parent=None, smooth=True, auto=40):
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    if mat is not None:
        if isinstance(mat, (list, tuple)):
            for m in mat:
                mesh.materials.append(m)
        else:
            mesh.materials.append(mat)
    if parent:
        o.parent = parent
    if smooth and hasattr(mesh, 'polygons'):
        for p in mesh.polygons:
            p.use_smooth = True
        if auto:
            sharp_edges(mesh, auto)
    return o


def sharp_edges(mesh, angle):
    """Hard shading where two faces meet at more than `angle` degrees."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    limit = rad(angle)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > limit)
    bm.to_mesh(mesh)
    bm.free()


def empty(name='group', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, tuple(rad(a) for a in rot)
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    o.parent = parent
    return o


def mesh_from(verts, faces, name='mesh'):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return me


def bevel(o, width=0.02, segments=3, angle=35):
    m = o.modifiers.new('bevel', 'BEVEL')
    m.width, m.segments, m.limit_method, m.angle_limit = width, segments, 'ANGLE', rad(angle)
    m.harden_normals = False
    return o


def subdivide(o, levels=2):
    m = o.modifiers.new('sub', 'SUBSURF')
    m.levels = m.render_levels = levels
    return o


def solidify(o, thickness, offset=0.0):
    m = o.modifiers.new('solid', 'SOLIDIFY')
    m.thickness, m.offset = thickness, offset
    return o


def cut(o, tool, mode='DIFFERENCE'):
    m = o.modifiers.new('bool', 'BOOLEAN')
    m.operation, m.object, m.solver = mode, tool, 'EXACT'
    tool.hide_render = True
    return o


def move(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    o.location, o.rotation_euler = loc, tuple(rad(a) for a in rot)
    if scale is not None:
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


def sphere(r=1.0, mat=None, loc=(0, 0, 0), parent=None, seg=64, rings=32, scale=None, name='sphere'):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return move(obj(name, me, mat, parent, auto=None), loc, scale=scale)


def lathe(profile, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=96, auto=40, name='lathe',
          scale=None):
    """Turn (radius, height) points around the Z axis."""
    verts, faces = [], []
    n = len(profile)
    for r, z in profile:
        for i in range(seg):
            a = TAU * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(n - 1):
        for i in range(seg):
            k = (i + 1) % seg
            faces.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return move(obj(name, me, mat, parent, auto=auto), loc, rot, scale)


def box(size=(1, 1, 1), mat=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevelled=0.0, seg=3, name='box'):
    x, y, z = (s / 2 for s in size)
    v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(name, mesh_from(v, f, name), mat, parent)
    if bevelled:
        bevel(o, bevelled, seg)
    return move(o, loc, rot)


def tube(points, radius=0.05, mat=None, parent=None, closed=False, radii=None, res=6, name='tube',
         smooth=False, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Round rod along points. `radii` scales the thickness at every point."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = radius, res, True
    if smooth:
        sp = cu.splines.new('NURBS')
        sp.points.add(len(points) - 1)
        for i, p in enumerate(points):
            sp.points[i].co = (*p, 1)
            sp.points[i].radius = radii[i] if radii else 1
        sp.order_u, sp.use_endpoint_u, sp.use_cyclic_u, sp.resolution_u = 4, not closed, closed, 12
    else:
        sp = cu.splines.new('POLY')
        sp.points.add(len(points) - 1)
        for i, p in enumerate(points):
            sp.points[i].co = (*p, 1)
            sp.points[i].radius = radii[i] if radii else 1
        sp.use_cyclic_u = closed
        sp.use_smooth = True
    if mat:
        cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return move(o, loc, rot)


def ring(r, thickness, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=96, name='ring'):
    pts = [(r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), 0) for i in range(seg)]
    return tube(pts, thickness, mat, parent, True, name=name, loc=loc, rot=rot)


def plate(outline, depth, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevelled=0.0, seg=3,
          holes=(), name='plate', auto=40):
    """Flat piece with the given outline (x, z), standing upright, `depth` thick along Y."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.fill_mode = '2D', 'BOTH'
    for pts in (outline, *holes):
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for i, (x, z) in enumerate(pts):
            sp.points[i].co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    cu.extrude = depth / 2
    tmp = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_limit(bm, angle_limit=rad(0.5), verts=bm.verts, edges=bm.edges)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rad(90), 3, 'X'), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    o = obj(name, me, mat, parent, auto=auto)
    if bevelled:
        bevel(o, bevelled, seg)
    return move(o, loc, rot)


def circle(r, n=64, start=0.0, end=360.0, cx=0.0, cz=0.0):
    full = abs(end - start) >= 360
    m = n if full else n + 1
    return [(cx + r * math.cos(rad(start + (end - start) * i / n)),
             cz + r * math.sin(rad(start + (end - start) * i / n))) for i in range(m)]


# ---------------------------------------------------------------- render

def _load_exr(path):
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1]


def _aux_material():
    n = Nodes('aux')
    g = n.new('NewGeometry')
    t = n.new('VectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='CAMERA')
    n.link(g.outputs['Normal'], t.inputs[0])
    s = n.new('SeparateXYZ')
    n.link(t.outputs[0], s.inputs[0])
    r = n.new('ObjectInfo')
    c = n.new('CombineColor')
    n.link(n.math('MULTIPLY_ADD', s.outputs[0], 0.5, 0.5), c.inputs[0])
    n.link(n.math('MULTIPLY_ADD', s.outputs[1], 0.5, 0.5), c.inputs[1])
    n.link(r.outputs['Random'], c.inputs[2])
    e = n.new('Emission')
    n.link(c.outputs[0], e.inputs[0])
    return n.out(e.outputs[0])


def render(path, size, samples=128, aux=True, bounces=6, clamp=12.0, denoise=True):
    """Render the scene to `path` (.npz) with `size` pixels (one number or width, height)."""
    sc = bpy.context.scene
    w, h = (size, size) if isinstance(size, int) else size
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = samples, True, 0.035
    cy.max_bounces, cy.transparent_max_bounces = bounces, 12
    cy.sample_clamp_indirect, cy.use_denoising = clamp, denoise
    cy.caustics_reflective = cy.caustics_refractive = False
    ims = sc.render.image_settings
    if hasattr(ims, 'media_type'):
        ims.media_type = 'IMAGE'
    ims.file_format, ims.color_mode, ims.color_depth = 'OPEN_EXR', 'RGBA', '32'
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        sc.render.filepath = os.path.join(tmp, 'main.exr')
        bpy.ops.render.render(write_still=True)
        out['rgba'] = _load_exr(sc.render.filepath).astype(np.float16)
        if aux:
            vl = bpy.context.view_layer
            vl.material_override = _aux_material()
            cy.samples, cy.use_denoising = 24, False
            sc.render.filepath = os.path.join(tmp, 'aux.exr')
            bpy.ops.render.render(write_still=True)
            a = _load_exr(sc.render.filepath)
            out['aux'] = a[..., :3].astype(np.float16)
            vl.material_override = None
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    temp = path + '.tmp.npz'
    np.savez_compressed(temp, **out)
    os.replace(temp, path)
