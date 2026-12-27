import bpy,sys,json,os
from mathutils import Vector
for name,items,target,direction,span in json.load(sys.stdin):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=6
 sc.cycles.use_denoising=False
 sc.cycles.max_bounces=3
 sc.render.resolution_x=1560
 sc.render.resolution_y=1260
 sc.render.resolution_percentage=100
 sc.world=bpy.data.worlds.new('Studio')
 sc.world.use_nodes=True
 sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.74,.77,1)
 sc.render.film_transparent=True
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
 for vertices,faces,col in items:
  mesh=bpy.data.meshes.new('View')
  mesh.from_pydata(vertices,[],faces)
  mesh.update()
  ob=bpy.data.objects.new('View',mesh)
  sc.collection.objects.link(ob)
  mat=bpy.data.materials.new(col)
  mat.diffuse_color=[(int(col[i:i+2],16)/255)**2.2 for i in [0,2,4]]+[1]
  mat.roughness=.57
  ob.data.materials.append(mat)
  mod=ob.modifiers.new('edge light','BEVEL')
  mod.width=.22
  mod.segments=2
 target=Vector(target)
 bpy.ops.object.camera_add(location=target+Vector(direction).normalized()*550)
 cam=sc.camera=bpy.context.object
 cam.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO'
 cam.data.ortho_scale=span
 cam.data.clip_end=1800
 for loc,power in [((330,-380,530),3500000),((-300,220,310),2300000),((300,300,100),650000)]:
  bpy.ops.object.light_add(type='AREA',location=target+Vector(loc))
  ob=bpy.context.object
  ob.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
  ob.data.energy=power*.84
  ob.data.size=330
 sc.render.filepath=os.path.abspath('images/'+name+'.png')
 bpy.ops.render.render(write_still=True)
