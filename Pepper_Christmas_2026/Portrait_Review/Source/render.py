"""Render the actual review meshes in Blender 4.3 or later."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

import json
import numpy as np

root = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
folder = Path(args[0]) if args else root/"draft"
quick = "--quick" in args
settings = json.loads((folder/"preview_materials.json").read_text())
palette = settings["colors"]
parts = settings["parts"]
mesh_data = np.load(folder/"preview_mesh.npz")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = .001
scene.unit_settings.length_unit = "MILLIMETERS"
ornament = bpy.data.collections.new("Pepper Ornament - 16 print parts")
scene.collection.children.link(ornament)
preview = bpy.data.collections.new("Preview Lighting and Camera")
scene.collection.children.link(preview)


def move_to_collection(obj, collection):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    collection.objects.link(obj)


def srgb(v):
    return v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4


def material(name, hexcode, roughness, texture=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    rgba = tuple(srgb(int(hexcode[i:i+2],16)/255) for i in (1,3,5))+(1.0,)
    mat.diffuse_color = rgba
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = .23
    if texture:
        nodes = mat.node_tree.nodes
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 9.0
        noise.inputs["Detail"].default_value = 2.0
        coords = nodes.new("ShaderNodeTexCoord")
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .17
        bump.inputs["Distance"].default_value = .035
        links = mat.node_tree.links
        links.new(coords.outputs["Object"],noise.inputs["Vector"])
        links.new(noise.outputs["Fac"],bump.inputs["Height"])
        links.new(bump.outputs["Normal"],bsdf.inputs["Normal"])
    return mat


mats = [material(name,color,rough,True) for name,color,rough in
        zip(("White PLA","Black PLA","Red PLA","Green PLA"),palette,(.57,.46,.44,.56))]
curved = {
    "Pepper_Black_Fur","Pepper_White_Fur","Pepper_Eyes_And_Nose","Pepper_Paws",
    "Red_Bow","Green_Christmas_Trees","White_Snow_Details","Red_Nameplate_Border",
}
for name,slot in parts.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(mesh_data[name+"_vertices"].tolist(),[],
                     mesh_data[name+"_triangles"].tolist())
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    ornament.objects.link(obj)
    obj.data.materials.append(mats[slot])
    if name in curved:
        for poly in mesh.polygons:
            poly.use_smooth = poly.normal.z > .27
        mesh.set_sharp_from_angle(angle=1.02)

bpy.ops.mesh.primitive_plane_add(size=800,location=(0,0,-.28))
bpy.context.object.data.materials.append(material("Spruce backdrop","#263B38",.92))
move_to_collection(bpy.context.object,preview)
scene.render.engine = "CYCLES"
scene.cycles.samples = 5 if quick else 20
scene.cycles.adaptive_threshold = .09
scene.cycles.use_denoising = False
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.68,.76,.82,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .34
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"


def area(name,location,target,power,size,color):
    lamp = bpy.data.lights.new(name,"AREA")
    lamp.energy = power
    lamp.shape = "DISK"
    lamp.size = size
    lamp.color = color
    obj = bpy.data.objects.new(name,lamp)
    preview.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


area("Warm key",(-62,65,85),(0,4,0),230000,58,(1,.93,.85))
area("Soft fill",(67,-57,108),(0,2,0),95000,93,(.85,.93,1.0))
area("Edge light",(21,115,73),(0,12,0),125000,49,(1,.95,.88))
bpy.ops.object.camera_add()
camera=bpy.context.object
move_to_collection(camera,preview)
camera.data.type="ORTHO"
scene.camera=camera
scene.render.resolution_x=700 if quick else 1600
scene.render.resolution_y=700 if quick else 1600
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
for label,location,target,scale in (
    ("Front",(0,3.25,220),(0,3.25,0),119),
    ("45_Degree",(90,-118,148.9966442575),(0,2,0),119),
):
    camera.location=location
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale=scale
    scene.render.filepath=str(folder/f"Pepper_Review_{label}{'_draft' if quick else ''}.png")
    if label == "Front" and not quick:
        for obj in preview.objects:
            obj.hide_set(True)
        bpy.ops.object.select_all(action="DESELECT")
        for screen in bpy.data.screens:
            for editor in screen.areas:
                if editor.type == "VIEW_3D":
                    space = editor.spaces.active
                    space.region_3d.view_perspective = "ORTHO"
                    space.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
                    space.region_3d.view_location = (0,3.25,0)
                    space.region_3d.view_distance = 133
                    space.shading.color_type = "MATERIAL"
                    space.overlay.show_floor = False
                    space.overlay.show_axis_x = False
                    space.overlay.show_axis_y = False
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/"Pepper_Portrait_Review.blend"),compress=True)
    if "--scene-only" not in sys.argv:
        bpy.ops.render.render(write_still=True)
