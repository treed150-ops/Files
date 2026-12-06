"""Pepper portrait ornament. XY coordinates are millimeters, +Y toward the loop."""
import argparse
from collections import defaultdict
from pathlib import Path
import json

import manifold3d as m
import numpy as np

from mesh_tools import ellipse as oval, shape, stroke, union, flake, leaf, lettering

from portrait import anatomy
from sculpt import portrait_field, bow_field, tree_field

HERE = Path(__file__).resolve().parent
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
    p = anatomy()
    # Give the natural ear roots room beneath the ribbon tails.
    bow = bow - (union(p["ear_left"],p["ear_right"],p["skull"]).offset(.63)
                 ^ oval(0,26.3,50,14.1,0,120))
    footprint = union(disk,eye,neck,bow)-hole

    bone = shape((-22.2,-21.35),((-25.65,-21.16),(-27.28,-17.66),(-30.80,-17.11)),
                 ((-35.50,-16.3),(-39.27,-20.53),(-37.95,-24.36)),
                 ((-37.64,-25.35),(-36.95,-26.15),(-36.71,-27.06)),
                 ((-36.56,-27.69),(-37.50,-28.45),(-37.56,-29.61)),
                 ((-38.27,-33.31),(-34.86,-36.12),(-31.17,-35.88)),
                 ((-27.29,-35.48),(-26.3,-33.10),(-22.2,-33.49)),
                 ((-9.6,-34.39),(10.0,-34.39),(22.2,-33.49)),
                 ((26.3,-33.10),(27.29,-35.48),(31.17,-35.88)),
                 ((34.86,-36.12),(38.27,-33.31),(37.56,-29.61)),
                 ((37.50,-28.45),(36.56,-27.69),(36.71,-27.06)),
                 ((36.95,-26.15),(37.64,-25.35),(37.95,-24.36)),
                 ((39.27,-20.53),(35.5,-16.3),(30.80,-17.11)),
                 ((27.28,-17.66),(25.65,-21.16),(22.2,-21.35)),
                 ((10.4,-22.33),(-10.4,-22.33),(-22.2,-21.35))).scale((.962,1))
    plate = bone.offset(-1.08)
    name = lettering("Pepper",19,(0,0),43.25,HERE/"GreatVibes-Regular.ttf")
    name = name.scale((1,.45)).offset(.102).translate((0,-28.0))
    # Bold serif with a wider outline than the script for its smaller cap size.
    year = lettering("Christmas 2026",6.0,(0,-38.25),44.5,HERE/"DejaVuSerif-Bold.ttf")
    year = year.offset(.035)
    prints = union(paw_print(-30.4,-28,-16),paw_print(30.4,-28,16))
    if not (union(name,prints)-plate).is_empty():
        raise ValueError((name.bounds(),(name-plate).area(),prints.bounds(),(prints-plate).area()))

    palms = union(*(paw[3] for paw in p["paws"]))
    paw_ticking = union(*(paw[4] for paw in p["paws"]))
    lights = union(*(entry[3] for entry in p["eyes"]))
    eyes = union(*(entry[2] for entry in p["eyes"]))
    if (palms ^ name).area() > .025:
        raise ValueError("The toes obscure the name.")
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
    flakes = union(flake(-39.2,13.25,5.65,1.29,30),flake(39.6,11.4,5.37,1.29,30))
    greens, ribs = leaf(1.65,-45.1,.69,4)
    greens = union(greens,mirror(greens))
    ribs = union(ribs,mirror(ribs))
    berries = union(oval(0,-43.05,1.46,1.43,0,64),
                    oval(-1.62,-45.32,1.41,1.41,0,64), oval(1.62,-45.32,1.41,1.41,0,64))

    # Top-down opaque masks. Each XY column has one exposed feature.
    # Flat text and paw symbols retain the substrate below the colored glyphs.
    features = [
        ("Red_Bow",bow,"bow"),
        ("Red_Outer_Border",border-inset,3.2),
        ("Black_Name_Text",name,4.05),("Black_Paw_Prints",prints,4.05),
        ("Black_Christmas_2026_Text",year,3.0),
        ("Pepper_Black_Fur",paw_ticking,"portrait"),("Pepper_Paws",palms,"portrait"),
        ("White_Nameplate",plate,3.45),("Red_Nameplate_Border",bone,"decor"),
        ("Pepper_White_Fur",lights,"portrait"),
        ("Pepper_Eyes_And_Nose",union(eyes,p["nose"]),"portrait"),
        ("Pepper_Black_Fur",union(p["ticking"],p["mouth"]),"portrait"),
        ("Pepper_White_Fur",p["coat_white"],"portrait"),
        ("Pepper_Black_Fur",p["dog"],"portrait"),
        ("White_Snow_Details",flakes,"decor"),("White_Snow_Details",drifts,"decor"),
        ("Green_Christmas_Trees",grove,"decor"),
        ("Red_Holly_Berries",berries,3.62),
        ("Green_Holly_Leaves",ribs,3.33),("Green_Holly_Leaves",greens,3.13),
    ]
    surfaces = {
        "portrait":portrait_field(p),
        "bow":bow_field(bow,knot),
        "decor":tree_field(grove,drifts,union(*twigs),flakes,bone-plate),
    }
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
        column_groups[key,lower,top].append(region)

    for (key,low,high),regions in column_groups.items():
        mask = union(*regions)
        surface = surfaces.get(high)
        ceiling = 5.7 if surface is not None else high
        column = mask.extrude(ceiling-low).translate((0,0,low))
        pieces[key].append(column if surface is None else column ^ surface)
    pieces["White_Base"].append(footprint.extrude(BASE))
    models = {key:remove_null_shells(m.Manifold.batch_boolean(pieces[key],m.OpType.Add))
              for key in PARTS}
    single = remove_null_shells(m.Manifold.batch_boolean(list(models.values()),m.OpType.Add))
    return models, single, footprint, hole


def preview(output):
    """Generate intermediate render geometry only. Print exports are gated on approval."""
    output.mkdir(parents=True,exist_ok=True)
    models, whole, footprint, hole = design()
    bounds = whole.bounding_box()
    print("Overall bounds:", bounds, flush=True)
    assert np.allclose(bounds,(-50,-50,0,50,56.4,5.5),atol=.012)
    assert all(model.status() == m.Error.NoError for model in models.values())
    assert whole.status() == m.Error.NoError
    assert abs(sum(p.volume() for p in models.values())-whole.volume()) < .03
    assert (hole.offset(2.5)-hole-footprint).area() < .001
    meshes = {}
    material_map = {}
    for name,part in models.items():
        mesh = part.simplify(.0001).to_mesh()
        meshes[name+"_vertices"] = mesh.vert_properties[:,:3]
        meshes[name+"_triangles"] = mesh.tri_verts
        material_map[name] = list(COLORS).index(PARTS[name])
    np.savez_compressed(output/"preview_mesh.npz",**meshes)
    (output/"preview_materials.json").write_text(json.dumps({
        "colors":list(COLORS.values()),"parts":material_map},indent=2))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",default=HERE/"draft",type=Path)
    preview(parser.parse_args().output)
