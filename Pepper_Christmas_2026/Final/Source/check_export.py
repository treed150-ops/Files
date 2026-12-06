"""Validate the exported 3MF assembly and the five binary STL meshes."""
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np


def inspect(vertices, triangles):
    edges = np.concatenate([triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]])
    edge_ids, indices, counts = np.unique(np.sort(edges,axis=1),axis=0,
                                         return_inverse=True,return_counts=True)
    orientation = np.bincount(indices,weights=np.where(edges[:,0]<edges[:,1],1,-1))
    points = vertices[triangles].astype(float)
    cross = np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    return {
        "triangles": len(triangles),
        "unpaired_or_nonmanifold_edges": int(np.count_nonzero(counts!=2)),
        "inconsistent_edge_orientation": int(np.count_nonzero(orientation)),
        "zero_area_faces": int(np.count_nonzero(np.linalg.norm(cross,axis=1) < 1e-13)),
        "duplicate_faces": len(triangles)-len(np.unique(np.sort(triangles,axis=1),axis=0)),
    }


def main(folder):
    assembly = folder/"Pepper_Christmas_2026_Final.3mf"
    with ZipFile(assembly) as z:
        assert z.testzip() is None
        model = ET.fromstring(z.read("3D/3dmodel.model"))
        config = ET.fromstring(z.read("Metadata/model_settings.config"))
        settings = json.loads(z.read("Metadata/project_settings.config"))
    build_items = model.findall("./{*}build/{*}item")
    assert len(build_items) == 1
    objects = {o.attrib["id"]:o for o in model.findall("./{*}resources/{*}object")}
    root = objects[build_items[0].attrib["objectid"]]
    children = root.findall("./{*}components/{*}component")
    assert len(children) == 4 and len(settings["filament_colour"]) == 4
    assert settings["enable_support"] == "0"
    assert settings["nozzle_diameter"] == ["0.2"]
    assert settings["layer_height"] == settings["initial_layer_print_height"] == "0.08"
    extruders = {
        child.attrib["id"]:int(child.find("./metadata[@key='extruder']").attrib["value"])
        for child in config.findall("./object/part")
    }
    checks = {}
    for child in children:
        ident = child.attrib["objectid"]
        obj = objects[ident]
        assert int(obj.attrib["pindex"])+1 == extruders[ident]
        vertices = np.array([[float(v.attrib[c]) for c in "xyz"]
                             for v in obj.findall(".//{*}vertex")])
        triangles = np.array([[int(v.attrib[c]) for c in ("v1","v2","v3")]
                              for v in obj.findall(".//{*}triangle")])
        checks[obj.attrib["name"]] = inspect(vertices,triangles)
    stls = {}
    for file in [*folder.glob("*.stl"), *sorted(folder.glob("STL_Color_Groups/*.stl"))]:
        faces = np.fromfile(file,offset=84,dtype=[("n","<f4",(3,)),
                            ("v","<f4",(3,3)),("attr","<u2")])["v"]
        vertices, triangles = np.unique(faces.reshape((-1,3)),axis=0,return_inverse=True)
        stls[file.name] = inspect(vertices,triangles.reshape((-1,3)))
    summary = {"indexed_mesh_checks":checks,"stl_mesh_checks":stls}
    print(json.dumps(summary,indent=2))
    assert len(stls) == 5
    assert all(not any(v for k,v in result.items() if k!="triangles")
               for result in [*checks.values(),*stls.values()])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
