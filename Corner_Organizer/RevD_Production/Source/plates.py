import numpy as np,trimesh as tm,zipfile,json,io
from pathlib import Path
from PIL import Image,ImageDraw
import xml.etree.ElementTree as ET
parts={p.stem:tm.load(p) for p in Path('STL').glob('*.stl')}
plates={'01_Deck':[('Deck',128,128)],'02_Upper':[('Upper',128,128)],'03_Lower':[('Lower',128,128)],'04_Posts':[('Post',x,y) for x in [68,128,188] for y in [95,161]],'05_Hardware':[(n,48+32*i,198) for i,n in enumerate(['Foot']*3+['Cap']*3)]+[('Pin',53+50*(i%4),142+14*(i//4)) for i in range(12)]+[('Clip',53+30*(i%6),47+21*(i//6)) for i in range(24)],'06_Wall':[('WallCollar',128,128)],'Test_6clips':[('Clip',78+20*i,128) for i in range(6)]}
base={'printer_model':'Bambu Lab P2S','printer_settings_id':'Bambu Lab P2S 0.6 nozzle','nozzle_diameter':['0.6'],'nozzle_type':'hardened_steel','curr_bed_type':'Textured PEI Plate','printable_area':['0x0','256x0','256x256','0x256'],'printable_height':'256','filament_type':['PETG'],'filament_colour':['#101010'],'filament_diameter':['1.75'],'filament_density':['1.27'],'filament_settings_id':['Generic PETG @BBL P2S'],'print_settings_id':'0.24mm Balanced Quality @BBL P2S 0.6 nozzle','layer_height':'0.24','initial_layer_print_height':'0.24','wall_loops':'5','top_shell_layers':'5','bottom_shell_layers':'5','sparse_infill_density':'25%','sparse_infill_pattern':'gyroid','enable_support':'0','enable_prime_tower':'0','print_sequence':'by layer','brim_object_gap':'0.15','xy_hole_compensation':'0','xy_contour_compensation':'0'}
from presets import settings
base={**settings(),**base}
base.update(filament_self_index=["1"]*3,filament_ids=[base.pop("filament_id")],filament_map=["1"])
ctype='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'+''.join(f'<Default Extension="{e}" ContentType="{t}"/>' for e,t in [('rels','application/vnd.openxmlformats-package.relationships+xml'),('model','application/vnd.ms-package.3dmanufacturing-3dmodel+xml'),('png','image/png'),('config','application/octet-stream')])+'</Types>'
rels='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="r1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/><Relationship Target="/Metadata/plate_1.png" Id="r2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/></Relationships>'
def meta(k,v):return f'<metadata key="{k}" value="{v}"/>'
for (label,layout),brim in zip(plates.items(),[8,8,8,10,0,4,0]):
 opts=dict(base,brim_type='outer_only' if brim else 'no_brim',brim_width=str(brim))
 if label=="01_Deck":opts.update(detect_floating_vertical_shell="0")
 if label.startswith(("02","03")):opts.update(enable_support="1",support_type="normal(auto)",support_threshold_angle="25",support_on_build_plate_only="1",support_top_z_distance="0.24",support_object_xy_distance="0.45")
 res=[];build=[];conf=[];inst=[];bounds=[];mass=0
 im=Image.new('RGB',(768,768),'#e4efee');d=ImageDraw.Draw(im)
 for i,(n,x,y) in enumerate(layout,1):
  a=parts[n];lo,hi=a.bounds+[x,y,0]
  assert min(lo[:2])>brim and max(hi[:2])+brim<256 and hi[2]<256 and abs(lo[2])<1e-6,(n,lo,hi)
  for l,h in bounds:assert any((np.maximum(l,lo)-np.minimum(h,hi))[:2]>2*brim)
  bounds.append((lo,hi))
  mass+=a.volume*.00127*dict(Deck=.72,Post=.69,WallCollar=.85).get(n,1)
  for tri in a.triangles[:,:,:2]:
   d.polygon([(3*(x+u),3*(256-y-v)) for u,v in tri],fill='#142a35')
  V=''.join(f'<vertex x="{u}" y="{v}" z="{w}"/>' for u,v,w in a.vertices)
  F=''.join(f'<triangle v1="{u}" v2="{v}" v3="{w}"/>' for u,v,w in a.faces)
  res.append(f'<object id="{i}" type="model" name="{n}"><mesh><vertices>{V}</vertices><triangles>{F}</triangles></mesh></object>')
  build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0" printable="1"/>')
  conf.append(f'<object id="{i}">'+meta('name',n)+meta('extruder',1)+f'<part id="{i}" subtype="normal_part">'+meta('name',n)+meta('matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')+'</part></object>')
  inst.append('<model_instance>'+meta('object_id',i)+meta('instance_id',0)+meta('identify_id',i+100)+'</model_instance>')
 model='<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"><metadata name="Application">BambuStudio-02.03.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>'+''.join(res)+'</resources><build>'+''.join(build)+'</build></model>'
 settings='<config>'+''.join(conf)+'<plate>'+meta('plater_id',1)+meta('plater_name',label)+meta('locked','false')+meta('thumbnail_file','Metadata/plate_1.png')+''.join(inst)+'</plate></config>'
 path='Plates/'+label+'.3mf';buf=io.BytesIO();im.save(buf,'PNG')
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for name,data in [('3D/3dmodel.model',model),('Metadata/project_settings.config',json.dumps(opts)),('Metadata/model_settings.config',settings),('Metadata/plate_1.png',buf.getvalue()),('[Content_Types].xml',ctype),('_rels/.rels',rels)]:z.writestr(name,data)
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  ET.fromstring(z.read('Metadata/model_settings.config'))
 scene=tm.load_scene(path)
 assert len(scene.geometry)==len(layout) and all(t.is_volume for t in scene.geometry.values())
 assert np.allclose(scene.bounds,[np.min([l for l,h in bounds],0),np.max([h for l,h in bounds],0)])
 print(label,len(layout),round(mass,2),'g, brim',brim,'mm, envelope',scene.extents.round(2))
