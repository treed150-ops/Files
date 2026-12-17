from pathlib import Path
from dataclasses import dataclass
from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as ET
import numpy as np, manifold3d as m,trimesh,json,re
HERE=Path('.')
names='Black White Royal Gold Red Skin Blonde Brown Gray'.split()
palette=['#'+s for s in '141417 FFFAF4 0649CF FFCE09 E31926 F6AB70 FFC460 985320 494953'.split()]
@dataclass
class Item:
    name: str
    parts: list
    x: float
    y: float


NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
STUDIO = "http://schemas.bambulab.com/package/2021"


def el(parent, tag, **attributes):
    return ET.SubElement(parent, tag, {k: str(v) for k, v in attributes.items()})


def metadata(parent, **attributes):
    for key, value in attributes.items():
        el(parent, "metadata", key=key, value=value)


def xml(node):
    return ET.tostring(node, encoding="UTF-8", xml_declaration=True)


def transform(x=0, y=0):
    return f"1 0 0 0 1 0 0 0 1 {x:.5f} {y:.5f} 0"


def project(path, plates):
    model = ET.Element("model", {"xmlns": NS, "xmlns:BambuStudio": STUDIO,
                                 "xml:lang": "en-US", "unit": "millimeter"})
    el(model, "metadata", name="Application").text = "BambuStudio-02.09.02.62"
    el(model, "metadata", name="BambuStudio:3mfVersion").text = "1"
    resources = el(model, "resources")
    materials = el(resources, "basematerials", id=1)
    for name, color in zip(COLOR_NAMES, COLORS):
        el(materials, "base", name=name, displaycolor=color + "FF")
    build = el(model, "build")
    settings = ET.Element("config")
    assembly = ET.Element("assemble")
    object_id = 2

    for plate_index, (plate_name, items) in enumerate(plates):
        plate = el(settings, "plate")
        metadata(plate, plater_id=plate_index + 1, plater_name=plate_name, locked="false")
        # Bambu Studio's virtual plates are separated by 20% of bed width.
        dx = (plate_index % 2) * 307.2
        dy = -(plate_index // 2) * 307.2
        for item in items:
            object_settings = el(settings, "object", id=object_id)
            metadata(object_settings, name=item.name, extruder=item.parts[0][2] + 1)
            component_objects = []
            for label, mesh, color in item.parts:
                part_id = object_id + 1 + len(component_objects)
                component_objects.append(part_id)
                obj = el(resources, "object", id=part_id, type="model", pid=1, pindex=color)
                mesh_node = el(obj, "mesh")
                verts = el(mesh_node, "vertices")
                for x, y, z in mesh.vertices:
                    el(verts, "vertex", x=f"{x:.8f}", y=f"{y:.8f}", z=f"{z:.8f}")
                faces = el(mesh_node, "triangles")
                for v1, v2, v3 in mesh.faces:
                    el(faces, "triangle", v1=v1, v2=v2, v3=v3)
                part = el(object_settings, "part", id=part_id, subtype="normal_part")
                metadata(part, name=label, extruder=color + 1,
                         matrix="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
                el(part, "mesh_stat", face_count=len(mesh.faces), edges_fixed=0,
                   degenerate_facets=0, facets_removed=0, facets_reversed=0, backwards_edges=0)
            obj = el(resources, "object", id=object_id, type="model")
            components = el(obj, "components")
            for part_id in component_objects:
                el(components, "component", objectid=part_id, transform=transform())
            placement = transform(item.x + dx, item.y + dy)
            el(build, "item", objectid=object_id, transform=placement, printable=1)
            metadata(el(plate, "model_instance"), object_id=object_id, instance_id=0, identify_id=object_id)
            el(assembly, "assemble_item", object_id=object_id, instance_id=0,
               transform=placement, offset="0 0 0")
            object_id += len(component_objects) + 1
    settings.append(assembly)

    types = """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
<Default Extension="config" ContentType="application/octet-stream"/>
</Types>"""
    rels = """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""
    with ZipFile(HERE / path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("3D/3dmodel.model", xml(model))
        archive.writestr("Metadata/model_settings.config", xml(settings))
        archive.writestr("Metadata/project_settings.config", json.dumps(settings_data))
C=m.CrossSection
def disk(r):return C.circle(r,512)
def trim(s,a=.055):
 return C.compose([p for p in s.decompose() if p.area()>a])
def shape(s):return trim(s.offset(-.055).offset(.055).simplify(.018))
def get(key):
 return sum((paths[k] for k in key.split()),C())
paths={}
for e in ET.parse('art.svg').getroot():
 contours=[np.fromstring(p.replace('M',' ').replace(',',' '),sep=' ').reshape(-1,2)*[1,-1] for p in e.get('d').split('Z') if p.strip()]
 paths[e.get('id')]=C(contours,m.FillRule.EvenOdd)
# Change these two values to re-typeset the personalized areas.
NAME='Sydney'
NUMBER='21'
def typeset(text,font,box):
 from PIL import Image,ImageDraw,ImageFont
 import cv2
 f=ImageFont.truetype(font,220)
 im=Image.new('L',(5000,400))
 ImageDraw.Draw(im).text((20,0),text,font=f,fill=255,stroke_width=3)
 pic=np.asarray(im.crop(im.getbbox()))
 x,y,w,h=box
 paths=[(p.reshape(-1,2)/pic.shape[::-1]*[w,-h]+[x,y]) for p in cv2.findContours(pic,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0] if len(p)>2]
 return C(paths,m.FillRule.EvenOdd).simplify(.025)
if (NAME,NUMBER)!=('Sydney','21'):
 paths['Love_Sydney_21']=typeset('Love, '+NAME+' #'+NUMBER,'/usr/share/fonts/opentype/urw-base35/Z003-MediumItalic.otf',(-27,-36,54,8))
if NUMBER!='21':
 paths['Sydneynumber']=typeset(NUMBER,'/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf',(-39.4,-1.45,8.9,6.6))
def solid(s,z,t):
 return s.extrude(t-z).translate((0,0,z))
def mesh(v):
 assert v.status()==m.Error.NoError
 q=v.simplify(.0001).to_mesh()
 a=trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=True)
 print(a.is_volume,a.is_watertight,len(a.faces),sum(~a.nondegenerate_faces(height=1e-7)))
 if not a.is_volume:print(a.triangles[~a.nondegenerate_faces(height=1e-7)][:5]);a.update_faces(a.nondegenerate_faces(height=1e-7))
 assert a.is_volume and a.is_watertight
 return a
def save(label,parts,channels,diam=.2):
 global COLOR_NAMES,COLORS,settings_data
 COLOR_NAMES=[names[i] for i in channels];COLORS=[palette[i] for i in channels]
 settings_data=dict(filament_colour=COLORS,filament_type=['PLA']*len(channels),filament_settings_id=['Generic PLA']*len(channels),nozzle_diameter=[str(diam)],layer_height='0.1',initial_layer_print_height='0.1',wall_generator='arachne')
 group=[]
 for name,a,i in parts:
  group.append((name,a,channels.index(i) if i in channels else {1:3,2:2}[i]))
 project(label+'.3mf',[(label,[Item(label,group,128,128)])])
assembled=[]
Path('STL').mkdir(exist_ok=True)
def export(label,data,slots,z,diam=.2):
 parts=[]
 for i,v in data.items():
  n=label+'_'+names[i]
  print(n,flush=True)
  a=mesh(v)
  a.export('STL/'+n+'.stl')
  parts.append((n,a,i))
  if z!=None:
   b=a.copy()
   if label.startswith('01'):b.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
   b.apply_translation([0,0,z])
   assembled.append((n,b,i))
 save(label,parts,slots,diam)
hole=C.circle(7.65,192)
for name,base,centers,z in [('00_Fit_04',disk(11.5),[(0,0)],None),('01_Back_04',disk(60),[(0,41),(41,0),(0,-41),(-41,0)],3.2)]:
 v=solid(base,0,3.2) if z==None else solid(base,0,2.95)+m.Manifold.cylinder(.25,60,59.8,512).translate((0,0,2.95))
 for p in centers:v-=solid(hole.translate(p),1.1,3.4)
 export(name,{0:v},[0],z,.4)
S,D=get('Sydney'),get('Dad')
socket=(S+D).offset(.18).simplify(.014)
field=disk(55.15)
rim=disk(60)-field
B=get('ribbon')
crest=get('crest')
base=get('grass ribbon crest flight ball Love_Sydney_21 flashes plate')+rim
base=(shape(base-socket)^disk(59))+rim
red=shape((get('seams')-socket)-base)
leather=get('leather')
thread=shape(get('thread')^leather)
def cord(points):
 return sum((C.batch_hull([C.circle(.225,14).translate(a),C.circle(.225,14).translate(b)]) for a,b in zip(points,points[1:])),C())
def arc(u):return (u,1.63+.245*u*u)
st=cord([arc(u) for u in np.linspace(-1.75,1.75,21)])
for u in np.arange(-1.5,1.6,.75):
 a,b=arc(u)
 st+=cord([(a-.22,b+.38),(a,b),(a+.18,b-.38)])
thread=(st+st.rotate(180)).translate((6.84,9.19)).simplify(.012)^leather.offset(-.06)
foundation=base-leather
white=shape((get('type message home flight')-get('ball'))^foundation)
blue=shape(((get('ring')-get('edge')-B-crest)+(B-get('panel'))+get('athletic flashes'))^foundation)
gold=shape((get('swoosh')^foundation)-white-blue)
# Raised foreground, nested blue stripes on white
speed=shape(get('speed')^white)
blue=trim(shape(blue-white)-white.offset(.003))
face={0:solid(disk(60),0,.5)+solid(disk(60)-disk(58.5),.5,.8)+solid(foundation,.8,1.2),
3:solid(disk(58.5)-socket,.5,.8)+solid(leather-thread,.8,1.2)+solid(gold,1.2,1.7),
4:solid(red+thread,.8,1.2),
1:solid(white,1.2,1.8),
2:solid(blue,1.2,1.6)+solid(speed,1.8,2.1)}
export('02_Face_02',face,[0,2,3,4],3.2)
for label,k,P,slots in [('03_Sydney_02','Sydney',S,[0,5,6,7]),('04_Dad_02','Dad',D,[0,5,8,7])]:
 def part(a):return shape(get(k+a)^P.offset(-.12))
 skin=part('skin')
 mitt=shape(part('mitt')-skin)
 data={5:solid(skin,.9,1.6),7:solid(mitt,.9,1.3)}
 black=solid(P,0,.9)
 if k=='Sydney':
  hair=shape(part('hair')-skin-mitt)
  white=shape((part('trim')+part('number'))-hair-skin-mitt)-hair-skin-mitt
  shirt=shape(part('shirt')-white-hair-skin-mitt)-white-hair-skin-mitt
  black+=solid((white+shirt).offset(.025).offset(-.025)-skin-mitt-hair,.9,1.3)
  data.update({6:solid(hair,.9,1.3),2:solid(shirt,1.3,1.7),1:solid(white,1.3,1.9)})
 else:data[8]=solid(shape(part('shorts')-skin-mitt)-skin-mitt,.9,1.4)
 export(label,{0:black,**data},slots,3.7)
save('Assembled',assembled,list(range(9)))
