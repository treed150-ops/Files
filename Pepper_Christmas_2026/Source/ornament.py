"""Pepper portrait ornament. XY coordinates are millimeters, +Y toward the loop."""
import argparse
from collections import defaultdict
from math import cos, pi, sin
from pathlib import Path
import json

import manifold3d as m
import numpy as np
import shapely as s
from shapely.geometry import Point

import mesh_tools as io
from mesh_tools import ellipse as oval, shape, stroke, union, flake, leaf, planar, lettering

HERE = Path(__file__).resolve().parent
NAME = "Pepper_Christmas_2026"
BASE = 2.4
PARTS = {
    "White_Base": "White",
    "White_Snow_Details": "White",
    "White_Nameplate": "White",
    "Pepper_White_Fur": "White",
    "Pepper_Black_Fur": "Black",
    "Pepper_Eyes_And_Nose": "Black",
    "Pepper_Paws": "White",
    "Black_Name_Text": "Black",
    "Black_Christmas_2026_Text": "Black",
    "Black_Paw_Prints": "Black",
    "Red_Outer_Border": "Red",
    "Red_Bow": "Red",
    "Red_Nameplate_Border": "Red",
    "Red_Holly_Berries": "Red",
    "Green_Christmas_Trees": "Green",
    "Green_Holly_Leaves": "Green",
}
COLORS = {"White": "#F6F3E9", "Black": "#111116", "Red": "#BF142F", "Green": "#135A38"}
PLATE_TRANSFORM = "1 0 0 0 1 0 0 0 1 128 123.25 0"


def mirror(form):
    return form.mirror((1, 0))


def paw_print(x, y, angle):
    pad = shape((-2.5,-.4), ((-1.9,.7),(-1.2,1.8),(0,1.85)),
                ((1.2,1.8),(1.9,.7),(2.5,-.4)),
                ((3.0,-1.8),(1.6,-2.5),(.55,-2.02)),
                ((.2,-1.84),(-.2,-1.84),(-.55,-2.02)),
                ((-1.6,-2.5),(-3,-1.8),(-2.5,-.4)))
    toes = [oval(a,b,.77,1.08,t,32) for a,b,t in
            [(-2.8,1.9,30),(-1.15,3.27,12),(1.03,3.35,-12),(2.75,2.03,-26)]]
    return union(pad, *toes).rotate(angle).translate((x,y))


def tree(x, y, scale, tilt):
    green, snow, seams = [], [], []
    for level, width, tip in ((0,7,12.7),(4.0,5.7,15.6),(7.7,4.35,18.6),(11.4,2.9,21.1)):
        w, t, b = width, tip, level
        branch = shape((0,t), ((-.9,t-2),(-.6,b+4.5),(-w,b+1.5)),
                       ((-w-1,b-.05),(-w+.4,b-.7),(-w+2,b+.1)),
                       ((-w+3.5,b+.65),(-1.3,b+1.8),(0,b+2.2)),
                       ((1.5,b+1),(w-.8,b-.25),(w,b+.7)),
                       ((w+.55,b+1.4),(w-.8,b+1.8),(w-2,b+2.55)),
                       ((2.4,b+4.25),(.6,t-2.2),(0,t)))
        cap = stroke(1.45, (-w+.55,b+1.6),
                     ((-w+2.4,b+2.1),(-1.9,b+4.25),(0,b+7.7)),
                     ((1.6,b+4.65),(w-2.4,b+2.35),(w-.7,b+1.35))) ^ branch
        if level == 11.4:
            cap = union(cap, stroke(1.08, (0,b+7), (0,t-.23)) ^ branch)
        # Upper branches obscure the tiers beneath.
        snow = [old - branch for old in snow]
        seams = [old - branch for old in seams]
        green.append(branch)
        snow.append(cap)
        seams.append(stroke(1.0, (-w+1.0,b+.85), ((-3,b+1.15),(-1,b+2.2),(0,b+3))) ^ branch)
    return tuple(union(*items).scale((scale,scale)).rotate(tilt).translate((x,y))
                 for items in (green,snow,seams))


def portrait():
    chest = shape((-17,-15), ((-16,-9),(-11,-3),(-12,5)), (15,7),
                  ((14,0),(15,-8),(19,-17)), ((21,-21),(16,-24),(10,-24)),
                  (-11,-24), ((-17,-23),(-22,-21),(-17,-15)))
    left_ear = shape((-14.5,37.8), ((-19.7,42.7),(-24.6,39.8),(-28.8,36.8)),
                     ((-33.4,33.4),(-36.4,30.2),(-35.4,26.2)),
                     ((-34.5,23),(-34.7,20),(-34.8,15.8)),
                     ((-35.3,12),(-34,8.6),(-31.5,8)),
                     ((-27.4,6.8),(-24.3,13),(-23.8,17.3)),
                     ((-22.4,22.7),(-23.6,32.2),(-14.5,37.8)))
    right_ear = shape((15.1,38.9), ((21.1,42.6),(27,37.2),(31.6,34.6)),
                      ((35,32.5),(37,29.1),(36,25.4)),
                      ((35,20.9),(35.5,16),(34.5,12.1)),
                      ((33.7,8.7),(31.4,4.5),(28.8,5.1)),
                      ((24.4,5.8),(22.6,12.2),(22.3,17.2)),
                      ((20.8,24.4),(23,32.8),(15.1,38.9)))
    head = shape((-20.5,35.6), ((-16,40),(-8,40.25),(-2,39.9)),
                 ((4,39.55),(10.5,41.15),(16.3,39.5)),
                 ((22.8,37.4),(25,30.5),(24.7,24.2)),
                 ((24.1,17.1),(22.8,11.2),(18.1,7.2)),
                 ((15.7,4.8),(13.1,3.1),(12,1.8)), (8,-8), (-9,-9),
                 ((-11,-5),(-13,1),(-15,6.3)),
                 ((-21,11.1),(-24,19.2),(-23.75,27)),
                 ((-23.75,30.7),(-23,33),(-20.5,35.6)))
    blaze = shape((-3.4,40.3), ((-4.2,37.7),(-5.7,36.5),(-5.8,34.3)),
                  ((-6.1,31.6),(-4.2,28.5),(-5.8,25.7)),
                  ((-6.4,23.4),(-6.25,20.8),(-7.9,18.3)),
                  ((-10.3,14.9),(-11.7,13.6),(-12.55,10.0)),
                  ((-13,7),(-15.25,4.2),(-15.05,.9)),
                  ((-15.2,-4.5),(-11.4,-7.35),(-8.2,-8.02)),
                  ((-3,-9.4),(5,-8.4),(8.8,-6.9)),
                  ((12.4,-5.2),(14.15,-2.35),(13.2,1.0)),
                  ((12.7,5.6),(14.2,6.7),(12.3,10.25)),
                  ((10.85,13.2),(8.4,15.05),(7.75,17.05)),
                  ((5.15,20.7),(5.1,23.5),(5.45,25.5)),
                  ((5.3,28.4),(6.4,28.8),(6.9,31.5)),
                  ((7.3,34.35),(9.0,37.85),(9.2,40.45)),
                  ((5.8,41.4),(-1.5,41.1),(-3.4,40.3)))
    blaze = blaze ^ union(head, oval(-.9,1,14.35,10.6))
    bib = shape((-8,-4), ((-13,-5),(-11,-10),(-14.8,-14.4)),
                ((-17,-18),(-14.2,-20),(-11.6,-23.5)), (12,-23.5),
                ((17.8,-19),(15.7,-14.8),(13.2,-11.4)),
                ((12,-8),(12.5,-4),(8.8,-3.0)), (-8,-4)) ^ chest
    jaw = shape((-10.7,-4), ((-11.8,-7),(-10.4,-12.1),(-8.8,-14)),
                ((-5.3,-18),(.8,-17.5),(4.7,-16)),
                ((9.9,-14.8),(11.9,-10.2),(11,-5.8)),
                ((6,-4),(-5.5,-3.4),(-10.7,-4)))
    mouth = shape((-8.75,-7), ((-6,-7.8),(-2.1,-9.2),(0,-8.4)),
                  ((3.2,-8.25),(6.7,-7.2),(9.35,-6.65)),
                  ((9.2,-9.6),(7.7,-13.6),(4,-14.6)),
                  ((-.2,-16.05),(-5.95,-15.8),(-8.3,-12.8)),
                  ((-9.3,-11.65),(-9.1,-8.75),(-8.75,-7)))
    tongue = shape((-3.7,-10.4), ((-2.7,-9.7),(-1.4,-10.1),(.05,-10.65)),
                   ((1.8,-9.95),(3.25,-9.7),(4.45,-9.9)),
                   ((4.35,-12.35),(3.95,-13.8),(2.45,-14.03)),
                   ((.3,-14.7),(-2.8,-14.25),(-3.7,-10.4)))
    teeth = union(
        shape((-7.9,-8.4),(-5.55,-9.2),((-5.45,-10.7),(-5.75,-12.0),(-6.35,-12.0)),
              ((-7.5,-11.7),(-7.95,-10.4),(-7.9,-8.4))),
        shape((6.15,-8.45),(8.35,-7.65),((8.6,-9.3),(7.75,-11.35),(6.75,-11.62)),
              ((6.15,-11.6),(5.85,-9.9),(6.15,-8.45))),
        stroke(1.03,(-4.65,-13.95),((-2.55,-14.9),(1.9,-15.25),(5.0,-13.65))))
    nose = shape((-8.75,3.4), ((-8.35,6),(-5.7,7.0),(-1.1,7.0)),
                 ((3.1,7.0),(6.55,6.1),(7.1,3.35)),
                 ((7.9,.2),(4.62,-3.1),(1.9,-4.9)),
                 ((.4,-5.8),(-2.5,-5.7),(-3.9,-4.65)),
                 ((-7.9,-2.35),(-9.3,.25),(-8.75,3.4)))
    ear_folds = union(
        stroke(1.38,(-20.9,37.5),((-26.2,33.5),(-27.8,25.7),(-27.3,18.4))),
        stroke(1.48,(20.6,37.8),((25.6,33.6),(27.0,25.2),(26.7,15.7))))
    brows = union(
        stroke(1.54,(-17.9,27),((-15.75,29.15),(-11.2,29.15),(-8.95,26.05))),
        stroke(1.51,(8.9,25.9),((11.0,28.75),(15.1,28.6),(17.8,26.3))))
    nostrils = union(oval(-4.78,.05,1.75,.95,-18,48), oval(3.48,.1,1.72,.96,18,48),
                     stroke(.87,(-.75,-2.1),((-.9,-2.85),(-.85,-3.6),(-.8,-4.45))))
    eyes, catchlights = [], []
    for x,y,rx,ry in [(-12.7,21.55,4.26,4.20),(13.2,20.8,4.48,4.15)]:
        eyes.append(oval(x,y,rx,ry,0,80))
        # Lower glint follows the wet rim. Upper dot sits on the domed iris.
        arc = [(x+(rx-.65)*cos(a), y+(ry-.65)*sin(a))
               for a in np.linspace(3.62 if x<0 else 3.88,4.34 if x<0 else 4.56,16)]
        catchlights.append(union(stroke(.91,*arc),oval(x-1.05,y+1.3,.79,.72,14,40)))
    mouth = mouth.scale((.96,.82)).translate(((-.15),-1.90))
    tongue = tongue.scale((.96,.82)).translate(((-.15),-1.90))
    teeth = teeth.scale((.88,.78)).translate(((-.15),-2.32))
    paws = []
    for x,y,angle in [(-15.2,-21.2,10),(15.5,-21.7,-10)]:
        palm = shape((-6.7,-1.65),((-7.0,1.3),(-5.7,4.7),(-3.4,5.45)),
                     ((-.6,6.85),(2.65,6.1),(4.35,4.65)),
                     ((6.2,3),(6.75,1),(6.45,-1.5)),(5.9,-3.2),
                     ((5.4,-4.85),(3.7,-5.4),(2.75,-4.9)),
                     ((2,-6.0),(.4,-6.25),(-.9,-5.55)),
                     ((-2.08,-6.07),(-3.6,-5.76),(-4.2,-4.91)),
                     ((-5.7,-5.35),(-6.45,-3.65),(-6.7,-1.65)))
        claws = union(*[oval(a,b,.56,1.05,t,32) for a,b,t in
                        [(-5,-4.24,16),(-2.43,-5.25,9),(.48,-5.75,-3),(3.94,-4.77,-12)]])
        grooves = union(stroke(.86,(-4.08,-4.82),((-4.27,-3.7),(-4.18,-2.45),(-3.88,-1.5))),
                        stroke(.86,(-.91,-5.45),((-1.13,-4.35),(-1.24,-2.6),(-1.02,-1.3))),
                        stroke(.86,(2.73,-4.85),((2.9,-3.7),(2.7,-2),(2.4,-1.12))))
        paws.append(tuple(g.rotate(angle).translate((x,y)) for g in (palm,claws,grooves)))
    return {key:value for key,value in locals().items() if key in {
        "chest","left_ear","right_ear","head","blaze","bib","jaw","mouth","tongue",
        "teeth","nose","nostrils","ear_folds","brows","eyes","catchlights","paws",
    }}


def freckles(mask, number, seed, larger=1.0):
    """Seeded irregular ticking, keeping each mark away from its neighbors."""
    rng = np.random.default_rng(seed)
    g = planar(mask).buffer(-.67)
    if g.is_empty:
        return m.CrossSection()
    x0,y0,x1,y1 = g.bounds
    marks, accepted = [], []
    for _ in range(number*180):
        x,y = rng.uniform((x0,y0),(x1,y1))
        if not g.contains(Point(x,y)):
            continue
        rx = rng.uniform(.55,1.10)*larger
        ry = rng.uniform(.47,.66)*larger
        if any(np.hypot(x-a,y-b)<rx+c+.47 for a,b,c in accepted):
            continue
        angles = np.arange(0,2*pi,pi/4)
        radii = rng.uniform(.93,1.1,len(angles))
        mark = m.CrossSection([np.column_stack([rx*np.cos(angles)*radii,
                                              ry*np.sin(angles)*radii])])
        if mark.offset(-.425).is_empty():
            continue
        marks.append(mark.rotate(rng.uniform(-75,75)).translate((x,y)))
        accepted.append((x,y,rx))
        if len(marks) == number:
            break
    return union(*marks) if marks else m.CrossSection()


def height_field(p, face, paw_forms):
    """Continuous shallow sculpt. Color masks are cut out of this same solid."""
    xs = np.linspace(-39,39,196)
    ys = np.linspace(-30,43,184)
    x,y = np.meshgrid(xs,ys)
    points = s.points(x,y)

    def dome(form, edge, rise):
        geometry = planar(form)
        distance = s.distance(points,geometry.boundary) * s.contains_xy(geometry,x,y)
        t = np.clip(distance/edge,0,1)
        return rise*np.sin(t*pi/2)

    def bump(cx,cy,rx,ry,height):
        return height*np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))

    ears = dome(p["left_ear"],4.5,.79)+dome(p["right_ear"],4.9,.84)
    ears -= dome(p["ear_folds"],.59,.33)
    forehead = dome(p["head"],7.0,.70)+bump(0,31,19,12,.35)
    muzzle = dome(p["blaze"],4.4,.46)+bump(-.85,4.8,10,15,.52)
    nose = dome(p["nose"],3.3,.60)+bump(-.8,1.9,7,6.5,.36)
    ear_folds = union(
        stroke(1.38,(-20.9,37.5),((-26.2,33.5),(-27.8,25.7),(-27.3,18.4))),
        stroke(1.48,(20.6,37.8),((25.6,33.6),(27.0,25.2),(26.7,15.7))))
    brows = union(
        stroke(1.54,(-17.9,27),((-15.75,29.15),(-11.2,29.15),(-8.95,26.05))),
        stroke(1.51,(8.9,25.9),((11.0,28.75),(15.1,28.6),(17.8,26.3))))
    nostrils = dome(p["nostrils"],.66,.29)
    eyes = sum(dome(e,2.7,.47) + dome(e-e.offset(-1.06),.51,.19) for e in p["eyes"])
    eyes += dome(p["brows"],.7,.18)
    lower = dome(p["jaw"],3,.27)-dome(p["mouth"],2,.31)+dome(p["tongue"],1.65,.29)
    chest = dome(p["chest"],5,.34)
    face_height = BASE+.67+np.maximum(ears,forehead)+muzzle+nose-nostrils+eyes+lower+chest
    face_height = np.minimum(face_height,5.50)
    heights = np.where(s.contains_xy(planar(face),x,y), face_height, BASE+.67)
    for palm,claws,grooves in paw_forms:
        t = BASE+1.39+dome(palm,4.0,1.37)-dome(grooves,.48,.24)+dome(claws,.47,.12)
        heights = np.where(s.contains_xy(planar(palm),x,y),t,heights)
    # An enclosing flat bottom lets the portrait be clipped into separate color volumes.
    xy = np.column_stack((x.ravel(),y.ravel()))
    vertices = np.vstack((np.column_stack((xy,heights.ravel())),
                          np.column_stack((xy,np.full(len(xy),2.0)))))
    ny,nx = x.shape
    a = np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()
    top = np.vstack((np.column_stack((a,a+1,a+nx+1)),
                     np.column_stack((a,a+nx+1,a+nx))))
    ring = np.concatenate((np.arange(nx-1),np.arange(nx-1,nx*ny-1,nx),
                           np.arange(nx*ny-1,nx*(ny-1),-1),np.arange(nx*(ny-1),0,-nx)))
    b = np.roll(ring,-1)
    n = len(xy)
    triangles = np.vstack((top,top[:,::-1]+n,
                           np.column_stack((ring,b+n,b)),np.column_stack((ring,ring+n,b+n))))
    field = m.Manifold(m.Mesh64(vertices.astype(np.float64),triangles.astype(np.uint64)))
    assert field.status() == m.Error.NoError
    return field


def remove_null_shells(model):
    # Coplanar Boolean faces can leave closed zero-volume numerical shells.
    # Discard those before export, keeping every printable component.
    valid = [shell for shell in model.decompose() if abs(shell.volume()) > 1e-7]
    return m.Manifold.compose(valid)


def design():
    disk = oval(0,0,50,50,0,720)
    border = oval(0,0,49.45,49.45,0,720)
    inset = oval(0,0,46.95,46.95,0,720)
    # The 5.0 mm outer eye radius leaves a 2.75 mm nominal wall at the crown.
    eye = oval(0,51.4,5,5,0,192)
    neck = shape((-5.8,47.1),((-4.6,49.15),(-4.83,51.0),(-4.7,52.55)),
                 (4.7,52.55),((4.83,51.0),(4.6,49.15),(5.8,47.1)))
    hole = oval(0,51.4,2.25,2.25,0,192)

    half_bow = shape((0,46.65),((4.75,53.1),(16.45,56.5),(24,55.25)),
                     ((30.25,54.3),(32.0,49.75),(29.3,46.45)),
                     ((26.5,42.35),(16.1,43.8),(9.7,44.9)),
                     ((17.8,41.3),(24.7,37.65),(27.95,31.45)),
                     ((28.7,30.0),(27.9,29.55),(26.75,30.45)),
                     (22.4,34.4),(20.8,32.15),
                     ((19.65,31.05),(19.8,32.6),(18.75,33.85)),
                     ((13.6,40.5),(6.75,44.15),(0,45.6)))
    knot = oval(0,46.1,4.0,2.38,-2,100)
    bow = union(half_bow,mirror(half_bow),knot)-hole.offset(2.55)
    folds = union(stroke(1.05,(3.45,46.8),((10.5,48.05),(20.65,50.75),(28.55,48.36))),
                  stroke(1.0,(5.3,48.3),((11.95,52.35),(19.55,54.02),(24.9,52.77))),
                  stroke(.92,(7.7,44.5),((14.7,42.02),(20.55,38.9),(24.75,34.85))))
    folds = union(folds,mirror(folds), oval(0,46.05,2.02,1.12,-2,56)) ^ bow.offset(-.36)
    p = portrait()
    # At the shoulder of the bow, the two tails end alongside Pepper's ears.
    bow = bow - union(p["left_ear"],p["right_ear"],p["head"]).offset(.72)
    folds = folds ^ bow.offset(-.35)
    footprint = union(disk,eye,neck,bow)-hole

    bone = shape((-23.25,-21.25),((-26.9,-21),(-28.5,-16.1),(-33.65,-17.3)),
                 ((-39.1,-18.3),(-40.28,-24.2),(-37.04,-27.1)),
                 ((-41.5,-31.7),(-36.3,-38.8),(-30.95,-36.95)),
                 ((-27.3,-35.95),(-27.4,-33.8),(-23.25,-34.05)),
                 ((-10.4,-34.9),(10.8,-34.9),(23.25,-34.05)),
                 ((27.4,-33.8),(27.3,-35.95),(30.95,-36.95)),
                 ((36.3,-38.8),(41.5,-31.7),(37.04,-27.1)),
                 ((40.28,-24.2),(39.1,-18.3),(33.65,-17.3)),
                 ((28.5,-16.1),(26.9,-21),(23.25,-21.25)),
                 ((12,-22.3),(-12,-22.3),(-23.25,-21.25))).scale((.97,1)) ^ inset.offset(-.85)
    plate = bone.offset(-1.34)
    name = lettering("Pepper",16.9,(0,0),42.5,HERE/"Lobster-Regular.ttf").scale((1,.56)).offset(.10).translate((0,-28.38))
    # Bold serif with a wider outline than the script for its smaller cap size.
    year = lettering("Christmas 2026",6.0,(0,-38.25),44.5,HERE/"DejaVuSerif-Bold.ttf")
    year = year.offset(.035)
    prints = union(paw_print(-30.4,-28,-16),paw_print(30.4,-28,16))
    if not (union(name,prints)-plate).is_empty():
        raise ValueError((name.bounds(),(name-plate).area(),prints.bounds(),(prints-plate).area()))

    # Raise the front paws onto the top edge. Their nail tips stay clear of the name.
    paws = [tuple(form.translate((0,4.55)) for form in triplet) for triplet in p["paws"]]
    palms = union(*(palm for palm,_,_ in paws))
    if (palms ^ name).area() > .02:
        raise ValueError(f"Front paws obscure name by {(palms ^ name).area():.2f} mm²")
    coat = union(p["head"],p["left_ear"],p["right_ear"],p["chest"],p["jaw"],p["blaze"])
    face = union(coat,palms)
    lights = union(*p["catchlights"])
    eye_regions = union(*p["eyes"])
    ticking_muzzle = freckles(p["blaze"] - union(p["nose"].offset(.6),
                              oval(.2,31.5,4.0,9.3)), 63, 24)
    ticking_chest = freckles(p["bib"] - union(p["jaw"],p["blaze"],palms,bone), 32, 57, 1.12)
    ticking_paws = union(*(freckles(palm - union(grooves.offset(.4),claws.offset(.25)),
                                   13, 70+i)
                           for i,(palm,claws,grooves) in enumerate(paws)))
    paw_black = union(ticking_paws,*(claws for _,claws,_ in paws)) ^ palms
    chin = stroke(1.1,(-7.75,-14),((-4.78,-17.0),(2.2,-17.2),(6.35,-14.95))) ^ p["jaw"]

    firs = [tree(-38.05,-22.3,.81,2), tree(37.65,-23.2,.84,-3),
            tree(-28.2,-18.8,1.00,5), tree(28.55,-18.3,1.03,-6)]
    green, snow, twigs = [], [], []
    for fir, caps, seam in firs:
        snow = [old-fir for old in snow]
        twigs = [old-fir for old in twigs]
        green.append(fir)
        snow.append(caps)
        twigs.append(seam)
    grove = union(*green)
    drifts = union(*snow) ^ grove
    flakes = union(flake(-39.1,13.25,5.65,1.19,30), flake(39.25,12.2,5.45,1.19,30))
    greens, ribs = leaf(1.65,-45.1,.69,4)
    greens = union(greens,mirror(greens))
    ribs = union(ribs,mirror(ribs))
    berries = union(oval(0,-43.05,1.46,1.43,0,64),
                    oval(-1.62,-45.32,1.41,1.41,0,64), oval(1.62,-45.32,1.41,1.41,0,64))

    # Top-down opaque masks. Each XY column has one exposed feature.
    # Flat text and paw symbols retain the substrate below the colored glyphs.
    portrait_layers = [
        ("Pepper_Black_Fur",paw_black),("Pepper_Paws",palms),
        ("Pepper_White_Fur",lights),("Pepper_Eyes_And_Nose",union(eye_regions,p["nose"])),
        ("Pepper_Black_Fur",ticking_muzzle),("Pepper_White_Fur",p["blaze"]),
        ("Pepper_White_Fur",p["teeth"]),
        ("Pepper_Black_Fur",p["mouth"]),("Pepper_White_Fur",chin),
        ("Pepper_Black_Fur",union(p["jaw"],p["head"],p["left_ear"],p["right_ear"],ticking_chest)),
        ("Pepper_White_Fur",p["bib"]),("Pepper_Black_Fur",p["chest"]),
    ]
    features = [
        ("Red_Bow",folds,4.04),("Red_Bow",bow,3.62),
        ("Red_Outer_Border",border-inset,3.2),
        ("Black_Name_Text",name,4.05),("Black_Paw_Prints",prints,4.05),
        ("Black_Christmas_2026_Text",year,3.0),
        *[(key,g,None) for key,g in portrait_layers[:2]],
        ("White_Nameplate",plate,3.45),("Red_Nameplate_Border",bone,3.48),
        *[(key,g,None) for key,g in portrait_layers[2:]],
        ("White_Snow_Details",flakes,3.35),
        ("White_Snow_Details",drifts,3.45),
        ("Green_Christmas_Trees",union(*twigs),3.0),
        ("Green_Christmas_Trees",grove,3.21),
        ("Red_Holly_Berries",berries,3.62),
        ("Green_Holly_Leaves",ribs,3.33),("Green_Holly_Leaves",greens,3.13),
    ]
    field = height_field(p,coat,paws)
    used = m.CrossSection()
    pieces = defaultdict(list)
    column_groups = defaultdict(list)
    for key,geometry,top in features:
        region = (geometry ^ footprint)-used
        if region.is_empty():
            continue
        used = used + region
        lower = BASE
        if key in ("Black_Name_Text","Black_Paw_Prints"):
            column_groups["White_Nameplate",BASE,3.45].append(region)
            lower = 3.45
        if top is None:
            column_groups[key,BASE,None].append(region)
        else:
            column_groups[key,lower,top].append(region)

    for (key,low,high),regions in column_groups.items():
        mask = union(*regions)
        column = mask.extrude((high or 5.7)-low).translate((0,0,low))
        pieces[key].append(column if high is not None else column ^ field)
    pieces["White_Base"].append(footprint.extrude(BASE))
    models = {key:remove_null_shells(m.Manifold.batch_boolean(pieces[key],m.OpType.Add))
              for key in PARTS}
    single = remove_null_shells(m.Manifold.batch_boolean(list(models.values()),m.OpType.Add))
    return models, single, footprint, hole


def build(output):
    output.mkdir(parents=True,exist_ok=True)
    models, single, footprint, hole = design()
    assert single.status() == m.Error.NoError and len(single.decompose()) == 1
    assert abs(sum(part.volume() for part in models.values())-single.volume()) < .025
    assert -1e-8 <= single.bounding_box()[2] <= 1e-8
    assert 5.49 <= single.bounding_box()[5] <= 5.50001
    # A section just inside the backing must equal the full silhouette.
    assert abs(single.slice(.12).area()-footprint.area()) < .01
    assert abs((footprint ^ hole).area()) < .001
    assert len(footprint.offset(-1.5).decompose()) == 1
    assert (hole.offset(2.5)-hole-footprint).area() < .001
    # A higher section must sit entirely on model material immediately below.
    # The first layer uses the footprint as the virtual bed contact surface.
    lower = footprint
    unsupported = []
    for level in np.arange(.06, 5.50, .12):
        higher = single.slice(float(level))
        unsupported.append((higher-lower).area())
        lower = higher
    assert max(unsupported) < .001
    profile = HERE/"P2S_profile.json"
    settings = json.loads(profile.read_text())
    settings["filament_colour"] = list(COLORS.values())
    settings["print_settings_id"] = "0.12mm Pepper Relief @BBL P2S"
    settings["enable_support"] = "0"
    settings["layer_height"] = "0.12"
    assert all(not model.is_empty() and model.status() == m.Error.NoError for model in models.values())
    io.save_project(output/f"{NAME}.3mf", models, settings, "Pepper - Christmas 2026",
                    COLORS, PARTS, PLATE_TRANSFORM)
    io.save_stl(output/f"{NAME}.stl",single)
    stl_folder = output/"STL_Color_Groups"
    stl_folder.mkdir(exist_ok=True)
    for slot,color in enumerate(COLORS,1):
        model = m.Manifold.batch_boolean([v for k,v in models.items() if PARTS[k]==color],m.OpType.Add)
        assert model.status() == m.Error.NoError
        io.save_stl(stl_folder/f"AMS_{slot}_{color}.stl",remove_null_shells(model))
    report = {
        "width_mm": round(single.bounding_box()[3]-single.bounding_box()[0],4),
        "height_including_loop_mm": round(single.bounding_box()[4]-single.bounding_box()[1],4),
        "thickness_mm": round(single.bounding_box()[5],4),
        "combined_volume_mm3": round(single.volume(),5),
        "sum_of_parts_mm3": round(sum(p.volume() for p in models.values()),5),
        "connected_shells": len(single.decompose()),
        "indexed_parts": {k:{"filament": PARTS[k], "triangles": len(io.export_coordinates(p)[1]),
                             "volume_mm3": round(p.volume(),5)} for k,p in models.items()},
        "loop": {"hole_mm": 4.5, "nominal_crown_wall_mm": 2.75,
                 "verified_annular_wall_at_least_mm": 2.5},
        "model_section_checks": {"section_count": len(unsupported),
                                 "max_unsupported_area_mm2": round(max(unsupported),8)},
        "layer_height_mm": 0.12,
    }
    (output/"Geometry_Validation.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"export")
    args = parser.parse_args()
    build(args.output)
