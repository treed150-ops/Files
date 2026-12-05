"""Repair the supplied six-head Bambu Studio ornament and add an original Max."""

import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path

import matplotlib
from lxml import etree as E

matplotlib.use("Agg")
import numpy as np
import shapely as s
import trimesh as t
from matplotlib import pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path as PlotPath
from PIL import Image
from shapely import STRtree
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon


def xml(z, n):
    r = E.fromstring(z.read(n))
    for e in r.iter():
        e.tag = E.QName(e.tag).localname
    return r


def trans(e):
    v = np.fromstring(e.get("transform"), sep=" ").reshape(4, 3)
    return v[:3], v[3]


def parts(z):
    root = xml(z, "3D/3dmodel.model")
    objects = xml(z, "3D/Objects/object_1.model")
    settings = xml(z, "Metadata/model_settings.config")
    build = trans(root.find("build/item"))

    for c, o, p in zip(
        root.findall(".//component"),
        objects.findall("resources/object"),
        settings.findall("object/part"),
        strict=True,
    ):
        assert c.get("objectid") == o.get("id") == p.get("id")
        a, b = trans(c)
        v = np.array(
            [
                [float(e.get(k)) for k in "xyz"]
                for e in o.findall("mesh/vertices/vertex")
            ]
        )
        f = np.array(
            [
                [int(e.get(k)) for k in ("v1", "v2", "v3")]
                for e in o.findall("mesh/triangles/triangle")
            ]
        )
        v = (v @ a + b) @ build[0] + build[1]
        m = t.Trimesh(v, f, process=True, validate=True)
        yield int(o.get("id")), int(p.find('metadata[@key="extruder"]').get("value")), m


def footprint(m, z):
    tri = m.triangles
    xy = tri[np.all(abs(tri[:, :, 2] - z) < 1e-4, axis=1), :, :2]
    polys = s.polygons(xy)
    return s.union_all(polys[s.area(polys) > 1e-8], grid_size=0.002)


def build_regions(parts_data):
    result = {}
    for i, c, m in parts_data:
        shape = footprint(m, 4)
        result[i] = (c, shape, footprint(m, 0) if i <= 10 else None)
    return result


def curve(start, *segments):
    points = [start]
    for a, b, end in segments:
        t = np.linspace(0, 1, 25)[1:, None]
        points.extend(
            (1 - t) ** 3 * points[-1]
            + 3 * (1 - t) ** 2 * t * a
            + 3 * (1 - t) * t * t * b
            + t**3 * end
        )
    return Polygon(points)


def ellipse(x, y, rx, ry, angle=0):
    from shapely.affinity import rotate, scale

    return rotate(scale(s.Point(x, y).buffer(1, quad_segs=24), rx, ry), angle)


def stroke(points, width):
    return LineString(points).buffer(width / 2, quad_segs=10)


def art(x, y):
    head = curve(
        (-10, 6),
        ((-10, 12), (-5, 15), (0, 14)),
        ((7, 15), (11, 10), (10, 4)),
        ((13, 1), (10, -6), (5, -7)),
        ((1, -10), (-5, -8), (-8, -5)),
        ((-11, -3), (-13, 2), (-10, 6)),
    )
    left = curve(
        (-8, 12),
        ((-13, 16), (-19, 11), (-18, 6)),
        ((-17, 3), (-21, -3), (-17, -7)),
        ((-12, -11), (-9, -5), (-9, 0)),
        ((-8, 4), (-6, 10), (-8, 12)),
    )
    right = curve(
        (8, 12),
        ((15, 16), (19, 10), (18, 5)),
        ((20, 0), (18, -7), (15, -8)),
        ((11, -10), (9, -5), (9, -1)),
        ((8, 4), (6, 10), (8, 12)),
    )
    antler = curve(
        (-1, 12),
        ((-3, 16), (-4, 22), (-2, 26)),
        ((-1, 29), (3, 28), (3, 26)),
        ((2, 23), (2, 21), (3, 21)),
        ((5, 21), (6, 24), (8, 24)),
        ((11, 24), (11, 20), (8, 18)),
        ((5, 17), (5, 14), (5, 12)),
        ((3, 10), (1, 10), (-1, 12)),
    )
    band = curve(
        (-5, 13),
        ((-2, 16), (4, 16), (7, 13)),
        ((7, 12), (6, 11), (5, 11)),
        ((1, 13), (-2, 12), (-4, 11)),
        ((-5, 11), (-6, 12), (-5, 13)),
    )
    collar = curve(
        (-8, -5),
        ((-4, -7), (4, -9), (9, -5)),
        ((11, -5), (11, -8), (8, -10)),
        ((3, -13), (-3, -13), (-8, -10)),
        ((-10, -8), (-10, -6), (-8, -5)),
    )
    tag = ellipse(1, -12, 2.25, 2.65)
    link = stroke([(0, 25), (0, 34)], 5.4)
    outlines = s.union_all(
        [p.buffer(0.85) for p in [antler, head, left, right, collar, tag]]
    )
    mask = s.union_all([outlines, link]).buffer(1.55)
    face_details = s.union_all(
        [
            ellipse(-4.5, 6, 1.32, 2.05, -13),
            ellipse(4.1, 6.4, 1.30, 2.05, 13),
            ellipse(0.5, 1.2, 3.0, 1.69),
            stroke([(0.5, 0), (0.5, -2), (-0.4, -3), (-2, -3.3)], 0.75),
            stroke([(0.5, -2), (1.6, -3), (3, -3), (4.1, -2.2)], 0.75),
        ]
    )
    layers = [
        (1, link),
        (2, outlines),
        (1, antler),
        (1, head),
        (2, left),
        (2, right),
        (4, band),
        (4, collar),
        (2, tag.buffer(0.67)),
        (1, tag),
        (2, face_details),
        (1, ellipse(-4.8, 6.75, 0.42, 0.5)),
        (1, ellipse(3.8, 7.15, 0.42, 0.5)),
    ]
    return translate(mask, x, y), [(c, translate(p, x, y)) for c, p in layers]


COLORS = {1: "#ffffff", 2: "#18171a", 3: "#a3c334", 4: "#c72d2e"}


def draw(ax, g, color):
    for p in s.get_parts(g):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        p = s.orient_polygons(p)
        v = []
        code = []
        for r in [p.exterior, *p.interiors]:
            pts = r.coords[:]
            v += pts
            code += (
                [PlotPath.MOVETO]
                + [PlotPath.LINETO] * (len(pts) - 2)
                + [PlotPath.CLOSEPOLY]
            )
        ax.add_patch(PathPatch(PlotPath(v, code), facecolor=color, lw=0))


def render(regions, path):
    fig, ax = plt.subplots(figsize=(7, 9), facecolor="#cfdae5")
    ax.set_facecolor("#cfdae5")
    for g, c in regions:
        draw(ax, g, c)
    ax.autoscale()
    ax.set_aspect("equal")
    ax.grid(alpha=0.17)
    fig.savefig(path, format="png", dpi=135, bbox_inches="tight")
    plt.close(fig)


def polys(p):
    if isinstance(p, Polygon):
        if not p.is_empty:
            yield p
    elif hasattr(p, "geoms"):
        for q in p.geoms:
            yield from polys(q)


def clean(p, min_area=0.015):
    return s.union_all(
        [
            Polygon(a.exterior, [r for r in a.interiors if Polygon(r).area >= min_area])
            for a in polys(s.make_valid(p))
            if a.area >= min_area
        ],
        grid_size=0.005,
    )


def u(geoms):
    return s.union_all(list(geoms))


def d(a, b):
    return u(polys(s.difference(a, b)))


def intersection(a, b):
    return u(polys(s.intersection(a, b)))


def extrude(geom, zlo, zhi):
    result = []
    for polygon in polys(geom):
        polygon = s.orient_polygons(polygon)
        triangles = s.constrained_delaunay_triangles(polygon)
        points = np.array([list(tri.exterior.coords)[:3] for tri in triangles.geoms])
        assert len(points), polygon.area
        vertices, faces = np.unique(points.reshape(-1, 2), axis=0, return_inverse=True)
        faces = faces.reshape(-1, 3)
        a, b, c = vertices[faces].transpose(1, 0, 2)
        clockwise = (
            (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1])
            - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        ) < 0
        faces[clockwise] = faces[clockwise, ::-1]
        assert np.all(np.unique(faces, axis=0).shape == faces.shape)
        edges = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
        _, inv, counts = np.unique(
            np.sort(edges, axis=1), axis=0, return_inverse=True, return_counts=True
        )
        a, b = edges[counts[inv] == 1].T
        n = len(vertices)
        solid_faces = np.vstack(
            [
                faces[:, ::-1],
                faces + n,
                np.column_stack([a, b, b + n]),
                np.column_stack([a, b + n, a + n]),
            ]
        )
        solid_vertices = np.vstack(
            [
                np.column_stack([vertices, np.full(n, zlo)]),
                np.column_stack([vertices, np.full(n, zhi)]),
            ]
        )
        m = t.Trimesh(solid_vertices, solid_faces, process=False)
        assert m.is_volume, (polygon.area, m.is_watertight, m.is_winding_consistent)
        result.append(m)
    return t.util.concatenate(result)


def prepared(parts_data):
    data = build_regions(parts_data)
    backing = clean(
        u(b for _, _, b in data.values() if b is not None and b.area > 0.4)
        .buffer(0.016)
        .buffer(-0.016)
        .simplify(0.013, preserve_topology=True),
        0.12,
    )
    original_backing = backing
    max_mask, max_layers = art(114, 16)
    backing = clean(
        u([backing, max_mask])
        .buffer(0.028)
        .buffer(-0.028)
        .simplify(0.016, preserve_topology=True),
        0.10,
    )
    assert backing.geom_type == "Polygon"
    layers = []
    for i, (color, p, _) in data.items():
        if 10 < i < 92:
            p = clean(
                p.buffer(0.014).buffer(-0.014).simplify(0.012, preserve_topology=True)
            )
            if p.area:
                layers.append((color, p))
    # The tilted text intersects the top layer. Set its footprint flush with the rest of the art.
    for i, c, m in parts_data:
        if i == 92:
            tri = m.triangles[:, :, :2]
            px = s.polygons(tri)
            original_text = clean(u(px[s.area(px) > 1e-7]), 0.012)
            layers.append((2, original_text))
    layers += [
        (c, d(p, original_backing) if j == 0 else p)
        for j, (c, p) in enumerate(max_layers)
    ]
    assigned = {}
    uncovered = backing
    for c, shape in reversed(layers):
        if c == 1:
            shape = intersection(shape, uncovered)
        else:
            shape = clean(intersection(shape, uncovered), 0.018)
            shape = intersection(shape, uncovered)
        if shape.is_empty:
            continue
        assigned.setdefault(c, []).append(shape)
        uncovered = d(uncovered, shape)
    assigned.setdefault(1, []).append(uncovered)
    # Return tiny decorative fragments to the white face instead of creating unprintable shells.
    regions = {}
    for c in (2, 3, 4):
        combined = u(assigned[c])
        regions[c] = u(p for p in polys(combined) if p.area >= 0.04)
    regions[1] = d(backing, u(regions.values()))
    for c, p in regions.items():
        print("area", c, p.area, flush=True)
    for c, p in regions.items():
        for c2, p2 in regions.items():
            if c < c2:
                assert p.intersection(p2).area < 0.06
    assert backing.symmetric_difference(u(regions.values())).area < 0.09
    return backing, regions


def snap(backing, regions):
    backing = s.set_precision(backing, 0.01)
    color_shapes = [s.set_precision(regions[c], 0.01) for c in (2, 3, 4)]
    network = s.union_all(
        [backing.boundary, *[g.boundary for g in color_shapes]], grid_size=0.01
    )
    cells = s.get_parts(s.polygonize(s.get_parts(network)))
    inside = [p for p in cells if backing.covers(p.representative_point())]
    print("cells", len(inside), flush=True)
    index = STRtree(inside)
    buckets = {c: [] for c in range(1, 5)}
    colors = []
    for p in inside:
        pt = p.representative_point()
        colors.append(
            max((c for c, g in zip((2, 3, 4), color_shapes) if g.covers(pt)), default=1)
        )
    for i, p in enumerate(inside):
        color = colors[i]
        if p.area < 0.04:
            candidates = [
                (p.boundary.intersection(inside[j].boundary).length, j)
                for j in index.query(p)
                if j != i and inside[j].area >= 0.04
            ]
            if candidates:
                length, j = max(candidates)
                if length > 0.005:
                    color = colors[j]
        buckets[color].append(p)
    result = {c: s.union_all(g) for c, g in buckets.items()}
    approx = s.union_all(list(result.values()))
    assert backing.symmetric_difference(approx).area < 0.04
    assert abs(sum(p.area for p in result.values()) - approx.area) < 1e-6, (
        sum(p.area for p in result.values()),
        approx.area,
    )
    return approx, result


CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
BAMBU = "http://schemas.bambulab.com/package/2021"
NAME = "Six Grinch Heads with Max"
SLOTS = ["White", "Black", "Green", "Red"]
HEX = ["#FFFFFFFF", "#050506FF", "#A3C334FF", "#C72D2EFF"]


def make_project(z, path, backing, regions, preview):
    root = E.Element(
        "model", nsmap={None: CORE, "BambuStudio": BAMBU}, unit="millimeter"
    )
    for k, v in [
        ("Application", "BambuStudio-01.10.01.50"),
        ("BambuStudio:3mfVersion", "1"),
        ("Title", NAME),
        ("Designer", "Sh^ts'N'Giggles3d"),
        ("License", "Standard Digital File License"),
        (
            "Description",
            "Repair and original Max addition to Personalized Grinch family Ornament 2-6 heads.",
        ),
    ]:
        E.SubElement(root, "metadata", name=k).text = v
    resources = E.SubElement(root, "resources")
    materials = E.SubElement(resources, "basematerials", id="20")
    for label, hexcode in zip(SLOTS, HEX, strict=True):
        E.SubElement(materials, "base", name=label, displaycolor=hexcode)
    config = E.Element("config")
    parent = E.SubElement(config, "object", id="6")
    E.SubElement(parent, "metadata", key="name", value=NAME)
    E.SubElement(parent, "metadata", key="extruder", value="1")
    xmin, ymin, xmax, ymax = backing.bounds
    plate_offset = [128 - (xmin + xmax) / 2, 128 - (ymin + ymax) / 2, 0]
    geometry = [
        (1, backing, 0, "White backing"),
        *((c, regions[c], 3, SLOTS[c - 1] + " face layer") for c in range(1, 5)),
    ]
    for identifier, (color, shape, zlo, label) in enumerate(geometry, 1):
        print("extruding", label, len(list(polys(shape))), flush=True)
        mesh = extrude(shape, zlo, zlo + (3 if identifier == 1 else 1))
        mesh.apply_translation(plate_offset)
        assert (
            mesh.is_volume
            and abs(mesh.volume - shape.area * (3 if identifier == 1 else 1)) < 0.002
        )
        ob = E.SubElement(
            resources,
            "object",
            id=str(identifier),
            type="model",
            name=label,
            pid="20",
            pindex=str(color - 1),
        )
        body = E.SubElement(ob, "mesh")
        vertices = E.SubElement(body, "vertices")
        triangles = E.SubElement(body, "triangles")
        for x, y, zz in mesh.vertices:
            E.SubElement(vertices, "vertex", x=f"{x:.9f}", y=f"{y:.9f}", z=f"{zz:.4f}")
        for a, b, c in mesh.faces:
            E.SubElement(triangles, "triangle", v1=str(a), v2=str(b), v3=str(c))
        part = E.SubElement(parent, "part", id=str(identifier), subtype="normal_part")
        E.SubElement(part, "metadata", key="name", value=label)
        E.SubElement(part, "metadata", key="extruder", value=str(color))
    group = E.SubElement(resources, "object", id="6", type="model", name=NAME)
    components = E.SubElement(group, "components")
    for identifier in range(1, 6):
        E.SubElement(components, "component", objectid=str(identifier))
    build = E.SubElement(root, "build")
    E.SubElement(build, "item", objectid="6", printable="1")
    plate = E.SubElement(config, "plate")
    for k, v in [
        ("plater_id", "1"),
        ("plater_name", ""),
        ("locked", "false"),
        ("thumbnail_file", "Metadata/plate_1.png"),
    ]:
        E.SubElement(plate, "metadata", key=k, value=v)
    instance = E.SubElement(plate, "model_instance")
    for k, v in [("object_id", "6"), ("instance_id", "0"), ("identify_id", "1111")]:
        E.SubElement(instance, "metadata", key=k, value=v)
    assemble = E.SubElement(config, "assemble")
    E.SubElement(
        assemble,
        "assemble_item",
        object_id="6",
        instance_id="0",
        transform="1 0 0 0 1 0 0 0 1 0 0 0",
        offset="0 0 0",
    )
    types = z.read("[Content_Types].xml")
    relationship = E.fromstring(z.read("_rels/.rels"))
    for child in list(relationship)[1:]:
        relationship.remove(child)
    E.SubElement(
        relationship,
        relationship[0].tag,
        Target="/Metadata/plate_1.png",
        Id="rel-2",
        Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail",
    )
    im = Image.open(preview)
    im.thumbnail((512, 512))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    settings = json.loads(z.read("Metadata/project_settings.config"))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as out:
        for name, element in [
            ("3D/3dmodel.model", root),
            ("Metadata/model_settings.config", config),
            ("_rels/.rels", relationship),
        ]:
            out.writestr(
                name,
                E.tostring(
                    element, encoding="UTF-8", xml_declaration=True, pretty_print=True
                ),
            )
        out.writestr("[Content_Types].xml", types)
        out.writestr("Metadata/plate_1.png", buf.getvalue())
        out.writestr("Metadata/project_settings.config", json.dumps(settings, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original 6_head_grinch(3).3mf")
    parser.add_argument("output", type=Path, help="Path for the repaired 3MF")
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a different output path to preserve the source.")
    if (
        hashlib.sha256(args.source.read_bytes()).hexdigest()
        != "9b3f5b9ee011a701646ec889eaf83e1150448b4e26b91d391a2b144c84be1c94"
    ):
        parser.error(
            "This repair expects the original 6_head_grinch(3).3mf with the existing mom label."
        )
    with zipfile.ZipFile(args.source) as source:
        backing, regions = snap(*prepared(list(parts(source))))
        preview = io.BytesIO()
        render([(regions[c], COLORS[c]) for c in range(1, 5)], preview)
        preview.seek(0)
        make_project(source, args.output, backing, regions, preview)


if __name__ == "__main__":
    main()
