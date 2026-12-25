# SPDX-License-Identifier: GPL-3.0-or-later
"""Small bpy building blocks. Import from a *project copy* in Blender; no import-time edits."""
import bpy
import math
from mathutils import Vector


def stage(width=1920, height=1080, fps=30, frames=1, samples=32):
    """Configure the active scene. Does not delete the default cube or edit the world."""
    s=bpy.context.scene
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.resolution_percentage=100
    s.render.fps=fps
    s.render.fps_base=1
    s.frame_start=1
    s.frame_end=frames
    s.render.engine='CYCLES'
    s.cycles.samples=samples
    s.cycles.use_denoising=True
    s.view_settings.view_transform='AgX'
    return s


def linear(hex_rgb):
    def f(v):
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(f(n/255) for n in bytes.fromhex(hex_rgb.lstrip('#')))


def surface(name, rgb, metal=0, rough=.36, coat=0, transmission=0, ior=1.45, emission=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    rgba=(*linear(rgb),1)
    m.diffuse_color=rgba
    node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,val in {'Base Color':rgba,'Metallic':metal,'Roughness':rough,
                  'Coat Weight':coat,'Transmission Weight':transmission,'IOR':ior,
                  'Emission Color':rgba,'Emission Strength':emission}.items():
        node.inputs[k].default_value=val
    return m


def place(name, data=None, xyz=(0,0,0), parent=None, rotation=(0,0,0)):
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    obj.location=xyz
    obj.rotation_euler=rotation
    return obj


def mesh(name, verts, faces, mat, xyz=(0,0,0), parent=None, bevel=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    data.materials.append(mat)
    obj=place(name,data,xyz,parent)
    if bevel:
        mod=obj.modifiers.new('Edge radius','BEVEL')
        mod.width=bevel
        mod.segments=3
        mod.harden_normals=True
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj


def box(name, xyz, dimensions, material, parent=None, bevel=0):
    a,b,c=[x/2 for x in dimensions]
    points=[(x,y,z) for z in (-c,c) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
    faces=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,j+4) for j in range(4)]
    return mesh(name,points,faces,material,xyz,parent,min(bevel,.96*min(a,b,c)))


def point(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def panel(name, xyz, target, size, watts, color=(1,1,1)):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=watts
    data.color=color
    data.shape='RECTANGLE'
    data.size,data.size_y=size
    ob=place(name,data,xyz)
    point(ob,target)
    return ob


def camera(xyz, target, lens=55, focus=None, fstop=4, ortho=None):
    data=bpy.data.cameras.new('Lens')
    data.lens=lens
    data.sensor_width=36
    ob=place('Camera',data,xyz)
    point(ob,target)
    if ortho:
        data.type='ORTHO'
        data.ortho_scale=ortho
    if focus is not None:
        data.dof.use_dof=True
        data.dof.focus_object=focus
        data.dof.aperture_fstop=fstop
    bpy.context.scene.camera=ob
    return ob


