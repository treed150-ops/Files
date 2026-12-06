"""Render the assembled color STLs in Blender's background mode."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

root=Path(sys.argv[sys.argv.index('--')+1])
stem=sys.argv[sys.argv.index('--')+2]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene

def material(name,rgb):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb,1)
    shader.inputs['Roughness'].default_value=.60
    shader.inputs['Specular IOR Level'].default_value=.24
    return m

for name,color in [('White',(.91,.91,.88)),('Navy_Blue',(.008,.021,.064)),
                   ('Red',(.63,.012,.019)),('Gray',(.35,.37,.41))]:
    bpy.ops.wm.stl_import(filepath=str(root/f'{stem}_{name}.stl'))
    obj=bpy.context.object
    obj.name=name
    obj.data.materials.append(material(name,color))

bpy.ops.mesh.primitive_plane_add(size=1200, location=(0,0,-.08))
bpy.context.object.data.materials.append(material('Backdrop',(.56,.61,.69)))

def track(obj,point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()

def area(name,loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object
    light.name=name
    light.data.energy=power
    light.data.shape='DISK'
    light.data.size=size
    track(light,(0,0,0))

area('Soft key',(-80,-55,135),380000,125)
area('Fill',(70,25,110),100000,155)
area('Rim',(-20,100,75),85000,90)
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.26

bpy.ops.object.camera_add(location=(48,-102,150))
camera=bpy.context.object
track(camera,(0,1.5,0))
camera.data.type='ORTHO'
camera.data.ortho_scale=139
camera.data.clip_end=1600
scene.camera=camera
scene.render.engine='CYCLES'
scene.cycles.samples=48
scene.cycles.use_denoising=False
scene.render.resolution_x=1120
scene.render.resolution_y=1000
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(root/'Angled.png')
bpy.ops.render.render(write_still=True)
