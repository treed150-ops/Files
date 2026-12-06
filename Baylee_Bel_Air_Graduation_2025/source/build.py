"""Generate the flat-backed ornament and registered four-color exports from closed paths."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import manifold3d as md
import numpy as np
from PIL import Image, ImageDraw
from shapely import affinity, make_valid, set_precision
from shapely.geometry import Point, Polygon, GeometryCollection
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import trimesh

HERE = Path(__file__).resolve().parent
PALETTE = ['#FAFAF8','#0B1C39','#CE202A','#A4A6AB']
COLORS = ['White','Navy_Blue','Red','Gray']
EMPTY = GeometryCollection()

def polygons(g):
    if g.geom_type == 'Polygon':
        if not g.is_empty:
            yield g
    elif hasattr(g,'geoms'):
        for h in g.geoms:
            yield from polygons(h)

def fixed(g):
    return set_precision(unary_union(list(polygons(make_valid(g)))), .0005)

def parse_path(d):
    paths = [Polygon([tuple(map(float,p.split(','))) for p in re.findall(r'[\d.-]+,[\d.-]+', s)])
             for s in d.split('Z') if s.strip()]
    shape = EMPTY
    for p in paths:
        shape = shape.symmetric_difference(make_valid(p))
    return shape

def fill_holes(g):
    return unary_union([Polygon(p.exterior) for p in polygons(g)])

def read_art(diameter):
    result={}
    for p in ET.parse(HERE/'traced_paths.svg').getroot():
        g=parse_path(p.get('d'))
        g=affinity.translate(g,-607,-684)
        g=affinity.scale(g,diameter/1068,-diameter/1098,origin=(0,0))
        result[p.get('id')]=fixed(g)
    return result

def vector_text(label, font_path, bounds, width):
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen

    class OutlinePen(BasePen):
        def __init__(self, glyphs):
            super().__init__(glyphs)
            self.rings=[]
        def _moveTo(self,p): self.ring=[p]
        def _lineTo(self,p): self.ring.append(p)
        def _qCurveToOne(self,b,c):
            a=np.array(self._getCurrentPoint())
            b=np.asarray(b)
            c=np.asarray(c)
            self.ring.extend((1-t)**2*a+2*t*(1-t)*b+t*t*c for t in np.linspace(0,1,17)[1:])
        def _curveToOne(self,b,c,d):
            a=np.array(self._getCurrentPoint())
            b,c,d=map(np.asarray,(b,c,d))
            self.ring.extend((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d for t in np.linspace(0,1,25)[1:])
        def _closePath(self):
            if len(self.ring)>2: self.rings.append(Polygon(self.ring))
        def _endPath(self): self._closePath()

    font=TTFont(font_path)
    glyphs=font.getGlyphSet()
    cmap=font.getBestCmap()
    advance=0
    parts=[]
    for char in label:
        glyph=glyphs[cmap[ord(char)]]
        pen=OutlinePen(glyphs)
        glyph.draw(pen)
        region=EMPTY
        for ring in pen.rings:
            region=region.symmetric_difference(make_valid(ring))
        parts.append(affinity.translate(region,advance))
        advance+=glyph.width*width
    region=unary_union(parts)
    x0,y0,x1,y1=region.bounds
    left,bottom,right,top=bounds
    region=affinity.scale(affinity.translate(region,-x0,-y0),
                          (right-left)/(x1-x0),(top-bottom)/(y1-y0),origin=(0,0))
    return fixed(affinity.translate(region,left,bottom).buffer(.19))

def varsity_year(year, bounds):
    """Draw substitute years with chamfered block digits and no font dependency."""
    left,bottom,right,top=bounds
    cell=(right-left)/4
    uses={
        '0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg',
        '5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg',
    }
    segments={
        'a':[(0,9.7),(.85,10.5),(4.65,10.5),(5.5,9.7),(4.35,8.8),(1.15,8.8)],
        'b':[(4.05,9.6),(5.5,9.7),(5.5,5.85),(4.1,4.9)],
        'c':[(4.1,5.7),(5.5,4.9),(5.5,.8),(4.05,.9)],
        'd':[(0,.8),(.95,1.65),(4.55,1.65),(5.5,.8),(4.65,0),(.85,0)],
        'e':[(0,.8),(0,4.9),(1.45,5.7),(1.45,.9)],
        'f':[(0,5.85),(0,9.7),(1.45,9.6),(1.45,4.9)],
        'g':[(0,5.33),(.85,6.15),(4.65,6.15),(5.5,5.33),(4.65,4.5),(.85,4.5)]
    }
    digits=[]
    for i,digit in enumerate(year):
        g=unary_union([Polygon(segments[k]) for k in uses[digit]])
        g=g.buffer(.45,join_style='mitre').buffer(-.36,join_style='mitre')
        if digit=='1':
            g=g | Polygon([(1,8.8),(3.7,10.5),(5.5,10.5),(5.5,8.7),(3.7,7.7),(1,7.7)])
            g=g | Polygon([(1.65,0),(5.5,0),(5.5,1.55),(1.65,1.55)])
        g=affinity.scale(g,cell*.81/5.5,(top-bottom)/10.5,origin=(0,0))
        digits.append(affinity.translate(g,left+i*cell,bottom))
    return fixed(unary_union(digits))


def composition(a, diameter):
    radius=diameter/2
    disc=Point(0,0).buffer(radius,quad_segs=192)
    # Rebuild the calibrated perimeter and round, centered hanging eye analytically.
    frame=fixed((a['Frame'] | disc.difference(Point(0,0).buffer(radius*.97,quad_segs=192))) & disc)
    eye_center=Point(0,radius+3.2)
    hole=eye_center.buffer(2.75,quad_segs=64)
    frame=fixed((frame | eye_center.buffer(6.1,quad_segs=96)) - hole)
    name_face=a['Name_Face']
    name_navy=fill_holes(name_face.buffer(1.28).buffer(.65).buffer(-.65))
    name_panel=name_navy.buffer(.71)
    year_face=a['Year_Face']
    year_red=year_face.buffer(.7)
    year_navy=fill_holes(year_red.buffer(1.20).buffer(.6).buffer(-.6))
    year_panel=year_navy.buffer(.66)
    # Mask the narrow light on the edge of the photograph so the cap rim reads as red.
    components = [
        (frame, [(a['Frame_Navy'],1,3.2,''),(a['Frame_Red'],2,3.2,''),
                 (a['School_Red'],2,4,''),(a['School'],1,4,'')]),
        (a['Bobcat'],[(a['Bobcat_Navy'],1,3.2,''),(a['Bobcat_White'],0,4,''),
                      (a['Bobcat_Gray'],3,4,''),(a['Bobcat_Red'],2,4,'')]),
        (a['BA'],[(a['BA_Red'],2,3.2,''),(a['BA_Navy'],1,4,'')]),
        (a['Cap'],[(a['Cap_Navy'],1,3.2,''),(a['Cap_Red'],2,4,'')]),
        (a['Diploma'],[(a['Diploma_Navy'],1,3.2,'')]),
        (a['Bow'],[(a['Bow_Navy'],1,3.2,''),(a['Bow_Red'],2,4,'')]),
        (name_panel,[(name_navy,1,3.2,''),(name_face,0,4,'Name')]),
        (year_panel,[(year_navy,1,3.2,''),(year_red,2,3.2,''),(year_face,0,4,'Year')]),
        (a['Tassel'],[(a['Tassel_Navy'],1,3.2,''),(a['Tassel_Red'],2,4,'')]),
    ]
    footprint=fixed(unary_union([panel for panel,_ in components]) - hole)
    if len(list(polygons(footprint))) != 1:
        raise ValueError("The structural footprint has multiple islands.")
    features=[]
    for panel,details in components:
        panel=fixed(panel & footprint)
        features.append((panel,0,2.4,''))
        features.extend((fixed(shape & panel),color,height,label) for shape,color,height,label in details)
    # The script is raised over the cap even where letters cross its red trim.
    features.append((fixed(a['Class_Face'] & a['Cap']),0,4,''))
    visible=[]
    claimed=EMPTY
    for shape,color,height,label in reversed(features):
        exposed=fixed(shape-claimed)
        if not exposed.is_empty:
            visible.append((exposed,color,height,label))
        claimed=fixed(claimed | shape)
    visible=list(reversed(visible))
    mid_red=fixed(unary_union([g for g,c,h,l in visible if c==2 and h==3.2]))
    # Two bands can touch at a single vertex under a crossing. Give that
    # crossing to the neighboring navy so STL edge welding keeps closed shells.
    coordinates=Counter(xy for p in polygons(mid_red)
                        for r in (p.exterior,*p.interiors) for xy in r.coords[:-1])
    touching=[Point(xy).buffer(.12,quad_segs=8) for xy,n in coordinates.items() if n>1]
    if touching:
        patch=fixed(mid_red & unary_union(touching))
        visible=[(fixed(g-patch) if c==2 and h==3.2 else g,c,h,l) for g,c,h,l in visible]
        visible.append((patch,1,3.2,''))
    return footprint,visible

def solid(g,height,z):
    rings=[]
    for p in polygons(g):
        p=orient(p,sign=1)
        rings.append(np.asarray(p.exterior.coords[:-1]))
        rings.extend(np.asarray(h.coords[:-1]) for h in p.interiors)
    return md.CrossSection(rings,md.FillRule.NonZero).extrude(height).translate((0,0,z))

def merge(solids):
    return md.Manifold.batch_boolean(solids,md.OpType.Add)

def printable(footprint, surfaces):
    middle=fixed(unary_union([p for p,c,h,l in surfaces if h>=3.2]))
    upper=fixed(unary_union([p for p,c,h,l in surfaces if h>=4]))
    assembly=merge([solid(footprint,2.4,0),solid(middle,.8,2.4),solid(upper,.8,3.2)])
    # Partition the middle tier once, keeping the highest decorations over a
    # continuous navy backing wherever they meet the exposed navy surface.
    mid_red=fixed(unary_union([p for p,c,h,l in surfaces if c==2 and h==3.2]))
    mid_navy=fixed(middle-mid_red)
    parts={(0,''):[solid(footprint,2.4,0)],(1,''):[solid(mid_navy,.8,2.4)],
           (2,''):[solid(mid_red,.8,2.4)]}
    for geom,color,height,label in surfaces:
        if height==4:
            parts.setdefault((color,label),[]).append(solid(geom,.8,3.2))
    return assembly,{key:merge(solids) for key,solids in parts.items()}

def as_mesh(s):
    if s.status() != md.Error.NoError:
        raise ValueError(f'Manifold error {s.status()}')
    data=s.to_mesh()
    m=trimesh.Trimesh(vertices=data.vert_properties[:,:3], faces=data.tri_verts, process=False)
    if not m.is_watertight or not m.is_winding_consistent or m.volume<=0:
        raise ValueError('Invalid exported mesh')
    return m

def artwork(path, surfaces, bounds):
    x0,y0,x1,y1=bounds
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',
                   viewBox=f'{x0} {-y1} {x1-x0} {y1-y0}',width=f'{x1-x0}mm',height=f'{y1-y0}mm')
    for region,color,height,label in surfaces:
        paths=[]
        for p in polygons(region):
            for ring in (p.exterior,*p.interiors):
                paths.append('M'+' L'.join(f'{x:.4f},{-y:.4f}' for x,y in ring.coords[:-1])+' Z')
        ET.SubElement(svg,'path',{'d':' '.join(paths),'fill':PALETTE[color],'fill-rule':'evenodd',
                                  'data-height-mm':str(height),'data-component':label})
    ET.indent(svg)
    path.write_text(ET.tostring(svg,encoding='unicode'))

def preview(path, footprint, surfaces, angled=False):
    from PIL import ImageColor
    scale=10
    if angled:
        transform=np.array([[.93,.28,-.09],[.29,-.70,-.67]])
    else:
        transform=np.array([[1.,0.,0.],[0.,-1.,0.]])
    def projection(points,z):
        arr=np.asarray(points)
        return arr@transform[:,:2].T + z*transform[:,2]
    corners=projection(list(footprint.exterior.coords),0)
    low=corners.min(axis=0)-5
    high=corners.max(axis=0)+5
    out=Image.new('RGB',tuple(np.ceil((high-low)*scale).astype(int)), '#E9EDF3')
    def coords(points,z):
        return list(map(tuple,(projection(points,z)-low)*scale))
    def paint(region,z,color):
        # Paint via a local mask so the negative spaces reveal the same background.
        mask=Image.new('1',out.size)
        draw=ImageDraw.Draw(mask)
        for p in sorted(polygons(region), key=lambda p:-p.area):
            draw.polygon(coords(p.exterior.coords,z),fill=1)
            for hole in p.interiors:
                draw.polygon(coords(hole.coords,z),fill=0)
        out.paste(color,mask=mask)
    if angled:
        for z in np.arange(0,2.4,.13):
            paint(footprint,z,'#ADAFAA')
        for level in [3.2,4.0]:
            for z in np.arange(level-.8,level,.13):
                for region,color,height,_ in surfaces:
                    if height>=level:
                        fill=PALETTE[color] if height==level else PALETTE[1 if color!=1 else 0]
                        paint(region,z,tuple(round(n*.70) for n in ImageColor.getrgb(fill)))
            if level==3.2:
                for region,color,height,_ in surfaces:
                    if height==2.4:
                        paint(region,2.4,PALETTE[color])
    for region,color,height,_ in sorted(surfaces,key=lambda part:part[2]):
        paint(region,height,PALETTE[color])
    out.resize(tuple(round(n*.92) for n in out.size),Image.Resampling.LANCZOS).save(path)

def project_profile():
    profile=json.loads((HERE/'P2S_0.16_profile.json').read_text())
    profile.update({
        'printer_model':'Bambu Lab P2S','printer_variant':'0.4',
        'nozzle_diameter':['0.4'],'filament_colour':[c.upper() for c in PALETTE],
        'filament_type':['PLA']*4,'filament_settings_id':['Generic PLA @BBL P2S']*4,
        'filament_diameter':['1.75']*4,'filament_vendor':['Generic']*4,
        'layer_height':'0.16','initial_layer_print_height':'0.20','enable_support':'0',
        'wall_generator':'arachne','curr_bed_type':'Textured PEI Plate',
        'printable_area':['0x0','256x0','256x256','0x256'],'printable_height':'256',
        'print_sequence':'by layer',
        'filament_map':['1']*4,'filament_map_2':['1']*4,
        'outer_wall_speed':['90']*3,'top_surface_speed':['90']*3,
        'wipe_tower_x':['15'],'wipe_tower_y':['195'],
    })
    return profile


def write_3mf(path, meshes, name, year, thumbnail):
    ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    material='http://schemas.microsoft.com/3dmanufacturing/material/2015/02'
    root=ET.Element('model',{'xmlns':ns,'unit':'millimeter','xml:lang':'en-US',
                             'xmlns:BambuStudio':'http://schemas.bambulab.com/package/2021',
                             'xmlns:m':material})
    ET.SubElement(root,'metadata',name='Application').text='BambuStudio-02.09.02.62'
    ET.SubElement(root,'metadata',name='BambuStudio:3mfVersion').text='1'
    resources=ET.SubElement(root,'resources')
    materials=ET.SubElement(resources,'basematerials',id='20')
    for n,c in zip(COLORS,PALETTE):
        ET.SubElement(materials,'base',name=n,displaycolor=c.upper()+'FF')
    settings=ET.Element('config')
    assembly_id=len(meshes)+1
    description=f'{name} · Bel Air High School · {year}'
    cfg=ET.SubElement(settings,'object',id=str(assembly_id))
    ET.SubElement(cfg,'metadata',key='name',value=description)
    ET.SubElement(cfg,'metadata',key='extruder',value='1')
    for i,((color,label),mesh) in enumerate(meshes.items(),1):
        partname={'Name':name,'Year':year}.get(label,COLORS[color].replace('_',' '))
        obj=ET.SubElement(resources,'object',id=str(i),type='model',name=partname,pid='20',pindex=str(color))
        part=ET.SubElement(cfg,'part',id=str(i),subtype='normal_part')
        ET.SubElement(part,'metadata',key='name',value=partname)
        ET.SubElement(part,'metadata',key='extruder',value=str(color+1))
        ET.SubElement(part,'metadata',key='matrix',value='1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')
        ET.SubElement(part,'mesh_stat',face_count=str(len(mesh.faces)),edges_fixed='0',
                      degenerate_facets='0',facets_removed='0',facets_reversed='0',backwards_edges='0')
        geo=ET.SubElement(obj,'mesh')
        vs=ET.SubElement(geo,'vertices')
        ts=ET.SubElement(geo,'triangles')
        for x,y,z in mesh.vertices:
            ET.SubElement(vs,'vertex',x=f'{x:.7f}',y=f'{y:.7f}',z=f'{z:.7f}')
        for a,b,c in mesh.faces:
            ET.SubElement(ts,'triangle',v1=str(a),v2=str(b),v3=str(c))
    assembly=ET.SubElement(resources,'object',id=str(assembly_id),type='model',name=description)
    components=ET.SubElement(assembly,'components')
    for i in range(1,assembly_id):
        ET.SubElement(components,'component',objectid=str(i))
    build=ET.SubElement(root,'build')
    ET.SubElement(build,'item',objectid=str(assembly_id),printable='1',
                  transform='1 0 0 0 1 0 0 0 1 128 124 0')
    plate=ET.SubElement(settings,'plate')
    ET.SubElement(plate,'metadata',key='plater_id',value='1')
    ET.SubElement(plate,'metadata',key='plater_name',value='')
    ET.SubElement(plate,'metadata',key='locked',value='false')
    instance=ET.SubElement(plate,'model_instance')
    ET.SubElement(instance,'metadata',key='object_id',value=str(assembly_id))
    ET.SubElement(instance,'metadata',key='instance_id',value='0')
    ET.SubElement(instance,'metadata',key='identify_id',value='1')
    profile=project_profile()
    ct='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/octet-stream"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/></Types>'
    rel='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/><Relationship Target="/Metadata/thumbnail.png" Id="rel1" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/></Relationships>'
    with ZipFile(path,'w',ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',ct)
        z.writestr('_rels/.rels',rel)
        z.writestr('3D/3dmodel.model',ET.tostring(root,encoding='utf-8',xml_declaration=True))
        z.writestr('Metadata/model_settings.config',ET.tostring(settings,encoding='utf-8'))
        z.writestr('Metadata/project_settings.config',json.dumps(profile,indent=2))
        z.write(thumbnail,'Metadata/thumbnail.png')
        z.writestr('Metadata/layer_config_ranges.xml',
                   '<objects><object id="1"><range min_z="2.28" max_z="2.40">'
                   '<option opt_key="layer_height">0.12</option></range></object></objects>')

def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--name',default='Baylee')
    args.add_argument('--year',default='2025')
    args.add_argument('--diameter',type=float,default=120)
    args.add_argument('--out',type=Path,default=HERE.parent)
    args.add_argument('--preview-only',action='store_true')
    options=args.parse_args()
    if not options.name.strip() or not re.fullmatch(r'[0-9]{4}',options.year) or not 105<=options.diameter<=150:
        args.error('Use a nonempty name, a four-digit year, and a diameter of 105–150 mm.')
    a=read_art(options.diameter)
    if options.name!='Baylee':
        a['Name_Face']=vector_text(options.name,HERE/'Z003-MediumItalic.otf',a['Name_Face'].bounds,.86)
    if options.year!='2025':
        a['Year_Face']=varsity_year(options.year,a['Year_Face'].bounds)
    footprint,surfaces=composition(a,options.diameter)
    out=options.out
    out.mkdir(parents=True,exist_ok=True)
    stem=f'{re.sub(r"[^\w-]","_",options.name)}_Bel_Air_Graduation_{options.year}'
    artwork(out/f'{stem}.svg',surfaces,footprint.bounds)
    preview(out/'Front.png',footprint,surfaces)
    preview(out/'Angled.png',footprint,surfaces,angled=True)
    if options.preview_only:
        return
    assembly,parts=printable(footprint,surfaces)
    full=as_mesh(assembly)
    full.export(out/f'{stem}.stl')
    meshes={key:as_mesh(value) for key,value in sorted(parts.items())}
    for i,color in enumerate(COLORS):
        path=out/f'{stem}_{color}.stl'
        as_mesh(merge([s for (c,l),s in parts.items() if c==i])).export(path)
        welded=trimesh.load_mesh(path)
        if not welded.is_watertight or not welded.is_winding_consistent:
            raise ValueError(f'Invalid {color} STL after coincident vertex welding')
    write_3mf(out/f'{stem}.3mf',meshes,options.name,options.year,out/'Front.png')
    expected=assembly.volume()
    measured=sum(s.volume() for s in parts.values())
    combined=merge(list(parts.values()))
    if abs(measured-expected)>.025 or abs(combined.volume()-expected)>.025:
        raise ValueError(f'Volume mismatch {expected} / {measured} / {combined.volume()}')
    if len(assembly.decompose())!=1:
        raise ValueError('Disconnected structural shell')
    print(json.dumps({'bounds':full.bounds.tolist(),'size_mm':full.extents.tolist(),
                      'assembly_shells':len(assembly.decompose()),'volume_mm3':expected,
                      'parts_volume_mm3':measured,'union_volume_mm3':combined.volume(),
                      'triangles':len(full.faces),'parts':{str(k):len(m.faces) for k,m in meshes.items()}},indent=2))

if __name__=='__main__':
    main()
