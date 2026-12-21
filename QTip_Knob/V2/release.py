import trimesh as t,numpy as np,zipfile as z,json,re,io,pymeshlab as ml
from pathlib import Path
from lxml import etree as E
def get(n):
 m=t.load('/tmp/'+n+'.stl')
 return m.apply_translation(-np.r_[m.bounds[:,:2].mean(axis=0),m.bounds[0,2]])
L,K,G,S,P=map(get,['lid','knob','grain','socket','gauge'])
P.apply_transform(t.transformations.rotation_matrix(np.pi,[1,0,0])).apply_translation([0,0,4.7])
P.apply_translation([26,0,0])
for name,m,count in [('Wood_Grain_Lid_V2',L,1),('Smooth_Knob_V2',K,1),('Wood_Grain_Test_Coupon',G,1),('Knob_Fit_Test_Coupon',S+P,2)]:
 path=name+'.stl';m.export(path);a=t.load(path)
 assert a.is_volume and a.body_count==count and a.euler_number==2*count
 ms=ml.MeshSet();ms.load_new_mesh(path);ms.compute_selection_by_self_intersections_per_face()
 print(name,a.extents,a.body_count,ms.current_mesh().selected_face_number(),flush=True)
 assert not ms.current_mesh().selected_face_number()
for m in (L,t.load('../Lid_with_knob.3mf').to_geometry()):
 for h in [0.12,1,2,2.16,2.4,3]:
  b=m.section([0,0,1],[0,0,h]);print(h,b.bounds[:,:2].round(5).tolist())
cfg=dict(printer_settings_id='Bambu Lab P2S 0.4 nozzle',printer_model='Bambu Lab P2S',printer_variant='0.4',nozzle_diameter=['0.4'],printable_area=['0x0','256x0','256x256','0x256'],printable_height='256',filament_settings_id=['Bambu PLA Basic @BBL P2S'],filament_type=['PLA'],filament_colour=['#BC824B'],print_settings_id='0.12mm High Quality @BBL P2S',layer_height='0.12',initial_layer_print_height='0.20',wall_loops='3',top_shell_layers='6',bottom_shell_layers='5',sparse_infill_density='18%',sparse_infill_pattern='gyroid',enable_support='1',support_type='normal(auto)',support_on_build_plate_only='1',support_threshold_angle='30',support_top_z_distance='0.2',support_object_xy_distance='0.35',support_interface_top_layers='3',support_interface_spacing='0.2',support_style='snug',brim_type='no_brim',enable_prime_tower='0')
def meta(**kw):return ''.join(f'<metadata key="{k}" value="{v}"/>' for k,v in kw.items())
def pack(filename,parts,plates):
 head='<?xml version="1.0" encoding="UTF-8"?>'
 doc=head+'<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
 if plates:doc+='<metadata name="Application">BambuStudio-02.05.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata>'
 doc+='<resources>';items='';config=head+'<config>'
 for i,(name,m,x,y,h) in enumerate(parts,1):
  doc+=f'<object id="{i}" type="model" name="{name}"><mesh><vertices>'
  doc+=''.join('<vertex x="%.9g" y="%.9g" z="%.9g"/>'%tuple(p) for p in m.vertices)
  doc+='</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in m.faces)+'</triangles></mesh></object>'
  items+=f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} {h}" printable="1"/>'
  config+=f'<object id="{i}">'+meta(name=name,extruder=1)+'</object>'
 doc+='</resources><build>'+items+'</build></model>'
 for j,(title,ids) in enumerate(plates,1):
  config+='<plate>'+meta(plater_id=j,plater_name=title,locked='false')+''.join('<model_instance>'+meta(object_id=i,instance_id=0,identify_id=i)+'</model_instance>' for i in ids)+'</plate>'
 with z.ZipFile(filename,'w',z.ZIP_DEFLATED) as out:
  with z.ZipFile('../Lid_with_knob.3mf') as src:
   for f in ['[Content_Types].xml','_rels/.rels']:out.writestr(f,src.read(f).replace(b"</Types>",b'<Default Extension="config" ContentType="application/octet-stream"/></Types>') if plates else src.read(f))
  out.writestr('3D/3dmodel.model',doc)
  if plates:
   out.writestr('Metadata/model_settings.config',config+'</config>')
   out.writestr('Metadata/project_settings.config',json.dumps(cfg,indent=2))
 del doc
 a=t.load(filename);assert len(a.geometry)==len(parts)
 for m in a.dump():
  _,orig,x,y,h=min(parts,key=lambda p:np.linalg.norm(p[1].extents-m.extents))
  print(filename,m.bounds.round(4).tolist(),flush=True)
  assert m.is_volume and m.body_count==1 and np.allclose(m.bounds,orig.bounds+[x,y,h],atol=.00001)
pack('Wood_Lid_Assembled_V2.3mf',[('Lid',L,0,0,0),('Knob',K,0,0,5.964)],[])
pack('Wood_Lid_P2S_Print_Plates_V2.3mf',[('Grain',G,103,128,0),('Socket',S,140,128,0),('Peg',P,140,128,0),('Lid',L,409.2,128,0),('Knob',K,474.2,128,0)],[('Test coupons',[1,2,3]),('Lid and knob',[4,5])])
