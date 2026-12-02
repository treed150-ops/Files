"""Generate aligned pendant meshes and Bambu Studio 3MF projects."""
import math
import json
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import xml.etree.ElementTree as ET

import manifold3d as mf
import numpy as np
from svgpathtools import parse_path
import trimesh

HERE = Path(__file__).resolve().parent
ART = ET.parse(HERE / "artwork_paths.svg").getroot()
ELEMENTS = {node.get("id"): node for node in ART.iter() if node.get("id")}
CS = mf.CrossSection
CIRCLE_SEGMENTS = 96
COLORS = ["#FAF8F3", "#B61922", "#C99128", "#343438"]
COLOR_NAMES = ["White", "Red", "Gold", "Dark_Gray"]


def path_points(path_id):
    return [
        [(p.real, -p.imag) for segment in contour
         for p in (segment.point(i / n)
                   for n in [max(1, math.ceil(segment.length() / 3.0))]
                   for i in range(n + 1))]
        for contour in parse_path(ELEMENTS[path_id].get("d")).continuous_subpaths()
    ]


def shape(path_id, even_odd=False):
    rule = mf.FillRule.EvenOdd if even_odd else mf.FillRule.NonZero
    return CS(path_points(path_id), rule).simplify(0.035)


def circle(radius, x, y):
    return CS.circle(radius, CIRCLE_SEGMENTS).translate((x, y))


def outline_offset(profile, distance):
    return profile.offset(distance, mf.JoinType.Round, circular_segments=32).simplify(0.008)


def box(width, height, x=0, y=0):
    return CS.square((width, height), True).translate((x, y))


def capsule(points, radius):
    result = CS()
    for p, q in zip(points, points[1:]):
        vector = np.asarray(q) - p
        length = np.linalg.norm(vector)
        if length > 1e-8:
            angle = math.degrees(math.atan2(vector[1], vector[0]))
            middle = (np.asarray(p) + q) / 2
            result += box(length, radius * 2).rotate(angle).translate(middle)
        result += CS.circle(radius, 24).translate(p)
    return result + CS.circle(radius, 24).translate(points[-1])


def filled(profile, low, high):
    if profile.is_empty():
        return mf.Manifold()
    return profile.extrude(high - low).translate((0, 0, low))


def pendant():
    outline = shape("outline")
    eyelets = circle(58.4, 479, -241) + circle(58.4, 1044, -241)
    outer = outline_offset(outline, 23.5) + eyelets
    x0, y0, x1, y1 = outer.bounds()
    scale = 180 / (x1 - x0)

    def mm(profile):
        return profile.translate((-x0, -y0)).scale((scale, scale)).simplify(0.008)

    holes = circle(5 / scale, 479, -241) + circle(5 / scale, 1044, -241)
    body = mm(outer - holes)
    red_boundary = mm(outline_offset(outline, 7.5) - holes)
    gold_border = body - red_boundary
    core = outline_offset(red_boundary, -1.2)
    red_border = red_boundary - core

    ribbons = [shape("years-ribbon"), shape("name-ribbon")]
    ribbon_edges = [mm(outline_offset(p, d)) for p, d in zip(ribbons, (6, 6.5))]
    ribbon_faces = [mm(outline_offset(p, -d)) for p, d in zip(ribbons, (6, 6.5))]
    ribbon_area = ribbon_edges[0] + ribbon_edges[1]
    red_ribbons = ribbon_faces[0] + ribbon_faces[1]
    gold_trim = ribbon_area - red_ribbons

    letter_a = shape("letter-a", True)
    wordmark = shape("path9", True) + letter_a + shape("path10") + (
        letter_a.translate((162, 0)) + shape("path11", True) +
        letter_a.translate((374, 0)))
    red_art = mm(wordmark + shape("path17"))
    dark_art = mm(
        shape("path4") + shape("path5") + shape("path6") + shape("path7", True)
        + circle(5, 556, -344) + shape("path8") + shape("text11")
        + shape("text12") + shape("text17") + shape("text18")
    )
    # Thicken fine serifs, the registration marks, and the olive branch slightly.
    dark_art = outline_offset(dark_art, 0.065)
    heartbeat = CS()
    for points in path_points("heart"):
        heartbeat += capsule(points, 3.25)
    ribbon_text = mm(
        shape("text13") + shape("text14")
        + heartbeat.scale((0.95, 0.95)).translate((389, -812))
        + heartbeat.scale((0.95, 0.95)).translate((1131, -812))
    )
    number = mm(outline_offset(shape("path15") + shape("path16", True), 1.25))
    red_ribbons -= number
    merged_trim = gold_trim + number
    gold_trim = merged_trim - number
    ribbon_text -= number
    red_art -= ribbon_area + number
    dark_art -= ribbon_area + number

    # Continue the appropriate color beneath raised features with an exact
    # shared interface. All elevations are measured from the flat underside.
    white_under_text = ribbon_text - (red_ribbons + gold_trim)
    red_under_text = ribbon_text ^ red_ribbons
    gold_under_text = ribbon_text ^ gold_trim
    white = filled(body, 0, 4) + filled(white_under_text, 4, 5.60)
    white += filled(red_under_text, 4.48, 5.60)
    white += filled(gold_under_text, 5.12, 5.60)
    red = filled((red_border + red_art) - white_under_text, 4, 5.12)
    red += filled(red_ribbons, 4, 4.48)
    eyelet_caps = outline_offset(mm(eyelets - holes) ^ gold_border, -0.025)
    gold = filled(gold_border + merged_trim, 4, 5.12)
    gold += filled(eyelet_caps + number, 5.12, 5.92)
    gold += filled(eyelet_caps + outline_offset(number, -0.12), 5.92, 6.08)
    gray = filled(dark_art, 4, 5.12)
    return [white, red, gold, gray]


def rounded_rect(width, height, radius):
    return outline_offset(box(width - 2 * radius, height - 2 * radius), radius)


def snap_pair(clearance, kind):
    """C body and removable split-pin gate. Gate prints pin side up."""
    is_connector = kind == "connector"
    is_clasp = kind == "clasp"
    width, height = (34, 24) if is_connector else (45, 30)
    stock = 5 if is_connector else 6
    radius = height * 0.40
    top = height / 2 - stock / 2
    centers = (-6.75, 6.75)
    ring = rounded_rect(width, height, radius)
    ring -= rounded_rect(width - 2 * stock, height - 2 * stock, radius - stock)
    ring -= box(7.4, stock + 1, 0, top)
    socket = 1.68 if is_connector else 1.82
    gate_thickness = 1.6 if is_connector else 1.76
    recess_z = stock - gate_thickness
    gate_half_height = (stock - 0.5) / 2
    gate_profile = rounded_rect(21.5, 2 * gate_half_height, 0.7).translate((0, top))
    recess = box(21.82, stock + 1, 0, top)
    # One-layer edge breaks on the two faces keep the profile support-free.
    body = filled(outline_offset(ring, -0.18), 0, 0.16)
    body += filled(ring, 0.16, recess_z)
    body += filled(ring - recess, recess_z, stock - 0.16)
    body += filled(outline_offset(ring - recess, -0.18), stock - 0.16, stock)

    gate = filled(gate_profile, 0, gate_thickness)
    if is_clasp:
        pull_tab = rounded_rect(9, 4.8, 1.25).translate((0, top + gate_half_height + 1.15))
        gate += filled(pull_tab, 0, gate_thickness)
    for x in centers:
        # The split bead seats just past a tapered retaining throat.
        constriction = socket - (0.12 if is_clasp else 0.22)
        bore_profile = CS([[(0, -0.1), (socket, -0.1), (socket, 0.42),
                            (constriction, 0.70), (socket, 1.05),
                            (socket, stock + 0.1), (0, stock + 0.1)]])
        bore = bore_profile.revolve(48)
        body -= bore.translate((x, top, 0))

        pin = socket - clearance / 2
        tip = constriction + (0.06 if is_clasp else 0.15)
        pin_height = recess_z - 0.60
        shank = mf.Manifold.cylinder(pin_height + 0.04, pin, circular_segments=48)
        ramp = mf.Manifold.cylinder(0.32, pin, tip, 48).translate((0, 0, pin_height))
        nose = mf.Manifold.cylinder(0.32, tip, constriction - 0.10, 48)
        nose = nose.translate((0, 0, pin_height + 0.32))
        post = (shank + ramp + nose).translate((x, top, gate_thickness - 0.02))
        slit = filled(box(0.76, pin * 2.7, x, top), gate_thickness + 0.32, stock + 1)
        gate += post - slit
    return body, gate.translate((0, -top, 0))


def make_mesh(solid):
    assert solid.status() == mf.Error.NoError
    data = solid.simplify(0.0006).to_mesh64()
    # Weld under the same float32 precision used by binary STL.
    mesh = trimesh.Trimesh(data.vert_properties[:, :3].astype(np.float32),
                           data.tri_verts, process=True)
    mesh.update_faces(mesh.nondegenerate_faces(height=0))
    mesh.update_faces(mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0
    # The STL format stores float32 coordinates, so also check those coordinates.
    reloaded = trimesh.load_mesh(trimesh.util.wrap_as_stream(mesh.export(file_type="stl")), file_type="stl")
    assert reloaded.is_watertight and reloaded.is_winding_consistent
    return mesh


def print_pair(clearance, kind):
    body, gate = snap_pair(clearance, kind)
    return [make_mesh(body), make_mesh(gate.translate((0, -21, 0)))]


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
        archive.writestr("Metadata/project_settings.config", (HERE / "project_settings.json").read_bytes())


def pair_item(name, pair, color, x, y):
    return Item(name, [("C body", pair[0], color), ("Removable snap gate", pair[1], color)], x, y)


def main():
    colors = pendant()
    for i, a in enumerate(colors):
        for b in colors[i + 1:]:
            assert abs((a ^ b).volume()) < 1e-6, "Overlapping color volumes"
    meshes = [make_mesh(solid) for solid in colors]
    for name, mesh in zip(COLOR_NAMES, meshes):
        mesh.export(HERE / f"Beth_Ball_Pendant_{name}.stl")
    y_size = meshes[0].extents[1]
    pend = Item("Beth Ball BAYADA pendant",
                [(name.replace("_", " "), mesh, i)
                 for i, (name, mesh) in enumerate(zip(COLOR_NAMES, meshes))],
                38, (256 - y_size) / 2)
    project("Beth_Ball_Pendant_Multicolor.3mf", [("Pendant", [pend])])

    link = print_pair(0.30, "link")
    connector = print_pair(0.30, "connector")
    clasp = print_pair(0.30, "clasp")
    for filename, pair in [("Link", link), ("Connector", connector), ("Quick_Release", clasp)]:
        trimesh.util.concatenate(pair).export(HERE / f"Hype_Chain_{filename}.stl")
    gold_links = [pair_item(f"Gold link {i+1:02}", link, 2, 33 + i % 4 * 62, 55 + i // 4 * 64)
                  for i in range(8)]
    for i in range(2):
        gold_links.append(pair_item(f"Pendant connector {i+1}", connector, 2, 33 + i * 62, 183))
    red_links = [pair_item(f"Red link {i+1:02}", link, 1, 33 + i % 4 * 62, 55 + i // 4 * 64)
                 for i in range(8)]
    red_links.append(pair_item("Rear pull-tab clasp", clasp, 1, 95, 183))
    project("Beth_Ball_BAYADA_20_Year_Hype_Chain.3mf", [
        ("Pendant", [pend]), ("Gold chain links", gold_links), ("Red chain links", red_links)])

    samples = [pair_item(f"{gap:.2f} mm diametral clearance", print_pair(gap, "link"), 2,
                         75 + i % 2 * 105, 75 + i // 2 * 95)
               for i, gap in enumerate((0.20, 0.25, 0.30, 0.35))]
    project("Hype_Chain_Link_Fit_Test.3mf", [("Snap fit test", samples)])
    print(json.dumps({
        "pendant_mm": [round(value, 3) for value in trimesh.util.concatenate(meshes).extents],
        "attachment_bore_mm": 10,
        "pendant_triangle_counts": dict(zip(COLOR_NAMES, [len(mesh.faces) for mesh in meshes])),
        "pairwise_color_intersections_mm3": [
            abs((a ^ b).volume()) for i, a in enumerate(colors) for b in colors[i + 1:]
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
