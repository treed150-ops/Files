"""Generate the Essex graduation ornament from closed vector artwork."""
from argparse import ArgumentParser
from collections import defaultdict
from math import cos, degrees, radians, sin
from pathlib import Path
import json
import subprocess
import xml.etree.ElementTree as ET

import manifold3d as m
import numpy as np
from fontTools.ttLib import TTFont

from geometry import (
    COLORS, OutlinePen, color_for, ellipse, f, lettering, line, mesh_data,
    planar, section, save_project, save_stl, shape, solid, stroke, union,
)

HERE = Path(__file__).resolve().parent
SERIF = HERE / "DejaVuSerif-Bold.ttf"
SCRIPT = HERE / "Playball-Regular.ttf"
VARSITY = HERE / "Graduate-Regular.ttf"
BASE, MID, TOP = 2.4, 3.2, 4.0


def outline(g, width):
    return g.offset(width, m.JoinType.Round, 2, 32)


def arc(radius, start, end, samples=100):
    return [(radius*cos(t), radius*sin(t))
            for t in np.linspace(radians(start), radians(end), samples)]


def arched(wording, radius, size):
    font = TTFont(SERIF)
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    glyphs = [glyphs[cmap[ord(char)]] for char in wording]
    scale = size / font["head"].unitsPerEm
    advances = [glyph.width * scale for glyph in glyphs]
    cursor = -sum(advances) / 2
    parts = []
    for glyph, advance in zip(glyphs, advances):
        pen = OutlinePen(font.getGlyphSet())
        glyph.draw(pen)
        angle = -(cursor + advance / 2) / radius
        if pen.rings:
            parts.append(m.CrossSection(pen.rings, m.FillRule.NonZero)
                         .scale((scale, scale)).translate((-advance/2, radius))
                         .rotate(degrees(angle)))
        cursor += advance
    return outline(union(*parts), .12)


def fit_text(text, font, width, height, x, y, rotation=0):
    raw = lettering(text, 20, (0, 0), 500, font)
    if font == VARSITY:
        # Graduate includes a small detached square inside its zero.
        raw = union(*(part for part in raw.decompose() if part.area() > 10))
    x0, y0, x1, y1 = raw.bounds()
    sx = width / (x1-x0)
    if font == SCRIPT:
        sx = min(sx, height/(y1-y0)*1.18)
    return raw.scale((sx, height/(y1-y0))).rotate(rotation).translate((x, y))


def design(name, number, year, diameter):
    art = []

    def add(label, color, g, top=MID, part=None):
        art.append((label, color, g, top, part or color))

    def detail(label, color, g, part=None):
        add(label, color, g, TOP, part)

    def inks(label, g, face, edge=.85, raised=False):
        add(label + " white keyline", "White", outline(g, edge+.88))
        add(label + " navy keyline", "Navy", outline(g, edge))
        add(label, face, g, TOP if raised else MID)

    disk = ellipse(0, 0, 60, 60, n=480)
    eye_y = 65.05
    loop_radius = 2.75 + 3.25 / (diameter/120)
    outer = disk + ellipse(0, eye_y, loop_radius, loop_radius, n=160)
    outer += shape((-5.6, 57.1), (5.6, 57.1), (5.0, 64.3), (-5.0, 64.3))
    inner = ellipse(0, 0, 47.2, 47.2, n=400)
    crown = shape((0, 0), *arc(65, 37, 143)) ^ disk
    frame = outer - inner
    detail("White frame and hanging loop", "White", frame)
    inset = (ellipse(0, 0, 55.8, 55.8, n=400) -
             ellipse(0, 0, 50.05, 50.05, n=400)) - crown
    add("Navy inset border", "Navy", inset)
    add("White school banner", "White", crown-ellipse(0, 0, 40.2, 40.2, n=400))
    detail("Essex High School", "Navy", arched("Essex High School", 49.6, 7.7))

    # The two sweeping upper wings and the smaller lower wing share the shoulder.
    wings = [
        shape((-4, 22), ((-12, 37), (-27, 41), (-28, 35)),
              ((-30, 29), (-17, 21), (-4, 22))),
        shape((-5, 21), ((-16, 28), (-35, 29), (-35.8, 23)),
              ((-34.5, 15), (-21, 13.7), (-5, 21))),
        shape((-7, 20), ((-16, 22), (-27, 17), (-27.3, 12)),
              ((-28, 7), (-21, 7), (-17, 10)), (-7, 20)),
    ]
    for i, wing in enumerate(wings, 1):
        inks(f"Wing {i}", wing, "White")
    veins = union(
        stroke(.92, (-26.4, 34.5), ((-18, 34.3), (-10.9, 28.3), (-5.7, 23))),
        stroke(.85, (-27, 30), ((-21, 29.5), (-16, 27.3), (-13, 26.2))),
        stroke(.92, (-34, 22.1), ((-24, 24.5), (-14, 22.6), (-6.3, 21.2))),
        stroke(.85, (-29.8, 19.2), ((-25, 21.1), (-20, 22.5), (-17, 22.5))),
        stroke(.85, (-23, 17.1), ((-19, 19.8), (-14, 21.3), (-12.3, 21.5))),
        stroke(.85, (-25, 11), ((-21.5, 14.5), (-17, 17.4), (-13.8, 19))),
    )
    add("Navy wing veins", "Navy", veins ^ union(*wings))

    feelers = union(
        stroke(2.25, (-3.3, 28.2), ((-3.5, 33.7), (1.8, 39.6), (7.8, 40.6))),
        stroke(2.1, (1, 28.5), ((6.5, 34.9), (14, 37.4), (19.1, 35.2))),
        stroke(1.9, (4, 28.7), ((9.7, 34.2), (12.1, 34.9), (12.6, 32.5))),
    )
    # Antennae lie behind the face and have an integral white structural border.
    add("Antenna reinforcement", "White", outline(feelers, 1.0))
    add("Curved antennae", "Navy", feelers)

    abdomen = shape((-13.8, 10.4), ((-17.2, 3.6), (-12.5, -4), (-10.8, -6.5)),
                    ((-4.8, -4.4), (1.8, 2.7), (.6, 10.8)),
                    ((.3, 16.4), (-9.2, 17), (-13.8, 10.4)))
    inks("Golden abdomen", abdomen, "Gold")
    stripes = union(
        shape((-17, 12.7), ((-10.7, 7.8), (-4.5, 7.1), (1.8, 10)),
              (2.9, 6.9), ((-3.5, 3.4), (-11, 5.1), (-16.4, 9.1))),
        shape((-15.8, 6.7), ((-11.4, 2.1), (-5.8, .5), (-.1, 3.2)),
              (1.4, .3), ((-4.6, -3.7), (-11.3, -2), (-14.4, 1.9))),
    )
    add("Abdomen stripes", "Navy", stripes ^ abdomen)
    jersey = shape((-16.6, 19.2), ((-13, 23), (-5.7, 24.3), (-.7, 21)),
                   ((1.6, 21), (4.6, 20.7), (7.6, 16.4)), (4, 11.4),
                   (1, 12.6), ((-1.5, 5.6), (-9.4, 7.1), (-13.8, 10.4)),
                   (-15.5, 13.4), (-19.5, 12.2),
                   ((-20.5, 15.5), (-19.4, 18.2), (-16.6, 19.2)))
    inks("Varsity jersey", jersey, "Navy", .58)
    shoulder = stroke(1.18, (-11.4, 22), ((-9.3, 23.25), (-6.4, 23.5), (-4.5, 22.7)))
    add("Gold jersey piping", "Gold", shoulder ^ jersey)
    varsity_e = fit_text("E", VARSITY, 6.3, 7.1, -2.05, 14.1, -15)
    detail("Varsity E white outline", "White", outline(varsity_e, .62))
    detail("Varsity E", "Gold", varsity_e)
    left_arm = shape((-12, 18.4), ((-12, 20.7), (-16.1, 20), (-18.4, 18.8)),
                     ((-22.5, 17.8), (-22.5, 13.6), (-19.9, 11.7)),
                     (-16.2, 12.5), ((-16.5, 15.3), (-15.4, 16.1), (-12.6, 16.2)))
    right_arm = shape((5, 18), ((8, 15), (7, 12.5), (10.1, 13.4)), (12.7, 11.7),
                      ((11, 8.1), (5.2, 10), (3.7, 13.6)))
    inks("Left arm", left_arm, "Gold", .70)
    inks("Right arm", right_arm, "Gold", .70)
    add("Bent arm crease", "Navy", stroke(.9, (-19.8, 17.3),
                                          ((-18.45, 16.7), (-18, 15), (-18.2, 13.4))) ^ left_arm)
    hands = [
        shape((-21.2, 11.7), ((-21, 14.1), (-18.9, 14.4), (-17.6, 13.5)),
              ((-15.5, 14.6), (-13.7, 12.7), (-14.4, 11.7)),
              ((-12.8, 10.6), (-14.2, 8.5), (-15.4, 9)),
              ((-15.7, 7.7), (-16.9, 7.5), (-17.8, 8.1)),
              ((-19.6, 7.5), (-21.7, 9.6), (-21.2, 11.7))),
        shape((8.65, 11.3), ((7.6, 13.2), (9.3, 15.4), (10.6, 14.7)),
              ((11.7, 16), (13.7, 15.5), (14.1, 14.15)),
              ((16, 13.95), (16.6, 12.55), (15.35, 11.4)),
              ((16, 9.65), (14.5, 8.65), (13.5, 9.0)),
              ((12, 7.15), (9, 8.35), (8.65, 11.3))),
    ]
    for i, glove in enumerate(hands, 1):
        inks(f"Glove {i}", glove, "White", .68)
    knuckles = union(
        stroke(.84, (-18.1, 9.6), (-17.4, 8.2)),
        stroke(.84, (-16.0, 10.3), (-15.3, 8.95)),
        stroke(.86, (10.6, 14.8), ((10.5, 13.2), (11.3, 12.4), (12.5, 12.2))),
        stroke(.85, (14.2, 14.2), ((13.3, 13.4), (13.5, 12.6), (12.5, 12.2)),
               ((11.1, 11.6), (11.6, 10.3), (13.5, 9.0))),
        stroke(.85, (12.4, 11.6), ((13.4, 10.9), (14.3, 11.1), (15.3, 11.5))),
    )
    add("Glove finger details", "Navy", knuckles ^ union(*hands))

    head = shape((-2.3, 25.7), ((-2.9, 32.0), (4.9, 33.9), (10.6, 30.3)),
                 ((15.7, 28), (18.5, 21.8), (16.8, 17.1)),
                 ((15.2, 13.9), (10.1, 16.7), (6.8, 17.65)),
                 ((1.2, 18), (-2.1, 21.5), (-2.3, 25.7)))
    inks("Hornet face", head, "Gold", .95)
    eye = shape((2.15, 30.3), ((7, 30.6), (13.0, 27), (13.3, 20.4)),
                ((11.8, 22), (10.55, 21.3), (8.7, 22.0)),
                ((5.15, 23.1), (3.3, 27.2), (2.15, 30.3)))
    grin = shape((.9, 24.1), ((3, 26.15), (6.7, 22.75), (8.2, 21.15)),
                 ((10, 19.7), (12.4, 18.1), (13.8, 17.3)),
                 ((6.1, 16.6), (2.3, 19.0), (1.3, 22.15)), (.9, 24.1))
    teeth = shape((2.55, 23.32), ((4.2, 23.4), (6.0, 21.7), (7.2, 20.6)),
                  ((8.6, 19.5), (9.4, 19.0), (10.5, 18.55)),
                  ((6.7, 18.7), (3.1, 20.1), (2.55, 23.32)))
    detail("Expressive eye and grin", "Navy", eye + grin)
    detail("Eye glint and smile", "White", ellipse(8.2, 26.0, .94, 1.25, 37) + teeth)
    detail("Smile crease", "Navy", stroke(.82, (3.2, 21.95),
                                           ((4.3, 20.65), (6, 20.0), (7.45, 19.8))) ^ teeth)

    # Flat ball. Stitches align to two concave seam arcs.
    ball = ellipse(32.3, 8.1, 15.55, 15.55, n=200)
    inks("Softball", ball, "Gold", .88)
    digits = fit_text("#" + number, VARSITY, 18.1, 9.8, 32.55, 9.15, -12)
    number_outline = outline(digits, .80)
    seams = []
    stitches = []
    for cx, cy, begin, end, sign in [(36.8, 5.0, 145, 211, 1),
                                     (28.45, 10.55, -36, 37, -1)]:
        radius = 16.35
        seam_points = [(cx+x, cy+y) for x, y in arc(radius, begin, end)]
        seams.append(line(seam_points, .88))
        for a in np.linspace(begin+5, end-5, 7):
            angle = radians(a)
            x, y = cx+radius*cos(angle), cy+radius*sin(angle)
            nx, ny = cos(angle), sin(angle)
            tx, ty = -ny*sign, nx*sign
            stitches.append(stroke(.90, (x-1.16*nx+.30*tx, y-1.16*ny+.30*ty),
                                ((x-.4*nx-.38*tx, y-.4*ny-.38*ty),
                                 (x+.5*nx-.35*tx, y+.5*ny-.35*ty),
                                 (x+1.10*nx+.46*tx, y+1.10*ny+.46*ty))))
    stitch_index = len(art)
    detail("Red curved softball stitching", "Red", m.CrossSection())
    detail("Jersey number white outline", "White", number_outline)
    detail("Jersey number #" + number, "Navy", digits, "Jersey number")

    # Diploma, folded bow and asymmetric ribbon tails.
    scroll = shape((-54, -16), ((-53, -12), (-47.8, -10.7), (-45.6, -11.8)),
                   (-23.2, -36.4), ((-19.8, -40.0), (-24.8, -45.6), (-29.6, -44.0)),
                   (-54, -16))
    inks("Rolled white diploma", scroll, "White", .9)
    curl = stroke(.96, (-29.6, -44.0),
                  ((-32, -41.7), (-27.8, -37.8), (-24.45, -37.55)),
                  ((-21.3, -37.6), (-24, -41), (-26.75, -41.9)),
                  ((-28, -42.2), (-27.75, -41.2), (-26.55, -40.3)))
    add("Diploma curled end and folds", "Navy", (curl +
        stroke(.85, (-50.1, -16), (-29.5, -39.2))) ^ scroll)
    bow = shape((-40.6, -25.4), ((-43.9, -23.1), (-48.2, -23.6), (-49.2, -25)),
                ((-49.35, -27), (-47.3, -30.2), (-46.7, -30.3)),
                (-42.5, -28.05), (-48.3, -37.2), (-43.95, -36.4), (-41.85, -40.4),
                (-39.55, -29.1), (-35.95, -37.8), (-34.8, -34.2), (-31.2, -33.5),
                (-38.1, -26.6), ((-33.9, -26.35), (-32.3, -24.2), (-33.25, -22.0)),
                ((-34.6, -19.5), (-36.1, -20.2), (-40.6, -25.4)))
    inks("Navy diploma ribbon", bow, "Navy", .72, True)
    detail("Diploma bow knot highlight", "White",
           stroke(.84, (-41, -26.2), ((-40.4, -25.8), (-39.5, -26.0), (-39.1, -26.9))) ^ bow)

    cap = shape((-30.4, -26.2), (2.1, -15.0), (34.6, -25.5), (18.1, -31.5),
                (20.75, -42.6), ((11, -47), (-9.1, -47.3), (-21.4, -43.15)),
                (-18.4, -31.0))
    inks("Graduation cap", cap, "Navy", 1.0)
    # Trace the complete mortarboard perimeter beneath the overlapping artwork.
    cap_trim = line([(-30.4, -26.2), (2.1, -15.0), (34.6, -25.5),
                     (2.1, -37.2), (-30.4, -26.2)], 1.12)
    detail("Gold mortarboard trim", "Gold", cap_trim)
    tassel = union(
        stroke(1.35, (3.8, -32.2), (24.6, -25.7),
               ((27.0, -25.1), (28.2, -25.6), (28.2, -27.9)),
               (28.6, -34.5)),
        ellipse(28.7, -34.7, 1.85, 1.85),
        shape((27.35, -36), ((26, -37.3), (25.8, -44.55), (24.8, -48.1)),
              ((26.5, -50.1), (31.0, -49.8), (33.3, -48.1)),
              ((31.7, -44.55), (31.3, -37.35), (30, -36)), (27.35, -36)))
    add("Tassel navy edge", "Navy", outline(tassel, .83))
    detail("Gold tassel", "Gold", tassel)
    detail("Tassel fringes", "Navy", (stroke(.82, (28.3, -38.3), (27.45, -48.55)) +
                                   stroke(.82, (29.3, -38.35), (30.4, -48.55))) ^ tassel)

    brooke = fit_text(name, SCRIPT, 78.5, 23.3, .15, -7.05, 4)
    # Swashes extend from the name plaque as in the reference.
    if name.lower() == "brooke":
        brooke = outline(brooke, .17)
    brooke_backing = outline(brooke, 1.63)
    # Leave gold clearance around the white numerals, rim, and foreground name.
    stitch_field = outline(ball, -.85) - outline(number_outline + brooke_backing, .42)
    seam_paths = union(*seams) ^ stitch_field
    clean_stitches = []
    for stitch in stitches:
        clipped = stitch ^ stitch_field
        # Keep mostly intact stitches attached to their seam. A clipped tip
        # can be shorter where it approaches the rim or the number keyline.
        if clipped.area() >= .66 * stitch.area() and (clipped ^ seam_paths).area() > .30:
            clean_stitches.append(clipped)
    red = outline(outline(seam_paths + union(*clean_stitches), -.31), .31)
    label, color, _, z, part = art[stitch_index]
    art[stitch_index] = (label, color, red, z, part)
    add("Brooke navy script backing", "Navy", brooke_backing)
    detail("Brooke script", "White", brooke, "Brooke")

    class_of = fit_text("Class of", SCRIPT, 31.5, 7.4, .8, -35.85, 2.3)
    add("Class of navy stroke", "Navy", outline(class_of, .83))
    detail("Class of script", "White", class_of)
    date = fit_text(year, VARSITY, 44.4, 13.5, .9, -48.2)
    date = outline(date, .20)
    year_panel = shape((-22.8, -41.1), (23.5, -41.1), (24.2, -53.8),
                       ((12.8, -59), (-9.4, -60.2), (-23.7, -54.0)))
    add("Year navy plaque", "Navy", year_panel + outline(date, 1.02))
    detail("Year gold lettering", "Gold", date, "Graduation year")

    # Remove occlusion slivers only from the affected decorative paths. Each
    # sliver reveals the existing layer below, preserving the solid footprint.
    affected = {
        "Gold mortarboard trim": .32,
        "Red curved softball stitching": .35,
        "Jersey number white outline": .25,
        "Navy wing veins": .28,
        "Glove 2 navy keyline": .25,
        "Glove 2 white keyline": .22,
        "Rolled white diploma navy keyline": .26,
        "Rolled white diploma white keyline": .22,
        "Navy inset border": .32,
    }
    covered = m.CrossSection()
    pre_cleanup = union(*(g for _, _, g, _, _ in art))
    for index in reversed(range(len(art))):
        label, color, cross, z, part = art[index]
        if label in affected:
            fragments = (cross - covered).decompose()
            discard = [g for g in fragments
                       if outline(g, -affected[label]).is_empty()]
            cross -= union(*discard)
            art[index] = (label, color, cross, z, part)
        covered += cross
    art.insert(0, ("Backing at trimmed keylines", "White", pre_cleanup - covered, MID, "White"))

    scale = diameter/120
    hole = ellipse(0, eye_y*scale, 2.75, 2.75, n=160)
    art = [(label, color, (g ^ outer).scale((scale, scale))-hole, z, part)
           for label, color, g, z, part in art]
    # Close incidental hairline apertures between overlapping artwork.
    from shapely.geometry import Polygon
    base = planar(union(*(g for _, _, g, _, _ in art)))
    narrow_holes = [Polygon(ring) for ring in base.interiors
                    if Polygon(ring).buffer(-.65).is_empty]
    if narrow_holes:
        from shapely.ops import unary_union
        fill = section(unary_union(narrow_holes).buffer(.02))
        art.insert(0, ("Small gap reinforcement", "White", fill, MID, "White"))
    return art


def partition(art):
    footprint = union(*(g for _, _, g, _, _ in art))
    slabs = defaultdict(list)
    slabs["White"].append((0, BASE, footprint))
    visible = []
    covered = m.CrossSection()
    for label, color, cross, z, part in reversed(art):
        region = cross - covered
        if region.area() > 1e-7:
            visible.append((label, color, region, z, part))
        covered += cross

    raised = union(*(g for _, _, g, z, _ in visible if z == TOP))
    middle_covered = m.CrossSection()
    for _, color, cross, z, _ in reversed(art):
        if z == MID:
            region = cross - middle_covered
            middle_covered += cross
            if region.area() > 1e-7:
                slabs[color].append((BASE, MID, region))
    if (uncovered := footprint - middle_covered).area() > 1e-7:
        slabs["White"].append((BASE, MID, uncovered))
    for _, _, region, z, part in visible:
        if z == TOP:
            slabs[part].append((MID, TOP, region))
    return footprint, raised, slabs


def path_data(g):
    return " ".join("M " + " L ".join(f"{f(x)} {f(-y)}" for x, y in ring) + " Z"
                    for ring in g.to_polygons())


def svg_root(width, height, view_box):
    return ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=view_box)


def svg_shape(node, label, color, g, **attributes):
    ET.SubElement(node, "path", id=label, fill=color, d=path_data(g),
                  attrib={"fill-rule": "nonzero", **attributes})


def save_artwork(out, art, footprint, slabs, stem):
    x0, y0, x1, y1 = footprint.bounds()
    w, h = x1-x0, y1-y0
    svg = svg_root(round(w*12), round(h*12), f"{x0} {-y1} {w} {h}")
    for i, (label, color, g, z, part) in enumerate(art):
        svg_shape(svg, "component-" + str(i), COLORS[color], g,
                  **{"aria-label": label, "data-height-mm": str(z), "data-part": part})
    ET.ElementTree(svg).write(out / "Artwork.svg", encoding="utf-8", xml_declaration=True)
    subprocess.run(["inkscape", str(out / "Artwork.svg"), "--export-background=#E5E9F0", "--export-background-opacity=1",
                    "--export-filename=" + str(out / (stem + "_Front.png"))], check=True)

    # Orthographic projection of the real slab geometry. Stack thin slices
    # to render the extrusion sides, then draw the actual color partitions.
    angled = svg_root(1500, 1035, f"{x0-17} {-h*.43-5} {w+34} {h*.79+3}")
    ET.SubElement(angled, "rect", x=str(x0-17), y=str(-h*.43-5),
                  width=str(w+34), height=str(h*.79+3), fill="#E5E9F0")
    layer_regions = defaultdict(list)
    for part, pieces in slabs.items():
        for low, high, cross in pieces:
            layer_regions[(low, high)].append((COLORS[color_for(part)], cross))
    for (lo, hi), regions in sorted(layer_regions.items()):
        aggregated = {color: union(*(g for c, g in regions if c == color))
                      for color in dict(regions)}
        for k, z in enumerate(np.linspace(lo, hi, 1+round((hi-lo)*12))):
            group = ET.SubElement(angled, "g", transform=f"matrix(1 .21 -.25 .64 0 {-z*.85})")
            top_face = abs(z-hi) < 1e-8
            for j, (color, g) in enumerate(aggregated.items()):
                shade = color if top_face else "#" + "".join(
                    f"{round(int(color[i:i+2], 16)*.64):02x}" for i in (1, 3, 5))
                svg_shape(group, f"slab-{lo}-{k}-{j}", shade, g)
    file = out / "angled-render.svg"
    ET.ElementTree(angled).write(file, encoding="utf-8", xml_declaration=True)
    subprocess.run(["inkscape", str(file), "--export-filename=" +
                    str(out / (stem + "_Angled.png"))], check=True)
    file.unlink()


def validate(footprint, diameter, slabs, parts, assembled):
    flat = planar(footprint)
    assert flat.geom_type == "Polygon" and flat.is_valid, "Disconnected structural footprint"
    assert abs((flat.bounds[2]-flat.bounds[0])-diameter) < .001
    apertures = [list(ring.bounds) for ring in flat.interiors]
    loop = max(apertures, key=lambda box: box[3])
    assert abs(loop[2]-loop[0]-5.5) < .001
    neck_test = flat.buffer(-.8)
    assert neck_test.geom_type == "Polygon", "Erosion found a structural connection below 1.6 mm"
    assert len(assembled.decompose()) == 1, "Assembly contains disconnected volumes"
    active_tiers = []
    below = footprint
    all_pieces = [piece for group in slabs.values() for piece in group]
    for lo, hi in [(0, BASE), (BASE, MID), (MID, TOP)]:
        active = [g for start, end, g in all_pieces if start == lo and end == hi]
        coverage = union(*active)
        assert abs(sum(g.area() for g in active)-coverage.area()) < .002, "Color overlap"
        assert (coverage-below).area() < .002, "Unsupported first appearance"
        if hi <= MID:
            assert (footprint-coverage).area() < .002, "Gap within structural body"
        active_tiers.append({"z_mm": [lo, hi], "area_mm2": round(coverage.area(), 3)})
        below = coverage
    report = {}
    for part, model in {**parts, "Single color": assembled}.items():
        assert model.status() == m.Error.NoError and model.volume() > 0, part
        _, triangles = mesh_data(model)
        edges = np.sort(np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]],
                                        triangles[:, [2, 0]]]), axis=1)
        _, edge_counts = np.unique(edges, axis=0, return_counts=True)
        assert np.all(edge_counts == 2), part
        report[part] = {"triangles": len(triangles), "closed_shells": len(model.decompose())}
    assert abs(sum(model.volume() for model in parts.values())-assembled.volume()) < .015
    return {"bounds_mm": [round(v, 5) for v in assembled.bounding_box()],
            "body_diameter_mm": diameter, "hole_diameter_mm": 5.5,
            "openings_including_eyelet": len(apertures), "layer_intervals": active_tiers,
            "color_groups": list(COLORS), "parts": report}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--name", default="Brooke")
    parser.add_argument("--number", default="10")
    parser.add_argument("--year", default="2026")
    parser.add_argument("--diameter", type=float, default=120)
    parser.add_argument("--final", action="store_true", help="Append _Final to export filenames.")
    parser.add_argument("--output", type=Path, default=HERE / "exports")
    args = parser.parse_args()
    if not args.name.strip() or not args.number.isdecimal() or len(args.number) > 2:
        parser.error("Enter a name and a jersey number of one or two digits.")
    if not args.year.isdecimal() or len(args.year) != 4 or not 105 <= args.diameter <= 175:
        parser.error("Use a four-digit year and a diameter between 105 and 175 mm.")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{args.name.strip().replace(' ', '_')}_Essex_Graduation_{args.year}"
    if args.final:
        stem += "_Final"
    art = design(args.name, args.number, args.year, args.diameter)
    footprint, raised, slabs = partition(art)
    parts = {p: solid(slabs[p]) for p in (*COLORS, "Brooke", "Jersey number", "Graduation year")}
    assembled = solid([(0, MID, footprint), (MID, TOP, raised)])
    report = validate(footprint, args.diameter, slabs, parts, assembled)
    settings = json.loads((HERE / "P2S_profile.json").read_text())
    save_project(out / (stem + ".3mf"), parts, settings, f"{args.name} – Essex High School {args.year}")
    save_stl(out / (stem + ".stl"), assembled)
    color_dir = out / "STL_Color_Groups"
    color_dir.mkdir(exist_ok=True)
    for slot, color in enumerate(COLORS, 1):
        model = solid([piece for part, group in slabs.items() if color_for(part) == color for piece in group])
        assert model.status() == m.Error.NoError and model.volume() > 0
        save_stl(color_dir / f"{slot}_{color}.stl", model)
    save_artwork(out, art, footprint, slabs, stem)
    (out / "Geometry_Validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
