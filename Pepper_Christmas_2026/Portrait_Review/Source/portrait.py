"""Anatomy and continuous black-and-white relief traced from Pepper's reference."""
from math import pi
import numpy as np
import shapely as s
from shapely.geometry import Point
import manifold3d as m

from mesh_tools import ellipse, planar, shape, stroke, union


def palette_mask(form, amplitude, seed):
    """Break up long coat boundaries without microscopic isolated flecks."""
    rng = np.random.default_rng(seed)
    closed = planar(form).exterior
    distance = np.linspace(0, closed.length, int(closed.length/.43), endpoint=False)
    ring = np.array([closed.interpolate(t).coords[0] for t in distance])
    tangent = np.roll(ring,-1,axis=0)-np.roll(ring,1,axis=0)
    outward = tangent[:,[1,0]]*np.array([1,-1])
    outward /= np.linalg.norm(outward,axis=1)[:,None]
    phase = 2*pi*distance/closed.length
    amount = sum(amplitude*weight*np.sin(freq*phase+rng.uniform(0,2*pi))
                 for freq,weight in ((9,.48),(17,.24),(27,.17),(37,.11)))
    return m.CrossSection([ring+outward*amount[:,None]])


def ticking(mask, groups, seed):
    """Scatter elongated, irregular marks around pigment concentrations."""
    rng = np.random.default_rng(seed)
    safe = planar(mask).buffer(-.20)
    existing, marks = [], []
    for cx,cy,sx,sy,number in groups:
        count = 0
        for _ in range(number*90):
            x,y = rng.normal((cx,cy),(sx,sy))
            if not safe.contains(Point(x,y)):
                continue
            radius = rng.uniform(.51,.84)
            if any(np.hypot(x-a,y-b)<.68*(r+radius)+.33 for a,b,r in existing):
                continue
            angle = rng.uniform(-pi,pi)
            phase = np.arange(12)*2*pi/12
            radii = 1+rng.uniform(-.10,.13,len(phase))
            long = radii*radius*rng.uniform(1.08,1.55)
            cross = radii*rng.uniform(.45,.60)
            mark = m.CrossSection([np.column_stack((long*np.cos(phase),cross*np.sin(phase)))])
            mark = mark.rotate(angle*180/pi).translate((x,y))
            if mark.offset(-.425).is_empty() or not (mark-mask).is_empty():
                continue
            marks.append(mark)
            existing.append((x,y,radius))
            count += 1
            if count >= number:
                break
    return union(*marks) if marks else m.CrossSection()


def anatomy():
    # The broad crown, asymmetric eye line and off-center muzzle are traced
    # from the original photo. The paws and visible breast follow the approved pose.
    skull = shape((-20,32.0),((-18.6,37.1),(-14.1,39.35),(-7.7,39.75)),
                  ((-3.2,40.07),(-.8,40.30),(3.0,40.36)),
                  ((7.7,40.32),(14.2,39.72),(19.5,37.6)),
                  ((23.8,35.0),(24.3,29.0),(23.3,23.9)),
                  ((22.5,17.4),(22.15,11.6),(18.5,8.0)),
                  ((14.9,5.25),(12.5,1.3),(10.8,-4.1)),
                  ((9.4,-9.9),(6.0,-14.5),(-.7,-15.45)),
                  ((-6.8,-15.5),(-12.5,-12.2),(-14.2,-6.4)),
                  ((-15.4,-1.55),(-15.7,3.1),(-18.2,8.7)),
                  ((-21.6,14.35),(-23,21.0),(-22.5,25.3)),
                  ((-22.1,28.2),(-21.4,30.0),(-20,32.0)))
    ear_left = shape((-15.4,37.6),((-20.2,41.4),(-24.0,37.7),(-27.3,35.45)),
                      ((-30.4,33.5),(-34.7,30.7),(-34.35,27.8)),
                      ((-34.0,24.2),(-33.35,22.55),(-34.7,16.3)),
                      ((-35.4,12.3),(-34.0,9.1),(-31.05,8.8)),
                      ((-27.1,7.95),(-24.9,13.8),(-23.8,18.0)),
                      ((-22.6,22.2),(-22.8,33.1),(-15.4,37.6)))
    ear_right = shape((15.4,38.0),((19.3,41.1),(23.6,37.5),(28.3,35.0)),
                       ((31.6,33.1),(36.4,31.1),(36.95,28.2)),
                       ((37.5,25.6),(35.65,22.7),(35.75,17.05)),
                       ((35.3,10.45),(33.1,6.45),(29.45,6.2)),
                       ((25.4,5.5),(23.7,11.45),(22.8,16.7)),
                       ((21.65,22.8),(23.7,33.6),(15.4,38.0)))
    chest = shape((-15.9,1.7),((-17.0,-3.1),(-17.1,-11.4),(-22.25,-19.7)),
                  ((-22.4,-23.4),(-12.6,-24.3),(-6.25,-24.2)), (10.65,-24.3),
                  ((18.2,-24.1),(23.5,-22.7),(22.5,-19.4)),
                  ((19.3,-15.5),(17.5,-9.0),(17.3,-4.0)),
                  ((16.9,2.7),(15.0,6.6),(17.25,10.2)),
                  (8.25,9.8),(-11.0,6.4),(-15.9,1.7))
    bib = shape((-12.4,-1), ((-14.6,-7.4),(-15.66,-11.2),(-19.45,-16.5)),
                ((-21.5,-20.8),(-18.35,-23.4),(-13.15,-24.2)), (15.1,-24.3),
                ((21.0,-21.4),(18.0,-17.3),(16.2,-13.0)),
                ((13.3,-8.75),(13.65,-2.6),(12.6,5.65)), (6.9,7),(-12.4,-1))
    white = shape((-.5,40.35),((-1.65,38.4),(-5.3,37.15),(-5.65,33.8)),
                  ((-6.7,30.5),(-5.4,27.0),(-6.2,24.85)),
                  ((-7.15,21.4),(-6.8,19.0),(-8.25,16.15)),
                  ((-9.6,13.0),(-12.1,10.1),(-13.12,4.95)),
                  ((-13.75,2.15),(-15.3,-2.75),(-13.85,-6.55)),
                  ((-12.55,-10.45),(-9.3,-12.7),(-5.0,-13.48)),
                  ((.9,-14.3),(5.4,-13.5),(8.85,-9.4)),
                  ((11.85,-5.9),(12.2,-1.8),(11.38,1.8)),
                  ((10.7,6.55),(8.4,10.7),(6.65,13.25)),
                  ((4.8,16.85),(5.22,19.88),(4.8,22.8)),
                  ((4.64,25.5),(5.52,26.96),(5.33,29.75)),
                  ((5.15,32.94),(6.9,36.65),(8.2,40.4)),
                  ((5.44,41.0),(1.68,40.88),(-.5,40.35)))
    blaze = palette_mask(white,.68,12) ^ skull
    bib = palette_mask(bib,.61,52) ^ chest
    nose = shape((-9.8,-1.0),((-9.35,.65),(-6.6,1.8),(-3.35,1.72)),
                 ((-.1,1.69),(3.68,.85),(4.9,-.82)),
                 ((5.7,-2.15),(5.2,-4.14),(4.05,-5.4)),
                 ((2.95,-6.7),(1.20,-6.93),(-.10,-7.62)),
                 ((-1.45,-8.7),(-3.55,-8.70),(-5.0,-7.86)),
                 ((-6.09,-7.14),(-8.37,-6.8),(-9.38,-5.3)),
                 ((-10.34,-3.92),(-10.5,-2.40),(-9.8,-1.0)))
    left_nostril = shape((-8.43,-4.48),((-8.52,-3.5),(-7.2,-3.23),(-6.04,-3.65)),
                         ((-4.92,-4.08),(-4.4,-4.83),(-4.88,-5.47)),
                         ((-5.53,-6.1),(-6.5,-5.67),(-7.21,-5.47)),
                         ((-7.83,-5.24),(-8.28,-5.10),(-8.43,-4.48)))
    right_nostril = shape((.29,-4.88),((.03,-4.13),(.82,-3.63),(1.81,-3.45)),
                          ((2.98,-3.26),(3.85,-3.49),(3.89,-4.25)),
                          ((3.92,-5.16),(2.91,-5.68),(2.07,-5.63)),
                          ((1.19,-5.66),(.52,-5.54),(.29,-4.88)))
    mouth_crease = shape((-12.65,-8.76),((-10.5,-9.6),(-8.64,-10.37),(-6.20,-10.68)),
                         ((-3.65,-10.95),(-.75,-11.0),(2.06,-10.78)),
                         ((4.62,-10.46),(6.5,-9.87),(8.47,-8.57)),
                         ((7.65,-9.99),(5.17,-11.57),(2.45,-11.81)),
                         ((.24,-12.15),(-3.41,-12.11),(-6.45,-11.63)),
                         ((-9.25,-11.22),(-11.03,-10.06),(-12.65,-8.76)))
    philtrum = stroke(.90,(-2.75,-7.5),((-2.65,-8.79),(-2.92,-9.72),(-2.72,-10.65)))
    mouth = (mouth_crease ^ skull) + (philtrum ^ blaze)

    eyes = []
    for cx,cy,sx,sy,angle in [(-13.17,21.94,.96,.99,5),(11.8,21.03,1.0,.96,-6)]:
        lids = shape((-4.03,-.09),((-3.32,1.27),(-2.46,2.62),(-.21,2.90)),
                     ((1.66,3.05),(3.11,1.92),(3.83,.65)),
                     ((4.03,.17),(4.06,-.04),(3.63,-.55)),
                     ((2.51,-1.98),(1.3,-2.54),(-.27,-2.51)),
                     ((-1.97,-2.49),(-3.01,-1.75),(-4.03,-.09)))
        lids = lids.scale((sx,sy)).rotate(angle).translate((cx,cy))
        glint = ellipse(cx-.86,cy+1.16,.60,.54,-18,44)
        eyes.append((cx,cy,lids,glint))
    dog = union(skull,ear_left,ear_right,chest)
    blaze -= union(ear_left,ear_right) - skull
    chin = shape((-14.25,-8.52),((-9.6,-9.72),(-3.1,-11.05),(3.75,-10.05)),
                 ((6.78,-9.65),(8.49,-8.73),(9.85,-7.59)),
                 (11.75,-16.52),(2.2,-18.0),(-15.9,-16.05),(-14.25,-8.52))
    coat_white = (bib-skull) + blaze + (chin ^ skull)
    muzzle_marks = ticking(blaze-nose.offset(.38)-mouth.offset(.16),[
        (-5.45,34.5,1.18,3.90,8),(5.45,34.2,1.1,4.1,7),(-6.1,22.0,1.65,3.5,10),
        (4.15,21.3,1.5,3.0,9),(-7.5,13.2,2.95,2.7,17),(3.4,13.3,3.6,2.9,14),
        (-8.8,5.45,3.1,2.7,18),(4.1,5.85,3.1,2.6,17),(-11.6,-3.17,1.85,3.2,15),
        (8.0,-2.9,1.76,3.25,15),(-3.1,-9.34,2.6,1.0,5),
    ],43)
    breast_marks = ticking(bib-skull.offset(.15),[
        (-12.0,-18.6,2.3,3,18),(12,-15.6,2.2,3.8,20),(3.2,-21.3,4.5,2.0,14),
        (-5.2,-20.9,3.1,2.3,12),
    ],71)

    paws = []
    for i,(x,y,angle) in enumerate([(-15.1,-17.4,12),(15.4,-17.65,-12)]):
        outline = shape((-6.7,-2.0),((-7.05,.15),(-6.0,3.13),(-4.63,4.44)),
                        ((-3.4,5.55),(-1.8,6.4),(.26,6.40)),
                        ((2.82,6.37),(4.6,4.80),(5.67,3.30)),
                        ((6.75,1.6),(6.99,-1.3),(6.35,-3.01)),
                        ((6.05,-4.15),(5.02,-5.27),(3.88,-5.32)),
                        ((3.25,-5.33),(2.85,-5.05),(2.6,-4.87)),
                        ((2.13,-5.77),(1.26,-6.14),(.57,-6.09)),
                        ((-.42,-6.04),(-.82,-5.67),(-1.09,-5.29)),
                        ((-2.06,-5.89),(-3.64,-5.36),(-4.12,-4.45)),
                        ((-5.40,-4.50),(-6.5,-3.58),(-6.7,-2.0)))
        claw = union(ellipse(-4.98,-3.87,.54,.95,14,34),ellipse(-2.54,-4.81,.52,.90,10,34),
                     ellipse(.56,-5.41,.53,.89,-2,34),ellipse(4.31,-4.78,.51,.89,-15,34)) ^ outline
        grooves = union(
            stroke(1.02,(-4.10,-4.58),((-4.1,-3.95),(-3.72,-2.80),(-3.71,-1.32))),
            stroke(1.03,(-1.09,-5.4),((-1.28,-4.39),(-1.39,-3.27),(-1.25,-1.17))),
            stroke(1.12,(2.60,-5.01),((2.50,-4.15),(2.10,-2.68),(2.18,-1.15))))
        marks = ticking(outline-claw.offset(.2)-grooves.offset(.20),[
            (-3.3,2.25,1.65,1.75,8),(1.0,2.45,2.17,1.95,9),(3.3,.25,1.4,1.65,6)
        ],112+i)
        convert = lambda f: f.rotate(angle).translate((x,y))
        paws.append((x,y,angle,convert(outline),convert(union(claw,marks)),convert(grooves)))

    return dict(skull=skull,ear_left=ear_left,ear_right=ear_right,chest=chest,dog=dog,
                nose=nose,nostrils=(left_nostril,right_nostril),eyes=eyes,mouth=mouth,
                blaze=blaze,coat_white=coat_white,ticking=union(muzzle_marks,breast_marks),
                paws=paws)
