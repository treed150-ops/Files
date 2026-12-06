"""Vector shapes and 3MF/STL export, adapted from Snowman_Couple/ornament.py."""
from math import cos, sin, radians
from zipfile import ZipFile, ZIP_DEFLATED
import json
import xml.etree.ElementTree as ET

import manifold3d as m
import numpy as np
import shapely as s
from shapely.geometry import Polygon
from shapely.ops import unary_union
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

def bezier(points, count=16):
    a = np.asarray(points, dtype=float)
    t = np.linspace(0, 1, count + 1)[:, None]
    while len(a.shape) == 2 or a.shape[1] > 1:
        if a.ndim == 2:
            a = a[None, :, :]
        a = a[:, :-1] * (1 - t[:, None, :]) + a[:, 1:] * t[:, None, :]
    return a[1:, 0, :].tolist()


def path(start, *segments):
    points = [start]
    for segment in segments:
        if len(segment) == 2 and isinstance(segment[0], (int, float)):
            points.append(segment)
        else:
            points.extend(bezier([points[-1], *segment]))
    return points


def shape(start, *segments):
    return m.CrossSection([path(start, *segments)], m.FillRule.EvenOdd)


def line(points, width):
    from shapely.geometry import LineString
    return section(LineString(points).buffer(width / 2, quad_segs=9))


def stroke(width, start, *segments):
    return line(path(start, *segments), width)


def ellipse(x, y, rx, ry, tilt=0, n=96):
    return m.CrossSection.circle(1, n).scale((rx, ry)).rotate(tilt).translate((x, y))


def union(*parts):
    return m.CrossSection.batch_boolean(parts, m.OpType.Add)


def section(geometry):
    contours = []
    for p in s.get_parts(s.orient_polygons(geometry)):
        if p.geom_type == "Polygon" and p.area > 1e-10:
            contours.append(np.asarray(p.exterior.coords)[:-1])
            contours.extend(np.asarray(r.coords)[:-1] for r in p.interiors)
    return m.CrossSection(contours)


def planar(cross):
    rings = [Polygon(r) for r in cross.to_polygons()]
    exteriors = [p for p in rings if s.is_ccw(p.exterior)]
    holes = [p for p in rings if not s.is_ccw(p.exterior)]
    return unary_union([
        Polygon(p.exterior, [h.exterior for h in holes if p.contains(h)])
        for p in exteriors
    ])


def flake(x, y, radius, width, angle=0):
    def point(distance, direction):
        return (distance * cos(radians(direction)), distance * sin(radians(direction)))

    arms = []
    for d in range(angle, angle + 360, 60):
        t = point(radius * .64, d)
        arms.append(line([(0, 0), point(radius, d)], width))
        for sign in (-1, 1):
            branch = point(radius * .29, d + 52 * sign)
            arms.append(line([t, (t[0] + branch[0], t[1] + branch[1])], width * .90))
    return union(*arms).translate((x, y))


def leaf(x, y, scale, angle):
    form = shape((0, 0), ((2.7, 2.1), (3.2, 3.8), (3.2, 5.1)),
                 ((5.0, 4.3), (7.1, 5.1), (8.0, 5.9)),
                 ((8.4, 4.3), (10.0, 3.7), (12.3, 3.5)),
                 ((10.6, 2.1), (10.4, .8), (10.8, -.6)),
                 ((9.0, -.2), (7.4, -.9), (6.9, -2.4)),
                 ((5.6, -.5), (2.7, -.3), (0, 0)))
    vein = stroke(.86, (2.1, .5), ((4.5, .9), (7.6, 2.3), (10.2, 3.05)))
    return tuple(g.scale((scale, scale)).rotate(angle).translate((x, y)) for g in (form, vein))


class OutlinePen(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.rings = []
        self.current = []

    def _moveTo(self, p):
        self.current = [p]

    def _lineTo(self, p):
        self.current.append(p)

    def _qCurveToOne(self, p, q):
        self.current.extend(bezier([self.current[-1], p, q], 9))

    def _curveToOne(self, p, q, r):
        self.current.extend(bezier([self.current[-1], p, q, r], 12))

    def _closePath(self):
        if len(self.current) > 2:
            self.rings.append(self.current)

    _endPath = _closePath


def lettering(text, size, position, width, font_file):
    font = TTFont(font_file)
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    cursor = 0
    letters = []
    for char in text:
        if ord(char) not in cmap:
            raise ValueError(f"Font has no glyph for {char!r}")
        glyph = glyphs[cmap[ord(char)]]
        pen = OutlinePen(glyphs)
        glyph.draw(pen)
        if pen.rings:
            letters.append(m.CrossSection(pen.rings, m.FillRule.NonZero)
                           .translate((cursor, 0)).scale((scale, scale)))
        cursor += glyph.width
    if not letters:
        return m.CrossSection()
    raw = union(*letters)
    left, bottom, right, top = raw.bounds()
    shrink = min(1, (width - .60) / (right - left))
    artwork = raw.translate((-(left + right) / 2, -(bottom + top) / 2))
    return artwork.scale((shrink, shrink)).offset(.19, m.JoinType.Round, 2, 16).translate(position)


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
