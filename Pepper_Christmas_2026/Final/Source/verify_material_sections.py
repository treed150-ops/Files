"""Compare the serialized print volumes with the approved 2D color partition."""
from pathlib import Path
import sys
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import json

import manifold3d as m
import numpy as np

from read_art import artwork
from build import SVG, section, union


def mesh(obj):
    v=np.array([[float(p.attrib[k]) for k in ("x","y","z")] for p in obj.findall(".//{*}vertex")],dtype=np.float64)
    t=np.array([[int(p.attrib[k]) for k in ("v1","v2","v3")] for p in obj.findall(".//{*}triangle")],dtype=np.uint64)
    solid=m.Manifold(m.Mesh64(v,t))
    assert solid.status()==m.Error.NoError
    return solid


def check(project):
    scale,inks=artwork(SVG)
    art={k:union(*v) for k,v in inks.items()}
    outer=union(*art.values())
    x0,y0,x1,y1=outer.bounds
    xf=[scale,0,0,-scale,-scale*(x0+x1)/2,scale*(y0+y1)/2]
    with ZipFile(project) as z:
        root=ET.fromstring(z.read("3D/3dmodel.model"))
    solids={o.attrib["name"].split("_")[-1]:mesh(o) for o in root.findall("./{*}resources/{*}object")
            if o.find("{*}mesh") is not None}
    top={k:m.CrossSection() for k in solids}
    occupied=m.CrossSection()
    planes=[]
    for z in (3.96,3.56,3.16,3.00,2.76,2.36,0.04):
        slices={k:p.slice(z) for k,p in solids.items()}
        full=m.CrossSection.batch_boolean(list(slices.values()),m.OpType.Add)
        overlap=max(0,sum(part.area() for part in slices.values())-full.area())
        unsupported=(occupied-full).area()
        for color,shape in slices.items():
            top[color]=top[color]+(shape-occupied)
        occupied=full+occupied
        planes.append({"z_mm":z,"color_overlap_mm2":overlap,"unsupported_area_mm2":unsupported})
    silhouette=(occupied-section(outer,xf)).area()+(section(outer,xf)-occupied).area()
    errors={}
    for k,shape in top.items():
        expected=section(art[k],xf)
        errors[k]=(shape-expected).area()+(expected-shape).area()
    assert max(max(q["color_overlap_mm2"],q["unsupported_area_mm2"]) for q in planes)<.05
    assert max(errors.values())<.10 and silhouette<.04
    print(json.dumps({"mesh_slice_checks":planes,"visible_color_symmetric_difference_mm2":errors,
                      "silhouette_symmetric_difference_mm2":silhouette},indent=2))

if __name__=="__main__":
    check(Path(sys.argv[1]))
