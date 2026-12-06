"""Extrude the approved four-color vector coverage without changing its artwork."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import manifold3d as m
import numpy as np
import shapely as s
from shapely.affinity import affine_transform

from read_art import artwork
from mesh_tools import save_project, save_stl

HERE=Path(__file__).resolve().parent
NAME="Pepper_Christmas_2026_Final"
SVG=HERE.parent/"Pepper_Christmas_2026_Artwork.svg"
PROFILE=HERE/"P2S_0p2_0p08_Project.json"
PALETTE={"White":"#FFFFFF","Black":"#0F0F10","Red":"#E00016","Green":"#003F16"}
BASE=2.40
LAYER=0.08
# Use the approved illustration's artwork coordinates solely to designate
# height zones. All four printable color boundaries come from the SVG.
GEOM_TOL=1e-5


def polygonal(form):
    return s.union_all([p for p in s.get_parts(form) if p.geom_type=="Polygon"],
                       grid_size=GEOM_TOL)


def union(*forms):
    return polygonal(s.union_all([p for f in forms for p in s.get_parts(f)
                                   if p.geom_type=="Polygon"],grid_size=GEOM_TOL))


def numbered(inks,color,*ids):
    return union(*(inks[color][i-1] for i in ids))


def enclosed(shape):
    return union(*(s.Polygon(p.exterior) for p in s.get_parts(shape) if p.geom_type=="Polygon"))


def height_masks(inks,colors,outer):
    black=colors["Black"]
    red_top=numbered(inks,"Red",1,2,3,7,8,9,10,11)
    exterior=s.Polygon(outer.exterior).boundary.buffer(8.3)
    outline=black.intersection(union(red_top.buffer(7.8),exterior.intersection(s.box(0,123,1254,1264))))
    outer_details=union(red_top,outline)

    # The capital P touches the left paw in the source, so its height is
    # separated along the black junction. The XY artwork remains identical.
    script=black.intersection(s.Polygon([(355,905),(374,894),(403,892),(431,890),
        (453,892),(471,894),(489,894),(516,884),(880,886),(883,1051),(352,1051)]))
    date=black.intersection(s.box(350,1068,892,1135))
    prints=numbered(inks,"Black",17,18,19,20,21,94,95,96,97,99)
    lettering=union(script,date,prints)

    dog_selector=s.Polygon([
        (211,389),(265,296),(362,269),(420,249),(447,232),(480,235),
        (535,207),(685,205),(773,246),(814,244),(866,273),(927,292),
        (1012,334),(1053,412),(1014,505),(985,569),(950,652),(906,687),
        (845,687),(802,636),(794,643),(824,694),(849,733),(867,774),
        (877,802),(889,841),(852,878),(851,907),(739,911),(694,884),
        (692,859),(526,859),(522,875),(499,886),(487,892),(362,897),
        (335,868),(330,826),(340,789),(369,763),(396,728),(427,698),
        (451,662),(455,623),(440,582),(428,562),(397,612),(353,649),
        (316,645),(289,616),(277,563),(272,512),(244,455),
    ])
    white_dog=numbered(inks,"White",1,2,3,4,5,6,7,14,18,19,20,21,22,23,24,31,32,33,41)
    portrait=union(white_dog,black.intersection(dog_selector),numbered(inks,"Red",4))
    red_plate=numbered(inks,"Red",5,6)
    plate=union(numbered(inks,"White",25,26,27,28,43),red_plate,black.intersection(red_plate.buffer(7.3)))

    green_trees=numbered(inks,"Green",1,2,3,4,5,6,7,8)
    tree_snow=numbered(inks,"White",9,10,11,12,13,15,35,36,37,38,39,40,42)
    flakes=[]
    for bounds in ((122,474,272,638),(989,480,1129,641)):
        frame=s.box(*bounds)
        strokes=black.intersection(frame)
        # Close tiny gaps only in the HEIGHT guide, leaving the approved
        # black/white color interface completely unchanged.
        flake=enclosed(strokes.buffer(7)).buffer(-7).intersection(frame)
        flakes.append(union(flake,strokes))
    snow_and_trees=union(green_trees,tree_snow,*flakes)
    holly=union(numbered(inks,"Green",9,10),numbered(inks,"Red",12),
                numbered(inks,"White",16))
    return [(4.0,outer_details),(3.6,lettering),(3.2,union(portrait,plate)),
            (3.04,snow_and_trees),(2.8,holly)]


def section(geometry,xf):
    geometry=s.orient_polygons(affine_transform(geometry,xf))
    rings=[]
    for poly in s.get_parts(geometry):
        if poly.geom_type=="Polygon" and poly.area>1e-12:
            rings.append(np.asarray(poly.exterior.coords)[:-1])
            rings.extend(np.asarray(ring.coords)[:-1] for ring in poly.interiors)
    return m.CrossSection(rings)


def extrude(form,z0,z1,xf):
    return section(form,xf).extrude(z1-z0).translate((0,0,z0))


def solid_union(solids):
    model=m.Manifold.batch_boolean(solids,m.OpType.Add)
    assert model.status()==m.Error.NoError
    # Remove any numerical zero-volume shells from a coplanar union.
    return m.Manifold.compose([p for p in model.decompose() if abs(p.volume())>1e-8])


def build(output):
    output.mkdir(parents=True,exist_ok=True)
    scale,inks=artwork(SVG)
    colors={color:union(*regions) for color,regions in inks.items()}
    outer=union(*colors.values())
    assert outer.geom_type=="Polygon" and len(outer.interiors)==1
    assert abs(sum(p.area for p in colors.values())-outer.area)<1e-5
    x0,y0,x1,y1=outer.bounds
    xf=[scale,0,0,-scale,-scale*(x0+x1)/2,scale*(y0+y1)/2]
    zones=[]
    unassigned=outer
    for top,mask in height_masks(inks,colors,outer):
        region=polygonal(unassigned.intersection(mask,grid_size=GEOM_TOL))
        unassigned=unassigned.difference(region,grid_size=GEOM_TOL)
        zones.append((top,region))
    assert abs(sum(z.area for _,z in zones)+unassigned.area-outer.area)<1e-3
    # A plane of white below an inlay supports all its first printed color
    # lines. Black, red and green artwork on the flat field is 0.4 mm high.
    assigned = defaultdict(list)
    partition = defaultdict(list)
    for color,art in colors.items():
        for top,zone in zones:
            reg=art.intersection(zone,grid_size=GEOM_TOL)
            if reg.area>0:
                partition[color,top].append(reg)
        remainder=art.intersection(unassigned,grid_size=GEOM_TOL)
        if color!="White" and remainder.area>0:
            partition[color,2.8].append(remainder)
    surface=[]
    for (color,top),forms in partition.items():
        geom=union(*forms)
        surface.append((color,top,geom))
        assigned[color].append(extrude(geom,BASE,top,xf))
    assigned["White"].insert(0,extrude(outer,0,BASE,xf))
    groups={color:solid_union(assigned[color]) for color in PALETTE}
    xy_union = union(*(g for _,_,g in surface))
    planar_overlap_mm2=(sum(g.area for _,_,g in surface)-xy_union.area)*scale**2
    assert abs(planar_overlap_mm2)<1e-5
    # Build the one-color backup as nested horizontal sections to keep the
    # union watertight without introducing coincident internal faces.
    remaining=sorted({top for _,top,_ in surface})
    prior=BASE
    slabs=[extrude(outer,0,BASE,xf)]
    for top in remaining:
        footprint=union(*(g for _,h,g in surface if h>=top))
        slabs.append(extrude(footprint,prior,top,xf))
        prior=top
    complete=solid_union(slabs)
    color_volume=sum(part.volume() for part in groups.values())
    assert len(complete.decompose())==1
    assert abs(color_volume-complete.volume())<.003
    box=complete.bounding_box()
    assert abs(box[3]-box[0]-100)<.01 and box[2]==0 and abs(box[5]-4)<1e-8
    settings=json.loads(PROFILE.read_text())
    parts={f"AMS_{i}_{color}":model for i,(color,model) in enumerate(groups.items(),1)}
    part_colors=dict(zip(parts,groups))
    save_project(output/f"{NAME}.3mf",parts,settings,"Pepper - Christmas 2026 Final",
                 PALETTE,part_colors,"1 0 0 0 1 0 0 0 1 132 121 0")
    save_stl(output/f"{NAME}.stl",complete)
    stls=output/"STL_Color_Groups"
    stls.mkdir(exist_ok=True)
    for part,solid in parts.items():
        save_stl(stls/f"{part}.stl",solid)
    # Quantify support at every nominal 0.08 mm layer midpoint.
    previous=section(outer,xf)
    unsupported=[]
    for z in np.arange(.04,4,.08):
        current=complete.slice(float(z))
        unsupported.append((current-previous).area())
        previous=current
    assert max(unsupported)<.0001
    print("Exported and checked",len(unsupported),"sections",flush=True)
    report={
        "source_svg_sha256":hashlib.sha256(SVG.read_bytes()).hexdigest(),
        "dimensions_mm":[round(box[i+3]-box[i],5) for i in range(3)],
        "flat_base_mm":BASE,"layers_checked":len(unsupported),
        "maximum_unsupported_section_area_mm2":max(unsupported),
        "color_column_overlap_mm2":planar_overlap_mm2,
        "total_volume_mm3":complete.volume(),
        "color_sum_volume_mm3":color_volume,
        "combined_shell_count":len(complete.decompose()),
        "minimum_hanging_wall_mm":s.distance(outer.exterior,outer.interiors[0])*scale,
        "surface_heights_mm":[BASE,*remaining],
        "colors":list(PALETTE),
    }
    (output/"Geometry_Validation.json").write_text(json.dumps(report,indent=2)+"\n")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"export")
    build(parser.parse_args().output)
