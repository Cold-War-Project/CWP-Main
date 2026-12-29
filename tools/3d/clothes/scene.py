"""Blender scene for the previews and the bake."""
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
WORK = os.environ.get("CWP_CLOTHES_WORK", "/tmp/cwp_clothes")
os.makedirs(WORK, exist_ok=True)

import bpy,numpy as np,pickle,math
COL={'jacket':(.035,.045,.075),'lapel':(.035,.045,.075),'pocket':(.033,.042,.07),'button':(.01,.01,.012),'shirt':(.75,.76,.78),'tie':(.28,.02,.03),'skin':(.42,.25,.18),'trouser':(.035,.045,.075),'hair':(.05,.035,.025)}
def setup(w,h,samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='AgX'
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.20,.24,.27,1); W.node_tree.nodes['Background'].inputs[1].default_value=.35
    for loc,e,sz,c in(((-160,-260,300),1.5e6,120,(1,.95,.88)),((240,-120,200),3e5,160,(.8,.9,1)),((60,260,260),9e5,120,(1,1,1))):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; l.color=c; o=bpy.data.objects.new('l',l); o.location=loc; s.collection.objects.link(o)
        import mathutils; o.rotation_euler=(mathutils.Vector((0,0,125))-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
def mat(n,col=None,img=None):
    m=bpy.data.materials.get(n) 
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*(col or COL[n]),1); b.inputs['Roughness'].default_value=.5 if n in('skin','tie','button') else .85
    if n in('jacket','lapel','pocket','trouser'): b.inputs['Sheen Weight'].default_value=.25
    return m
def add(name,v,t,dx=0,smooth=True,m=None):
    v=np.asarray(v)[:,[0,2,1]]+[dx,0,0]; me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],np.asarray(t)[:,[0,2,1]].tolist()); me.materials.append(m or mat(name)); 
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if name in('lapel','shirt','tie','pocket'):
        me.set_sharp_from_angle(angle=math.radians(50))
    return o
def shot(path,tgt,dist,yaw=0,fov=20,z=0):
    import mathutils; s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.angle=math.radians(fov); c.clip_end=5000; o=bpy.data.objects.new('c',c); s.collection.objects.link(o)
    a=math.radians(yaw); T=mathutils.Vector(tgt); o.location=T+mathutils.Vector((math.sin(a)*dist,-math.cos(a)*dist,z)); o.rotation_euler=(T-o.location).to_track_quat('-Z','Y').to_euler(); s.camera=o; s.render.filepath=path; bpy.ops.render.render(write_still=True)
