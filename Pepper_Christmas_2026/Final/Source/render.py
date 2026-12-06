"""Render the exported print meshes in Blender 4.3 or later."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
# The rendered part order is the generation order in the model. Read colors
# and assignments from the shipped 3MF to avoid a second palette.
from zipfile import ZipFile
import xml.etree.ElementTree as ET
folder = Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else root/"export"
with ZipFile(folder/"Pepper_Christmas_2026_Final.3mf") as project:
    model = ET.fromstring(project.read("3D/3dmodel.model"))
    data = ET.fromstring(project.read("Metadata/model_settings.config"))
palette = [v.attrib["displaycolor"][:7] for v in model.findall(".//{*}base")]
parts = [{
    v.attrib["key"]: v.attrib["value"] for v in part.findall("metadata")
} for part in data.findall("./object/part")]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = .001
scene.unit_settings.length_unit = "MILLIMETERS"
ornament = bpy.data.collections.new("Pepper Ornament - 4 AMS parts")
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
meshes = {obj.attrib["name"]:obj for obj in model.findall("./{*}resources/{*}object")}
for part in parts:
    obj_xml = meshes[part["name"]]
    vertices = [tuple(float(v.attrib[c]) for c in "xyz") for v in obj_xml.findall(".//{*}vertex")]
    triangles = [tuple(int(t.attrib[c]) for c in ("v1","v2","v3"))
                 for t in obj_xml.findall(".//{*}triangle")]
    mesh = bpy.data.meshes.new(part["name"])
    mesh.from_pydata(vertices,[],triangles)
    mesh.update()
    obj = bpy.data.objects.new(part["name"],mesh)
    ornament.objects.link(obj)
    obj.data.materials.append(mats[int(part["extruder"])-1])
    for poly in mesh.polygons:
        poly.use_smooth = poly.normal.z > .32 and part["name"] in (
            "Pepper_Black_Fur","Pepper_White_Fur","Pepper_Eyes_And_Nose","Pepper_Paws")

bpy.ops.mesh.primitive_plane_add(size=800,location=(0,0,-.28))
bpy.context.object.data.materials.append(material("Spruce backdrop","#263B38",.92))
move_to_collection(bpy.context.object,preview)
scene.render.engine = "CYCLES"
scene.cycles.samples = 15
scene.cycles.adaptive_threshold = .075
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


area("Warm key",(-70,78,125),(0,4,0),332000,80,(1,.92,.82))
area("Soft fill",(67,-57,108),(0,2,0),122000,106,(.80,.91,1.0))
area("Edge light",(21,115,73),(0,12,0),125000,49,(1,.95,.88))
bpy.ops.object.camera_add()
camera=bpy.context.object
move_to_collection(camera,preview)
camera.data.type="ORTHO"
scene.camera=camera
scene.render.resolution_x=1450
scene.render.resolution_y=1450
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
for label,location,target,scale in (
    ("Front",(0,0,220),(0,0,0),119),
    ("45_Degree",(66,-88,110),(0,0,0),120),
):
    camera.location=location
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale=scale
    scene.render.filepath=str(folder/f"Pepper_Final_{label}.png")
    if label == "Front":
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
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/"Pepper_Christmas_2026_Final.blend"),compress=True)
    if "--scene-only" not in sys.argv:
        bpy.ops.render.render(write_still=True)
