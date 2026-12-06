"""Vector shapes and lettering, adapted from Snowman_Couple/ornament.py."""
from math import cos, sin, radians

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
