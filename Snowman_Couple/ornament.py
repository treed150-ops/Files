"""Parametric snowman ornament. Run with Python 3.11+ from any directory."""
from math import cos, sin, radians
from pathlib import Path
from collections import defaultdict
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import json
import xml.etree.ElementTree as ET

import manifold3d as m
import numpy as np
import shapely as s
from shapely.geometry import Polygon
from shapely.ops import unary_union
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

HERE = Path(__file__).resolve().parent
COLORS = {"White": "#FAF5ED", "Black": "#191823", "Red": "#CF263B", "Green": "#20834F"}
NAMES = "Name & Name"
CHRISTMAS = "Christmas 2026"
NAME_SIZE, NAME_POSITION, NAME_MAX_WIDTH = 10.6, (0, -29.1), 78
YEAR_SIZE, YEAR_POSITION, YEAR_MAX_WIDTH = 7.8, (0, -37.1), 58
FONT_FILE = HERE / "Lobster-Regular.ttf"
BASE = 1.8
BANNER = 2.4
TEXT_TOP = 3.0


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


def design(names=NAMES, christmas=CHRISTMAS, names_size=NAME_SIZE, year_size=YEAR_SIZE,
           names_pos=NAME_POSITION, year_pos=YEAR_POSITION, font_file=FONT_FILE):
    art = []

    def add(label, color, z, outline, start=BASE):
        art.append((label, color, z, outline, start))

    def relief(label, color, z, outline, grooves, groove_z):
        grooves = grooves ^ outline
        add(label, color, groove_z, grooves)
        add(label, color, z, outline - grooves)

    disk = ellipse(0, 0, 50, 50, n=360)
    ring = disk - ellipse(0, 0, 46, 46, n=360)
    eyelet = ellipse(0, 53.6, 6, 6, n=144) - ellipse(0, 53.6, 3, 3, n=144)
    neck = shape((-5.8, 47.5), (-5.15, 52.7), (5.15, 52.7), (5.8, 47.5))
    neck -= ellipse(0, 53.6, 3, 3, n=144)
    add("Frame and loop", "White", 2.4, union(ring, eyelet, neck))
    snowflakes = union(flake(-39.9, 5.2, 9.0, 1.83, 31),
                       flake(40.4, 3.7, 8.9, 1.83, 27),
                       flake(3.0, 32.2, 7.0, 1.69, 90),
                       stroke(1.83, (3.0, 36.4), (3.0, 39.2)))
    add("Frame snowflakes", "White", 2.4, snowflakes)

    add("Snow bodies", "White", 2.28, union(
        ellipse(-17, -18.4, 21.2, 18),
        ellipse(17.7, -20.6, 20.4, 17.4)))
    left_head = ellipse(-14.8, 8.7, 16.5, 13.1, 17)
    right_head = ellipse(14.1, 6.1, 15.8, 13, -19)
    add("Snow faces", "White", 2.52, union(left_head, right_head))

    left_tail = shape((-22, -.9), ((-30, -.5), (-34, -5.2), (-44.2, -7.1)),
                      ((-45.5, -11.9), (-42.4, -16.7), (-39.1, -18.8)),
                      ((-31.4, -15.4), (-28.5, -9.6), (-23.9, -7.4)),
                      ((-26.1, -12), (-27.1, -17.3), (-29.9, -22.9)),
                      ((-26, -23.5), (-20.2, -22.8), (-17.0, -21.7)),
                      ((-17.2, -13.7), (-15.9, -8.2), (-13, -4.0)))
    left_wrap = shape((-29.9, 3.7), ((-20.3, -1.2), (-9.4, -2.1), (-1.7, 1.0)),
                      ((.3, -1.8), (.7, -5.4), (-2.7, -7.4)),
                      ((-8.5, -10.6), (-23.4, -9.1), (-29.8, -5.1)),
                      ((-32.5, -3.1), (-32.7, 1.2), (-29.9, 3.7)))
    right_tail = shape((24.5, -4.1), ((32.8, -2.5), (33.7, -10.3), (43.9, -10.6)),
                       ((46.3, -11.6), (44.7, -17.3), (41.4, -20.5)),
                       ((37.9, -19.8), (32.6, -18.3), (30.0, -13.9)),
                       ((30.2, -17.6), (34.3, -19.9), (35.8, -24.8)),
                       ((31.9, -25.4), (26.0, -24.4), (22.6, -22.5)),
                       ((23.2, -16.8), (20.4, -10.1), (19.9, -7.1)))
    right_wrap = shape((1.4, -1.3), ((8.5, -5.6), (18.4, -5.2), (28.8, -.8)),
                       ((31.0, -2.8), (31.9, -6.5), (28.2, -8.9)),
                       ((19.1, -13), (5.3, -12.2), (1.8, -8.0)),
                       ((-.1, -5.9), (-.6, -3.5), (1.4, -1.3)))
    for label, tail, wrap, groove, knot in [
        ("Left scarf", left_tail, left_wrap,
         stroke(1.0, (-31,-2), ((-20,-7), (-9,-7.1), (-.7,-3.2))),
         shape((-28, 2.3), ((-26, 3.5), (-19, 1.7), (-18,-.4)), ((-17.7,-3),(-20,-7),(-21.5,-8.3)),
               ((-24,-8.7),(-29.4,-6.4),(-30.1,-4.8)), ((-29.9,-2.4),(-29,1),(-28,2.3)))),
        ("Right scarf", right_tail, right_wrap,
         stroke(1.0, (.4,-5.7), ((9,-10), (19,-9), (28.6,-5.5))),
         shape((21.4,-5.1), ((22.2,-2.8),(26.3,-2.7),(28.7,-5.2)),
               ((31.5,-8.2),(30.8,-16.4),(34.3,-21.2)),
               ((32.2,-23.1),(29.1,-23.0),(27.3,-21.7)),
               ((25.7,-15.6),(25.7,-8.1),(21.4,-5.1))))
    ]:
        add(label+" tails", "Red", 2.4, tail)
        relief(label+" wrap", "Red", 2.76, wrap, groove, 2.4)
        add(label+" knot", "Red", 3, knot)

    hat = shape((-34.2, 15.3), ((-34.6, 20.7), (-37.0, 25.0), (-39.0, 29.3)),
                ((-36.5, 33.6), (-22.4, 39.2), (-11.1, 37.7)),
                ((-8.8, 37.1), (-8.2, 33.5), (-7.2, 28.6)),
                (-5.8, 22.3), ((-15.1, 22.9), (-26.1, 18.0), (-34.2, 15.3)))
    hatband = shape((-35.7, 20.7), ((-29.3, 26.8), (-15.0, 31.4), (-7.4, 29.7)),
                    ((-6.7, 28.0), (-6.7, 26.6), (-6.1, 24.2)),
                    ((-14.0, 24.8), (-28.2, 19.6), (-34.2, 16.1)),
                    ((-34.9, 17.8), (-35.3, 19.6), (-35.7, 20.7)))
    brim = shape((-35.9, 11.3), ((-39.6, 10.1), (-39.9, 13.8), (-37.7, 17.4)),
                 ((-34.2, 23.4), (-15.1, 28.9), (-5.9, 26.9)),
                 ((-.6, 25.3), (.9, 21.8), (-1.9, 19.2)),
                 ((-4.1, 17.6), (-5.1, 21.1), (-12.8, 20.1)),
                 ((-21.5, 19.4), (-29.0, 14.5), (-35.9, 11.3)))
    add("Top hat crown", "Black", 2.52, hat)
    add("Hatband", "Red", 2.76, hatband)
    add("Top hat brim", "Black", 3, brim)

    pom = union(ellipse(31.4, 30.2, 5.95, 5.7),
                *[ellipse(31.4+4.95*cos(radians(d)),30.2+4.8*sin(radians(d)),1.2,1.2, n=24)
                  for d in range(0, 360, 40)])
    add("Pom-pom", "White", 2.76, pom)
    cap = shape((1.25, 11.7), ((.7, 21.6), (9.6, 31.8), (20.6, 31.5)),
                ((32.4, 30.5), (38.0, 19.4), (35.1, 7.6)),
                ((33.1, 3.0), (29.9, 2.0), (28.4, 4.8)),
                ((27.6, 14.3), (14.3, 20.0), (7.2, 17.2)),
                ((4.4, 16.4), (2.9, 12.3), (1.25, 11.7)))
    cap_seams = union(stroke(.92, (10.1, 24.7), ((13,29),(15,30),(18.6,31.1))),
                      stroke(.92, (22, 23.6), ((24.7,25.9),(25.2,27.3),(25.2,29.7))))
    relief("Winter hat crown", "Red", 2.64, cap, cap_seams, 2.4)
    cuff = shape((.7, 12.0), ((1.6, 19.4), (8.8, 22.9), (15.2, 22.2)),
                 ((25.9, 21.0), (32.2, 15.4), (34.2, 6.9)),
                 ((34.8, 3.9), (32.2, 1.8), (29.2, 2.6)),
                 ((28.3, 2.9), (28.0, 4.9), (27.8, 6.0)),
                 ((25.3, 13.1), (18.1, 16.4), (12.0, 16.6)),
                 ((7.2, 17.0), (5.2, 13.8), (3.7, 10.0)),
                 ((3.1, 8.4), (.55, 9.4), (.7, 12.0)))
    ribs = union(*[stroke(.88, p, q) for p, q in [
        ((4.35, 11.6), ((3.9,14.9),(5.4,19.0),(6.8,21.0))),
        ((8.6, 15.8), ((8.2,17.6),(9.7,21),(11,22.6))),
        ((13.2, 16.2), ((13.3,18.1),(14.6,21),(16,22.5))),
        ((17.7, 15.3), ((18,17.5),(19.1,19.3),(21.0,21))),
        ((21.7, 13.5), ((23,15.8),(24.0,17.4),(25.7,18.8))),
        ((25.0, 10.9), ((27.0,13.1),(28.4,14.0),(30.0,14.9))),
        ((27.1, 7.2), ((29.1,8.6),(31.4,9.7),(32.9,10))),
        ((28.6, 3.6), ((30.8,4.6),(33,5.2),(34.5,5.8))),
    ]])
    relief("Winter hat cuff", "Red", 2.88, cuff, ribs, 2.52)
    add("Hat snowflake", "White", 3, flake(24.4, 17.8, 4.4, 1.25, 90))

    features = [
        stroke(1.08, (-24,9.7), ((-22.5,13.0),(-19.9,13.7),(-17.8,12.6))),
        stroke(1.08, (-12.2,13.7), ((-11.0,15.8),(-8.4,16.0),(-6.7,14.5))),
        stroke(1.08, (-20.9,5.0), ((-17.6,2.2),(-12.2,1.9),(-9.5,7.0))),
        stroke(1.05, (5.8,10.2), ((7.7,12.3),(10.3,11.7),(11.6,9.3))),
        stroke(1.05, (16.7,8.7), ((19.8,10.5),(22.0,9.0),(23.2,6.6))),
        stroke(1.1, (7.5,4.5), ((9.1,.5),(13.7,-.7),(17.1,2.5))),
        stroke(.85, (5.5,11.9), ((5.8,11.4),(6.3,11.2),(7.0,11.0))),
        stroke(.85, (7.0,13.2), ((7.0,12.25),(7.5,11.9),(8.1,11.55))),
        stroke(.85, (22.2,8.1), ((22.9,8.1),(23.7,8.4),(24.0,9.1))),
        stroke(.85, (22.9,7.1), ((23.6,7.0),(24.2,7.3),(24.5,7.8))),
    ]
    add("Eyes, lashes and smiles", "Black", 3, union(*features))
    add("Red noses", "Red", 3, union(
        shape((-16.0, 8.4), ((-16.2, 11.0), (-14.3, 11.4), (-11.7, 11.9)),
              ((-9.2, 12.3), (-6.3, 13.4), (-6.4, 12.0)),
              ((-6.6, 10.8), (-11.1, 7.6), (-13.4, 7.1)),
              ((-14.5, 6.8), (-15.7, 7.3), (-16.0, 8.4))),
        shape((14.3, 4.9), ((12.2, 5.2), (9.1, 7.5), (8.5, 8.5)),
              ((7.8, 10.1), (11.3, 9.6), (14.0, 8.7)),
              ((17.2, 7.9), (17.2, 4.6), (14.3, 4.9)))))

    for x,y,k,a in [(-29.3,22.2,.80,117),(-30.5,22.7,.83,163)]:
        outline, vein = leaf(x,y,k,a)
        relief("Hat holly leaf", "Green", 2.88, outline, vein, 2.64)
    add("Hat holly berries", "Red", 3, union(ellipse(-30.8,22.0,1.62,1.65),
        ellipse(-28.6,21.7,1.65,1.64), ellipse(-29.9,23.7,1.56,1.58)))

    bow_mark = len(art)
    left_bow = shape((-1.8, 45.1), ((-9, 48.2),(-14.4, 54.3),(-21.8, 54.8)),
                     ((-28.6,55.0),(-28.9,49.2),(-28.5,43.1)),
                     ((-28.4,37.4),(-22.8,37.4),(-19.1,38.2)),
                     ((-13.5,39.1),(-7.5,41.7),(-1.8,42.8)))
    tails_left = shape((-1.6,43.4), ((-9.1,43.2),(-17.1,39.2),(-18.3,33.5)),
                       ((-18.8,30.8),(-18.0,29.3),(-17,29.7)),
                       ((-14.3,34.3),(-10.2,35.9),(-6.2,36.5)), (-7.4,38.1),
                       ((-4.8,39.4),(-2.7,40.7),(-1.6,43.4)))
    fold = shape((-5.0,43.5), ((-11.2,43.7),(-19.6,47.8),(-24.2,45.9)),
                 ((-27,44.4),(-26.8,40.0),(-23,40.0)),
                 ((-18.2,39.4),(-12.2,42.2),(-5,43.5)))
    for sign in (-1,1):
        bow, tail, tuck = [g.scale((-sign,1)) for g in (left_bow,tails_left,fold)]
        add("Ribbon tails", "Red", 2.64, tail)
        relief("Bow loops", "Red", 2.88, bow, tuck, 2.4)
    knot = shape((-4.7,40.1), ((-5.6,42.1),(-5.3,46.6),(-4.1,48.2)),
                 ((-3.1,49.1),(3.5,49.1),(4.4,48.1)),
                 ((5.6,46.4),(5.1,41.1),(4.1,40.0)),
                 ((2.4,39.1),(-3.6,39.2),(-4.7,40.1)))
    relief("Bow knot", "Red", 3, knot, union(
        stroke(.84, (-2.45,39.5), ((-3.1,42.5),(-2.9,46.2),(-2.35,48.65))),
        stroke(.84, (2.45,39.5), ((3.1,42.5),(2.9,46.2),(2.35,48.65)))), 2.76)

    art[bow_mark:] = [(label, color, height, g.scale((1, .72)).translate((0, 5)), start)
                      for label, color, height, g, start in art[bow_mark:]]

    banner = shape((-42.55,-26.45), ((-41.9,-24.8),(-34.6,-22.3),(-27,-21.4)),
                   ((-16.6,-19.7),(-12.1,-23.1),(-2.3,-22.5)),
                   ((7,-22.2),(10.6,-19.5),(20.7,-21.0)),
                   ((27.6,-22.1),(29.8,-23.1),(35.4,-23.55)),
                   ((38.1,-23.8),(41.1,-24.3),(42.55,-26.45)),
                   (40,-52), (-40,-52)) ^ disk
    add("Blank banner", "White", BANNER, banner)

    for x, angle, scale in [(-1.3,169,1.02),(1.4,-15,1.06)]:
        outline, vein = leaf(x,-44.8,scale,angle)
        relief("Banner holly leaf", "Green", 2.88, outline ^ disk.offset(-1.65), vein, 2.64)
    add("Banner holly berries", "Red", 3, union(ellipse(-1.9,-45.7,1.84,1.77),
        ellipse(1.9,-45.7,1.84,1.77),ellipse(0,-43.7,1.82,1.76)))
    arc = [(47.9*cos(radians(a)),47.9*sin(radians(a))) for a in np.linspace(238,302,100)]
    add("Banner curved border", "Red", 2.88, line(arc, 1.25))

    for label, text, size, pos, width, color in [
        ("Names", names, names_size, names_pos, NAME_MAX_WIDTH, "Black"),
        ("Christmas", christmas, year_size, year_pos, YEAR_MAX_WIDTH, "Red"),
    ]:
        text_outline = lettering(text, size, pos, width, font_file)
        if text_outline.is_empty():
            continue
        if (text_outline - banner.offset(-.9)).area() > .00001:
            raise ValueError(f"{label} crosses the banner edge. Reduce its size or move it.")
        decoration = union(*(g for label, c, z, g, start in art if label.startswith("Banner ") and c != "White"))
        if (text_outline ^ decoration.offset(.5)).area() > .00001:
            raise ValueError(f"{label} crosses a permanent banner decoration.")
        other_text = union(*(g for _, _, _, g, start in art if start == BANNER))
        if (text_outline ^ other_text.offset(.5)).area() > .00001:
            raise ValueError("The two text lines need at least 0.5 mm clearance.")
        add(label, color, TEXT_TOP, text_outline, BANNER)
    art = [(label, color, height, g if label == "Frame and loop" else g ^ disk, start)
           for label, color, height, g, start in art]
    perimeter = planar(union(*(g for _, _, _, g, _ in art)))
    pinholes = [Polygon(r) for r in perimeter.interiors if Polygon(r).buffer(-.6).is_empty]
    if pinholes:
        art.insert(0, ("Closed pinholes", "White", 2.28, section(unary_union(pinholes).buffer(.015)), BASE))
    return art


def intersecting_slabs(art):
    footprint = union(*(g for _, _, _, g, _ in art))
    slabs = defaultdict(list)
    slabs["White"].append((0, BASE, footprint))
    covered = m.CrossSection()
    for label, color, high, outline, low in reversed(art):
        visible = outline - covered
        covered += outline
        # Text sits exactly on the white banner. All permanent colors start
        # at the same offset above the flat backing.
        if low > BASE:
            slabs["White"].append((BASE, low, visible))
        part = label if low > BASE else color
        slabs[part].append((low, high, visible))
    return footprint, slabs


def solid(pieces):
    by_level = defaultdict(list)
    for low, high, geometry in pieces:
        if not geometry.is_empty():
            by_level[low, high].append(geometry)
    tiers = [
        union(*geometries).extrude(high-low).translate((0, 0, low))
        for (low, high), geometries in sorted(by_level.items())
    ]
    return m.Manifold.batch_boolean(tiers, m.OpType.Add)


def color_for(part):
    return {"Names": "Black", "Christmas": "Red"}.get(part, part)


CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PACKAGE = "http://schemas.openxmlformats.org/package/2006/"
TRANSFORM = "1 0 0 0 1 0 0 0 1 128 123.2 0"
FILES = {
    False: "Snowman_Couple_Blank_Banner",
    True: "Snowman_Couple_Customizable",
}


def mesh_data(solid):
    mesh = solid.to_mesh()
    return np.asarray(mesh.vert_properties[:, :3]), np.asarray(mesh.tri_verts)


def stl_coordinates(model):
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
    return vertices.astype(np.float32), triangles


def save_stl(filename, model):
    vertices, triangles = stl_coordinates(model)
    faces = vertices[triangles]
    normals = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-24)
    data = np.zeros(len(faces), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    data["n"], data["v"] = normals, faces
    with filename.open("wb") as stream:
        stream.write(b"Snowman Couple ornament, millimeters".ljust(80, b" "))
        stream.write(np.asarray(len(faces), dtype="<u4").tobytes())
        stream.write(data.tobytes())


def element_bytes(root):
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def f(value):
    return f"{float(value):.8f}".rstrip("0").rstrip(".") or "0"


def metadata(node, **items):
    for key, value in items.items():
        ET.SubElement(node, "metadata", key=key, value=str(value))


def save_project(filename, parts, settings, name, text_params=None):
    root = ET.Element("model", unit="millimeter", xmlns=CORE,
                      attrib={"xml:lang": "en-US",
                              "xmlns:BambuStudio": "http://schemas.bambulab.com/package/2021"})
    ET.SubElement(root, "metadata", name="Application").text = "BambuStudio-02.09.02.62"
    ET.SubElement(root, "metadata", name="BambuStudio:3mfVersion").text = "1"
    resources = ET.SubElement(root, "resources")
    materials = ET.SubElement(resources, "basematerials", id="1")
    slots = {color: i+1 for i, color in enumerate(COLORS)}
    for color, code in COLORS.items():
        ET.SubElement(materials, "base", name=color, displaycolor=code + "FF")
    config = ET.Element("config")
    group_id = len(parts) + 2
    settings_object = ET.SubElement(config, "object", id=str(group_id))
    metadata(settings_object, name=name, extruder=1)
    transforms = {}
    text_params = text_params or {}
    for ident, (part, model) in enumerate(parts.items(), 2):
        ident_str = str(ident)
        text = text_params.get(part)
        transforms[ident_str] = {}
        slot = slots[color_for(part)]
        obj = ET.SubElement(resources, "object", id=str(ident), type="model",
                            name=part, pid="1", pindex=str(slot-1))
        mesh = ET.SubElement(obj, "mesh")
        verts_xml = ET.SubElement(mesh, "vertices")
        tris_xml = ET.SubElement(mesh, "triangles")
        vertices, triangles = mesh_data(model)
        if text:
            wording, size, position = text
            anchor = (*position, BANNER)
            vertices = vertices - anchor
            transforms[ident_str]["transform"] = "1 0 0 0 1 0 0 0 1 " + " ".join(map(f, anchor))
        for x, y, z in vertices:
            ET.SubElement(verts_xml, "vertex", x=f(x), y=f(y), z=f(z))
        for a, b, c in triangles:
            ET.SubElement(tris_xml, "triangle", v1=str(a), v2=str(b), v3=str(c))
        part_config = ET.SubElement(settings_object, "part", id=str(ident), subtype="normal_part")
        metadata(part_config, name=part, extruder=slot)
        if text:
            # Bambu Studio 2.9 uses volume origin for its editable text anchor.
            # The white banner is volume zero and the text uses its flat +Z face.
            ET.SubElement(part_config, "text_info", {
                "text": wording, "font_name": "Lobster", "font_version": "2.8",
                "style_name": "Snowman lettering", "font_index": "-1", "font_size": f(size),
                "thickness": "0.6", "embeded_depth": "0", "rotate_angle": "0", "text_gap": "0",
                "boldness": "20", "bold": "1", "italic": "0", "skew": "0", "surface_type": "1",
                "horizontal": "center", "vertical": "middle",
                "hit_mesh": "0", "hit_position": " ".join(map(f, anchor)), "hit_normal": "0 0 1",
            })

    obj = ET.SubElement(resources, "object", id=str(group_id), type="model", name=name)
    components = ET.SubElement(obj, "components")
    for ident, attributes in transforms.items():
        ET.SubElement(components, "component", objectid=ident, attrib=attributes)
    build = ET.SubElement(root, "build")
    ET.SubElement(build, "item", objectid=str(group_id), transform=TRANSFORM, printable="1")
    plate = ET.SubElement(config, "plate")
    metadata(plate, plater_id=1, plater_name="", locked="false")
    instance = ET.SubElement(plate, "model_instance")
    metadata(instance, object_id=group_id, instance_id=0, identify_id=1)
    assembly = ET.SubElement(config, "assemble")
    ET.SubElement(assembly, "assemble_item", object_id=str(group_id), instance_id="0",
                  transform=TRANSFORM, offset="0 0 0")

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


def inspect(footprint, slabs, parts):
    flat = planar(footprint)
    assert flat.geom_type == "Polygon" and flat.is_valid, "Base must be one connected piece"
    assert np.allclose(flat.bounds, (-50, -50, 50, 59.6))
    hole = next(Polygon(h) for h in flat.interiors if Polygon(h).contains(s.Point(0, 53.6)))
    assert np.allclose(hole.bounds, (-3, 50.6, 3, 56.6))
    # Roll a 0.8 mm radius disk through the base to catch narrow load paths.
    structural = flat.buffer(-.8)
    assert structural.geom_type == "Polygon", "A structural neck is under 1.6 mm"
    all_slabs = [slab for pieces in slabs.values() for slab in pieces]
    heights = sorted({height for low, high, _ in all_slabs for height in (low, high)})
    levels = []
    prev = footprint
    for low, high in zip(heights, heights[1:]):
        active = [g for a, b, g in all_slabs if a <= low and b >= high]
        combined = union(*active)
        assert abs(sum(g.area() for g in active) - combined.area()) < .002, "Color overlap"
        assert (combined - prev).area() < .002, "Unsupported layer area"
        prev = combined
        levels.append({"z_mm": [low, high], "area_mm2": round(combined.area(), 3)})
    stats = {}
    for part, model in parts.items():
        assert model.status() == m.Error.NoError and model.volume() > 0
        vertices, triangles = mesh_data(model)
        edges = np.sort(np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]],
                                        triangles[:, [2, 0]]]), axis=1)
        _, edge_faces = np.unique(edges, axis=0, return_counts=True)
        assert np.all(edge_faces == 2), f"Non-manifold edges in {part}"
        stats[part] = {"triangles": len(triangles), "closed_shells": len(model.decompose()),
                       "z_mm": [round(float(vertices[:,2].min()), 4), round(float(vertices[:,2].max()), 4)]}
    return {"bounds_mm": list(flat.bounds), "hanging_hole_mm": 6,
            "base_thickness_mm": BASE, "max_z_mm": heights[-1],
            "negative_spaces_including_loop": len(flat.interiors),
            "layer_intervals": levels, "parts": stats}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--names", default=NAMES)
    parser.add_argument("--christmas", default=CHRISTMAS)
    parser.add_argument("--names-size", type=float, default=NAME_SIZE)
    parser.add_argument("--year-size", type=float, default=YEAR_SIZE)
    parser.add_argument("--names-position", type=float, nargs=2, default=NAME_POSITION, metavar=("X", "Y"))
    parser.add_argument("--year-position", type=float, nargs=2, default=YEAR_POSITION, metavar=("X", "Y"))
    parser.add_argument("--font", type=Path, default=FONT_FILE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    settings = json.loads((HERE / "P2S_profile.json").read_text())
    results = {}
    for personalized in (False, True):
        art = design(args.names if personalized else "", args.christmas if personalized else "",
                     args.names_size, args.year_size, args.names_position, args.year_position, args.font)
        footprint, slabs = intersecting_slabs(art)
        parts = {part: solid(slabs[part]) for part in (*COLORS, "Names", "Christmas") if part in slabs}
        results[FILES[personalized]] = inspect(footprint, slabs, parts)
        title = "Snowman Couple" + (" – sample lettering" if personalized else " – blank banner")
        text_params = {
            "Names": (args.names, args.names_size, args.names_position),
            "Christmas": (args.christmas, args.year_size, args.year_position),
        } if personalized and args.font.resolve() == FONT_FILE else {}
        save_project(args.output / (FILES[personalized] + ".3mf"), parts, settings, title, text_params)
        if personalized:
            stl_folder = args.output / "STL_Color_Groups"
            stl_folder.mkdir(exist_ok=True)
            for color in COLORS:
                pieces = [piece for part, group in slabs.items() if color_for(part) == color for piece in group]
                save_stl(stl_folder / (color + ".stl"), solid(pieces))
    (args.output / "Geometry_Validation.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
