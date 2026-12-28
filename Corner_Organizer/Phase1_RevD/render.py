import bpy as b,json,mathutils as mu
V=mu.Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=False;s.cycles.max_bounces=3
s.world=b.data.worlds.new('studio');s.world.color=(.48,.51,.55)
def mat(name,c):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.33
 if name=='gold':p.inputs['Metallic'].default_value=.75
 return m
M={n:mat(n,c) for n,c in dict(ink=(.014,.017,.021),graph=(.09,.12,.14),sage=(.08,.28,.23),ivory=(.68,.49,.32),amber=(.23,.055,.014),milk=(.73,.75,.7),paper=(.85,.79,.66),gold=(.64,.34,.13)).items()}
objs=[]
for g,v,f,c,w in json.load(open('/tmp/revD.json')):
 m=b.data.meshes.new(g);m.from_pydata(v,[],f);m.update()
 o=b.data.objects.new(g,m);s.collection.objects.link(o);objs.append((g,o));m.materials.append(M[c])
 for p in m.polygons:p.use_smooth=True
 a=o.modifiers.new('soft','BEVEL');a.width=w;a.segments=3;a.limit_method='ANGLE';o.modifiers.new('normals','WEIGHTED_NORMAL')
b.ops.mesh.primitive_plane_add(size=10000);floor=b.context.object;floor.data.materials.append(mat('floor',(.71,.73,.72)))
def aim(o,t):o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
for l,p,size in [((520,-300,880),5600000,520),((-300,540,500),3000000,360),((400,500,650),2000000,430)]:
 b.ops.object.light_add(type='AREA',location=l);o=b.context.object;o.data.energy=p;o.data.size=size;aim(o,(80,80,240))
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.clip_end=10000
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
for name,d,h,t in [('Angle',(.48,1,.42),660,(88,88,211)),('Stocked',(1,.78,.32),660,(88,88,255)),('Front',(1,1,.001),500,(90,90,217)),('Rear',(-1,-.45,.24),530,(90,90,217)),('Top',(.001,.001,1),320,(75,75,385)),('Base',(.35,.55,-1),332,(83,83,20)),('Joint',(.65,1,.54),100,(185,21,515)),('Exploded',(.56,1,.42),866,(90,90,369))]:
 if name in ['Stocked','Base','Joint']:continue
 if name=='Joint':d=(.7,1,.22);t=(166,91,410);h=130
 if name=='Base':d=(.48,-1,-.56);t=(155,5,23);h=48
 if name=='Angle':d=(.32,1,.55)
 wide=name in ['Base','Top','Joint'];floor.hide_render=wide
 for g,o in objs:
  o.hide_render=name=='Base' and g not in ['s0','r0','u0','p0']
  o.location=(0,0,0)
  if name=='Base':
   if g=='r0':o.location.z=14
   if g=='u0':o.location=(0,7,-6)
  if name=='Exploded':
   i=int(g[-1]) if g[-1].isdigit() else 0
   o.location=(0,38 if g.startswith('k') else 0,dict(p=0,s=38,l=66,r=105,k=80,c=350,u=25)[g[0]]+i*100)
 cam.data.type='ORTHO';cam.data.ortho_scale=h;cam.location=V(t)+V(d).normalized()*1500;aim(cam,t)
 if name in ['Angle','Stocked']:
  cam.data.type='PERSP';cam.data.lens=68 if name=='Stocked' else 95
 s.render.resolution_x=920 if wide else 736;s.render.resolution_y=920 if wide else 1136
 s.render.filepath=name+'.jpg';b.ops.render.render(write_still=True)
