"""Bambu multi-plate 3MF, including local mesh resources and plate membership."""
import xml.etree.ElementTree as E
from zipfile import ZipFile,ZIP_DEFLATED
import math,json
from itertools import combinations
sub=E.SubElement
def meta(node,**kw):
 for k,v in kw.items():sub(node,'metadata',key=k,value=str(v))
def xml(node):return E.tostring(node,encoding='utf-8',xml_declaration=True)
def projects(parts,plates,filename=None):
 for filename,plan in ([(filename,plates)] if filename else [('Ornament80',plates),('Coupons_V2',plates[:1])]):
  root=E.Element('model',unit='millimeter',xmlns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02',**{'xmlns:BambuStudio':'http://schemas.bambulab.com/package/2021'})
  for k,v in [('Application','BambuStudio-02.09.01.70'),('BambuStudio:3mfVersion','1'),('Title',filename)]:
   sub(root,'metadata',name=k).text=v
  resources=sub(root,'resources')
  build=sub(root,'build')
  cfg=E.Element('config')
  assembly=E.Element('assemble')
  idx=0
  cols=math.ceil(math.sqrt(len(plan)))
  for p,(label,items) in enumerate(plan):
   plate=E.Element('plate')
   meta(plate,plater_id=p+1,plater_name=label,locked='false',filament_map_mode='Auto For Flush',filament_maps=1,filament_volume_maps=0)
   boxes=[]
   for key,x,y in items:
    a=parts[key]
    w,h,z=a.extents
    assert min(x-w/2,256-x-w/2,y-h/2,256-y-h/2)>5
    boxes.append((x,y,w,h))
    idx+=2
    i,j=str(idx-1),str(idx)
    mesh=sub(sub(resources,'object',id=i,type='model'),'mesh')
    vertices=sub(mesh,'vertices')
    for vx,vy,vz in a.vertices:sub(vertices,'vertex',x=str(float(vx)),y=str(float(vy)),z=str(float(vz)))
    triangles=sub(mesh,'triangles')
    for f,g,h1 in a.faces:sub(triangles,'triangle',v1=str(f),v2=str(g),v3=str(h1))
    sub(sub(sub(resources,'object',id=j,type='model',name=key),'components'),'component',objectid=i)
    mat=f'1 0 0 0 1 0 0 0 1 {x+307.2*(p%cols):.4f} {y-307.2*(p//cols):.4f} 0'
    sub(build,'item',objectid=j,transform=mat,printable='1')
    obj=sub(cfg,'object',id=j)
    meta(obj,name=key,extruder=1)
    sub(obj,'metadata',face_count=str(len(a.faces)))
    meta(sub(obj,'part',id=i,subtype='normal_part'),name=key,matrix='1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')
    meta(sub(plate,'model_instance'),object_id=j,instance_id=0,identify_id=idx+100)
    sub(assembly,'assemble_item',object_id=j,instance_id='0',transform=mat,offset='0 0 0')
   for (x,y,w,h),(u,v,b,d) in combinations(boxes,2):
    assert abs(x-u)>(w+b)/2+2 or abs(y-v)>(h+d)/2+2
   cfg.append(plate)
  cfg.append(assembly)
  with ZipFile(filename+'.3mf','w',ZIP_DEFLATED) as out:
   out.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/octet-stream"/></Types>')
   out.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
   out.writestr('3D/3dmodel.model',xml(root))
   out.writestr('Metadata/model_settings.config',xml(cfg))
   out.write('P2S.json','Metadata/project_settings.config')
  with ZipFile(filename+'.3mf') as z:
   assert not z.testzip()
   assert len(E.fromstring(z.read('Metadata/model_settings.config')).findall('plate'))==len(plan)
   assert len(E.fromstring(z.read('3D/3dmodel.model')).findall('.//{*}item'))==idx//2
