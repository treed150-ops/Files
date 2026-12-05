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
from shapely.affinity import rotate, scale, translate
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
    return rotate(scale(s.Point(x, y).buffer(1, quad_segs=24), rx, ry), angle)


def stroke(points, width):
    return LineString(points).buffer(width / 2, quad_segs=10)


def art(x, y, factor):
    left_ear = curve(
        (-10, 10),
        ((-22, 8), (-23, -6), (-18, -12)),
        ((-15, -16), (-14, -12), (-15, -7)),
        ((-16, -1), (-16, 3), (-10, 5)),
        ((-7, 7), (-8, 10), (-10, 10)),
    )
    right_ear = curve(
        (11, 10),
        ((20, 11), (23, 4), (20, -7)),
        ((18, -13), (15, -12), (16, -7)),
        ((17, -1), (14, 4), (10, 5)),
        ((8, 7), (9, 10), (11, 10)),
    )
    head = curve(
        (-11, 9),
        ((-8, 13), (-8, 22), (-2, 24)),
        ((2, 26), (6, 23), (8, 20)),
        ((11, 17), (10, 12), (12, 11)),
        ((17, 11), (20, 8), (18, 5)),
        ((17, 1), (11, 0), (8, -4)),
        ((5, -8), (3, -8), (3, -10)),
        ((3, -12), (7, -12), (8, -14)),
        ((3, -15), (-3, -15), (-7, -14)),
        ((-6, -12), (-2, -12), (-2, -10)),
        ((-3, -8), (-7, -6), (-10, -3)),
        ((-13, 0), (-20, 0), (-18, 4)),
        ((-17, 7), (-14, 8), (-11, 9)),
    )
    antler = curve(
        (0, 23),
        ((-5, 27), (-10, 28), (-15, 30)),
        ((-19, 32), (-21, 34), (-19, 36)),
        ((-17, 37), (-13, 34), (-10, 33)),
        ((-8, 33), (-12, 39), (-9, 40)),
        ((-7, 41), (-5, 37), (-3, 34)),
        ((-1, 30), (1, 29), (3, 29)),
        ((6, 30), (8, 33), (9, 36)),
        ((10, 39), (13, 38), (12, 35)),
        ((12, 32), (11, 31), (13, 32)),
        ((16, 33), (20, 36), (21, 33)),
        ((21, 30), (16, 29), (12, 28)),
        ((9, 27), (6, 26), (4, 23)),
        ((3, 22), (1, 22), (0, 23)),
    )
    left_eye = curve(
        (-9, 10),
        ((-6, 10), (-4, 12), (-1, 13)),
        ((-1, 9), (-2, 6), (-5, 6)),
        ((-7, 6), (-8, 8), (-9, 10)),
    )
    right_eye = curve(
        (1, 13),
        ((4, 12), (7, 11), (9, 11)),
        ((8, 8), (7, 6), (4, 6)),
        ((2, 6), (1, 9), (1, 13)),
    )
    muzzle = curve(
        (-12, 4),
        ((-8, 7), (-4, 4), (-1, 4)),
        ((4, 5), (8, 8), (12, 6)),
        ((14, 5), (13, 3), (11, 2)),
        ((8, 0), (6, -4), (3, -5)),
        ((-1, -7), (-4, -4), (-6, -2)),
        ((-8, 1), (-10, 3), (-12, 4)),
    )
    nose = curve(
        (1, 1),
        ((3, 3), (6, 4), (7, 2)),
        ((8, 0), (5, -2), (3, -2)),
        ((1, -2), (0, -1), (1, 1)),
    )
    linework = u(
        [
            stroke([(-10, 11), (-6, 14), (-2, 17)], 0.85),
            stroke([(1, 18), (4, 15), (8, 14)], 0.85),
            stroke([(-2, 22), (-5, 21), (-7, 19)], 0.7),
            stroke([(2, 23), (5, 21), (6, 19)], 0.7),
            stroke([(-14, 4), (-12, 5), (-10, 5)], 0.75),
            stroke([(12, 7), (14, 7), (15, 6)], 0.75),
        ]
    )
    outline = u(p.buffer(0.8) for p in (left_ear, right_ear, head, antler))
    mask = scale(outline, factor, factor, origin=(0, 0)).buffer(1.45)
    layers = [
        (2, outline),
        (5, antler),
        (5, head.buffer(0.03)),
        (2, head.boundary.buffer(0.55)),
        (2, left_eye.buffer(0.55)),
        (2, right_eye.buffer(0.55)),
        (1, left_eye),
        (1, right_eye),
        (2, intersection(left_eye, ellipse(-4.7, 10, 2.4, 3.2))),
        (2, intersection(right_eye, ellipse(4.6, 10.5, 2.3, 3.1))),
        (2, muzzle.boundary.buffer(0.5)),
        (5, muzzle),
        (2, muzzle.boundary.buffer(0.48)),
        (2, nose),
        (5, nose.buffer(-0.63)),
        (2, linework),
    ]
    scaled_layers = [
        (color, translate(scale(shape, factor, factor, origin=(0, 0)), x, y))
        for color, shape in layers
    ]
    footprint = translate(mask, x, y)
    return footprint, [(1, footprint), *scaled_layers]


COLORS = {1: "#ffffff", 2: "#18171a", 3: "#a3c334", 4: "#c72d2e", 5: "#DFA64C"}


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
    max_mask, max_layers = art(168.5, 92, factor=0.72)
    assert backing.intersection(max_mask).area > 20
    original_perimeter = Polygon(backing.exterior)
    joined = u([backing, max_mask])
    assert isinstance(joined, Polygon)
    # Close the pockets formed between Max and the two neighboring heads.
    # Keep the original hanging hole and the cutouts above the heads.
    retained_holes = [
        ring
        for ring in joined.interiors
        if original_perimeter.covers(Polygon(ring).representative_point())
    ]
    backing = clean(
        Polygon(joined.exterior, retained_holes)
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
    layers.extend(max_layers)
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
    for c in (2, 3, 4, 5):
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
    color_shapes = [s.set_precision(regions[c], 0.01) for c in (2, 3, 4, 5)]
    network = s.union_all(
        [backing.boundary, *[g.boundary for g in color_shapes]], grid_size=0.01
    )
    cells = s.get_parts(s.polygonize(s.get_parts(network)))
    inside = [p for p in cells if backing.covers(p.representative_point())]
    print("cells", len(inside), flush=True)
    index = STRtree(inside)
    buckets = {c: [] for c in range(1, 6)}
    colors = []
    for p in inside:
        pt = p.representative_point()
        colors.append(
            max(
                (c for c, g in zip((2, 3, 4, 5), color_shapes) if g.covers(pt)),
                default=1,
            )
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
NAME = "Six Grinch Heads with Max on the Right"
SLOTS = ["White", "Black", "Green", "Red", "Golden tan"]
HEX = ["#FFFFFFFF", "#050506FF", "#A3C334FF", "#C72D2EFF", "#DFA64CFF"]

FILAMENT_SETTINGS = [
    "activate_air_filtration",
    "additional_cooling_fan_speed",
    "chamber_temperatures",
    "close_fan_the_first_x_layers",
    "complete_print_exhaust_fan_speed",
    "cool_plate_temp",
    "cool_plate_temp_initial_layer",
    "default_filament_colour",
    "during_print_exhaust_fan_speed",
    "enable_overhang_bridge_fan",
    "enable_pressure_advance",
    "eng_plate_temp",
    "eng_plate_temp_initial_layer",
    "fan_cooling_layer_time",
    "fan_max_speed",
    "fan_min_speed",
    "filament_cost",
    "filament_density",
    "filament_deretraction_speed",
    "filament_diameter",
    "filament_end_gcode",
    "filament_flow_ratio",
    "filament_ids",
    "filament_is_support",
    "filament_long_retractions_when_cut",
    "filament_max_volumetric_speed",
    "filament_minimal_purge_on_wipe_tower",
    "filament_retract_before_wipe",
    "filament_retract_restart_extra",
    "filament_retract_when_changing_layer",
    "filament_retraction_distances_when_cut",
    "filament_retraction_length",
    "filament_retraction_minimum_travel",
    "filament_retraction_speed",
    "filament_scarf_gap",
    "filament_scarf_height",
    "filament_scarf_length",
    "filament_scarf_seam_type",
    "filament_settings_id",
    "filament_shrink",
    "filament_soluble",
    "filament_start_gcode",
    "filament_type",
    "filament_vendor",
    "filament_wipe",
    "filament_wipe_distance",
    "filament_z_hop",
    "filament_z_hop_types",
    "full_fan_speed_layer",
    "hot_plate_temp",
    "hot_plate_temp_initial_layer",
    "nozzle_temperature",
    "nozzle_temperature_initial_layer",
    "nozzle_temperature_range_high",
    "nozzle_temperature_range_low",
    "overhang_fan_speed",
    "overhang_fan_threshold",
    "overhang_threshold_participating_cooling",
    "pressure_advance",
    "reduce_fan_stop_start_freq",
    "required_nozzle_HRC",
    "slow_down_for_layer_cooling",
    "slow_down_layer_time",
    "slow_down_min_speed",
    "supertack_plate_temp",
    "supertack_plate_temp_initial_layer",
    "temperature_vitrification",
    "textured_plate_temp",
    "textured_plate_temp_initial_layer",
]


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
    parent = E.SubElement(config, "object", id="7")
    E.SubElement(parent, "metadata", key="name", value=NAME)
    E.SubElement(parent, "metadata", key="extruder", value="1")
    xmin, ymin, xmax, ymax = backing.bounds
    plate_offset = [128 - (xmin + xmax) / 2, 128 - (ymin + ymax) / 2, 0]
    geometry = [
        (1, backing, 0, "White backing"),
        *((c, regions[c], 3, SLOTS[c - 1] + " face layer") for c in range(1, 6)),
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
    group = E.SubElement(resources, "object", id="7", type="model", name=NAME)
    components = E.SubElement(group, "components")
    for identifier in range(1, 7):
        E.SubElement(components, "component", objectid=str(identifier))
    build = E.SubElement(root, "build")
    E.SubElement(build, "item", objectid="7", printable="1")
    plate = E.SubElement(config, "plate")
    for k, v in [
        ("plater_id", "1"),
        ("plater_name", ""),
        ("locked", "false"),
        ("thumbnail_file", "Metadata/plate_1.png"),
    ]:
        E.SubElement(plate, "metadata", key=k, value=v)
    instance = E.SubElement(plate, "model_instance")
    for k, v in [("object_id", "7"), ("instance_id", "0"), ("identify_id", "1111")]:
        E.SubElement(instance, "metadata", key=k, value=v)
    assemble = E.SubElement(config, "assemble")
    E.SubElement(
        assemble,
        "assemble_item",
        object_id="7",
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
    # The source has four copies of the same PLA preset. Add a matching fifth
    # preset for Max and extend the per-filament purge settings.
    for key in FILAMENT_SETTINGS:
        settings[key].append(settings[key][0])
    settings["filament_colour"].append("#DFA64C")
    old_matrix = settings["flush_volumes_matrix"]
    settings["flush_volumes_matrix"] = [
        old_matrix[row * 4 + column]
        if row < 4 and column < 4
        else "0"
        if row == column
        else "280"
        for row in range(5)
        for column in range(5)
    ]
    settings["flush_volumes_vector"].extend(settings["flush_volumes_vector"][:2])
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
        render([(regions[c], COLORS[c]) for c in range(1, 6)], preview)
        preview.seek(0)
        make_project(source, args.output, backing, regions, preview)


if __name__ == "__main__":
    main()
