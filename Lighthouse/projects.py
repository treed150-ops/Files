from p2s_profile import profile
from pathlib import Path
import json,zipfile,trimesh as tm,numpy as np,xml.etree.ElementTree as ET
D=json.load(open('geometry.json'))
names=['White','Light blue','Forest green','Christmas red','Medium gray','Brown','Black','Golden yellow']
hexes=['#FAFAF8','#9BC9F0','#13652B','#DD0E1D','#777883','#754023','#222028','#FFC22A']
plates=[('Landscape',[0,1,4,2],[(0,128,123)]),('Architecture',[5,6,7,0],[(1,128,149),(2,128,102)]),('Christmas_Decorations',[2,3,5,0],[(8,128,125),(3,68,38),(4,98,38),(5,132,38),(6,163,38),(7,186,38)])]
files=['Plate_'+str(i+1)+'_'+p[0]+'.3mf' for i,p in enumerate(plates)]
identity='1 0 0 0 1 0 0 0 1 '
def meta(o,k,v):ET.SubElement(o,'metadata',key=k,value=str(v))
def generate(file,subset,pal):
 cfg=ET.Element('config');build=ET.Element('build');lst=[];serial=0
 settings=dict(print_settings_id='0.12mm High Quality @BBL P2S',printer_model='Bambu Lab P2S',printer_settings_id='Bambu Lab P2S 0.4 nozzle',nozzle_diameter=['0.4'],curr_bed_type='Textured PEI Plate',filament_colour=[hexes[k] for k in pal],filament_type=['PLA']*len(pal),filament_settings_id=['Bambu PLA Basic @BBL P2S']*len(pal),layer_height='0.12',initial_layer_print_height='0.2',wall_generator='arachne',wall_loops='3',top_shell_layers='5',bottom_shell_layers='4',sparse_infill_density='15%',sparse_infill_pattern='gyroid',outer_wall_speed='40',top_surface_speed='35',small_perimeter_speed='50%',enable_support='0',ironing_type='no ironing',enable_prime_tower='1',flush_into_infill='0',flush_into_support='0',wipe_tower_x=['10']*len(subset),wipe_tower_y=['182']*len(subset))
 with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as archive:
  archive.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/octet-stream"/></Types>')
  archive.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  with archive.open('3D/3dmodel.model','w',force_zip64=True) as fd:
   def put(s):fd.write(s.encode())
   put('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"><metadata name="Application">BambuStudio-02.09.02.65</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><metadata name="Title">Christmas Lighthouse</metadata><resources><basematerials id="900">')
   for k in pal:put(f'<base name="{names[k]}" displaycolor="{hexes[k]}"/>')
   put('</basematerials>')
   for j,p in enumerate(subset):
    label,slots,layout=plates[p]
    plate=ET.Element('plate');lst.append(plate);meta(plate,'plater_id',j+1);meta(plate,'plater_name',label);meta(plate,'locked','false')
    boxes=[]
    for idx,x,y in layout:
     key=list(D)[idx];o=100+idx
     obj=ET.SubElement(cfg,'object',id=str(o));meta(obj,'name',key);meta(obj,'extruder',pal.index(next(iter(D[key]['colors'].values()))[0])+1)
     links=''
     bounds=tm.load_mesh('Components/'+key+'.stl',process=False).bounds
     center=bounds.mean(0);ext=(bounds[1]-bounds[0])/2
     pos=np.array([x,y,ext[2]])
     a,b=(pos-ext)[:2],(pos+ext)[:2]
     assert min(a)>0 and max(b)<256 and all(np.any((b<l)|(a>r)) for l,r in boxes)
     boxes.append((a,b))
     for col,(mat,vol) in D[key]['colors'].items():
      assert mat in slots
      serial+=1;mid=pal.index(mat)
      part=ET.SubElement(obj,'part',id=str(serial),subtype='normal_part');meta(part,'name',col);meta(part,'extruder',mid+1)
      t=tm.load_mesh('Colors/'+key+'_'+col+'.stl')
      assert t.is_volume
      put(f'<object id="{serial}" type="model" name="{col}" pid="900" pindex="{mid}"><mesh><vertices>')
      put(''.join('<vertex x="%.5f" y="%.5f" z="%.6f"/>'%tuple(v) for v in t.vertices-center))
      put('</vertices><triangles>')
      put(''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in t.faces))
      put('</triangles></mesh></object>')
      links+=f'<component objectid="{serial}"/>'
     put(f'<object id="{o}" type="model" name="{key}"><components>{links}</components></object>')
     pos+=np.array([j%2*307.2,-(j//2)*307.2,0])
     ET.SubElement(build,'item',objectid=str(o),transform=identity+' '.join('%.6f'%f for f in pos),printable='1')
     inst=ET.SubElement(plate,'model_instance');meta(inst,'object_id',o);meta(inst,'instance_id',0);meta(inst,'identify_id',1000+idx)
   put('</resources>'+ET.tostring(build,encoding='unicode')+'</model>')
  cfg.extend(lst)
  archive.writestr('Metadata/model_settings.config',ET.tostring(cfg))
  archive.writestr('Metadata/project_settings.config',json.dumps(profile(settings,pal),indent=2))
 print(file,serial,flush=True)
if __name__=='__main__':
 for i in [1,0,2]:p=plates[i];generate(files[i],[i],p[1])
 generate('Christmas_Lighthouse_Ornament.3mf',[0,1,2],list(range(8)))
