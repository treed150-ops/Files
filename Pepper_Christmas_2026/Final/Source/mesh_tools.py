"""Binary STL and Bambu Studio 3MF export helpers."""
from zipfile import ZipFile, ZIP_DEFLATED
import json
import xml.etree.ElementTree as ET
import numpy as np

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PACKAGE = "http://schemas.openxmlformats.org/package/2006/"


def mesh_data(solid):
    mesh = solid.to_mesh()
    return np.asarray(mesh.vert_properties[:, :3]), np.asarray(mesh.tri_verts)


def export_coordinates(model, unique_vertices=False):
    # STL stores triangle coordinates without vertex IDs. Keep distinct fans
    # distinguishable where a float32 export would weld them at a tangent.
    vertices, triangles = mesh_data(model.simplify(.0001))
    original = vertices.astype(float)
    vertices = original.copy()
    _, inverse, counts = np.unique(original.round(7), axis=0, return_inverse=True, return_counts=True)
    edges = np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]])
    for group in np.flatnonzero(counts > 1):
        for i, vertex in enumerate(np.flatnonzero(inverse == group)):
            neighbors = np.unique(edges[(edges == vertex).any(axis=1)])
            delta = original[neighbors, :2].mean(axis=0) - original[vertex, :2]
            direction = delta / max(np.linalg.norm(delta), 1e-10)
            vertices[vertex, :2] += .000009 * direction + .000003 * np.array([i, i*i])
    exported = vertices.astype(np.float32)
    if not unique_vertices:
        return exported, triangles
    # A tangent can still round into the same float32 coordinate after the
    # first offset. Use a distinct representable XY coordinate for each fan.
    unique, inverse, counts = np.unique(exported, axis=0, return_inverse=True, return_counts=True)
    if len(unique) < len(exported):
        occupied = {tuple(point) for point in unique}
        for group in np.flatnonzero(counts > 1):
            for index in np.flatnonzero(inverse == group)[1:]:
                candidate = exported[index].copy()
                candidate[0] += np.float32(.000018)
                while tuple(candidate) in occupied:
                    candidate[0] = np.nextafter(candidate[0], np.float32(np.inf))
                occupied.add(tuple(candidate))
                exported[index] = candidate
    return exported, triangles


def save_stl(filename, model):
    vertices, triangles = export_coordinates(model, unique_vertices=True)
    faces = vertices[triangles]
    normals = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-24)
    data = np.zeros(len(faces), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    data["n"], data["v"] = normals, faces
    with filename.open("wb") as stream:
        stream.write(b"Pepper Christmas 2026 ornament, millimeters".ljust(80, b" "))
        stream.write(np.asarray(len(faces), dtype="<u4").tobytes())
        stream.write(data.tobytes())


def element_bytes(root):
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def f(value):
    return f"{float(value):.8f}".rstrip("0").rstrip(".") or "0"


def metadata(node, **items):
    for key, value in items.items():
        ET.SubElement(node, "metadata", key=key, value=str(value))


def save_project(filename, parts, settings, name, colors, part_colors, transform):
    root = ET.Element("model", unit="millimeter", xmlns=CORE,
                      attrib={"xml:lang": "en-US",
                              "xmlns:BambuStudio": "http://schemas.bambulab.com/package/2021"})
    ET.SubElement(root, "metadata", name="Application").text = "BambuStudio-02.09.02.62"
    ET.SubElement(root, "metadata", name="BambuStudio:3mfVersion").text = "1"
    resources = ET.SubElement(root, "resources")
    materials = ET.SubElement(resources, "basematerials", id="1")
    slots = {color: i+1 for i, color in enumerate(colors)}
    for color, code in colors.items():
        ET.SubElement(materials, "base", name=color, displaycolor=code + "FF")
    config = ET.Element("config")
    group_id = len(parts) + 2
    settings_object = ET.SubElement(config, "object", id=str(group_id))
    metadata(settings_object, name=name, extruder=1)
    for ident, (part, model) in enumerate(parts.items(), 2):
        ident_str = str(ident)
        slot = slots[part_colors[part]]
        obj = ET.SubElement(resources, "object", id=str(ident), type="model",
                            name=part, pid="1", pindex=str(slot-1))
        mesh = ET.SubElement(obj, "mesh")
        verts_xml = ET.SubElement(mesh, "vertices")
        tris_xml = ET.SubElement(mesh, "triangles")
        vertices, triangles = export_coordinates(model)
        for x, y, z in vertices:
            ET.SubElement(verts_xml, "vertex", x=f(x), y=f(y), z=f(z))
        for a, b, c in triangles:
            ET.SubElement(tris_xml, "triangle", v1=str(a), v2=str(b), v3=str(c))
        part_config = ET.SubElement(settings_object, "part", id=str(ident), subtype="normal_part")
        metadata(part_config, name=part, extruder=slot)
    obj = ET.SubElement(resources, "object", id=str(group_id), type="model", name=name)
    components = ET.SubElement(obj, "components")
    for ident in range(2, group_id):
        ET.SubElement(components, "component", objectid=str(ident))
    build = ET.SubElement(root, "build")
    ET.SubElement(build, "item", objectid=str(group_id), transform=transform, printable="1")
    plate = ET.SubElement(config, "plate")
    metadata(plate, plater_id=1, plater_name="", locked="false")
    instance = ET.SubElement(plate, "model_instance")
    metadata(instance, object_id=group_id, instance_id=0, identify_id=1)
    assembly = ET.SubElement(config, "assemble")
    ET.SubElement(assembly, "assemble_item", object_id=str(group_id), instance_id="0",
                  transform=transform, offset="0 0 0")

    content = ET.Element("Types", xmlns=PACKAGE + "content-types")
    for extension, media in {
        "rels": "application/vnd.openxmlformats-package.relationships+xml",
        "model": "application/vnd.ms-package.3dmanufacturing-3dmodel+xml",
        "config": "application/octet-stream",
    }.items():
        ET.SubElement(content, "Default", Extension=extension, ContentType=media)
    relationships = ET.Element("Relationships", xmlns=PACKAGE + "relationships")
    ET.SubElement(relationships, "Relationship", Id="rel0", Target="/3D/3dmodel.model",
                  Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel")

    with ZipFile(filename, "w", ZIP_DEFLATED, compresslevel=7) as z:
        z.writestr("[Content_Types].xml", element_bytes(content))
        z.writestr("_rels/.rels", element_bytes(relationships))
        z.writestr("3D/3dmodel.model", element_bytes(root))
        z.writestr("Metadata/model_settings.config", element_bytes(config))
        z.writestr("Metadata/project_settings.config", json.dumps(settings, indent=2))
