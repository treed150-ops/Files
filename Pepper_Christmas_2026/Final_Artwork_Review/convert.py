"""Trace the supplied artwork into four non-overlapping flat color regions."""
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
import shapely as s

HERE = Path(__file__).resolve().parent
SOURCE = HERE/"Pepper_Original.png"
PALETTE = np.array([(255,255,255),(15,15,16),(224,0,22),(0,63,22)],dtype=np.uint8)
LABELS = ("AMS_1_White","AMS_2_Black","AMS_3_Red","AMS_4_Green")
TRANSPARENT = 4
TARGET_HOLE = 4.5
MIN_FEATURE = .45
CONTOUR_TOLERANCE_MM = .065


def largest(mask):
    ids, _ = ndi.label(mask)
    counts = np.bincount(ids.ravel())
    return ids == 1+np.argmax(counts[1:])


def disk(radius):
    n = int(np.ceil(radius))
    y,x = np.ogrid[-n:n+1,-n:n+1]
    return x*x+y*y <= radius*radius


def fit_circle(points):
    x,y = points.T
    solution = np.linalg.lstsq(np.column_stack((2*x,2*y,np.ones(len(points)))),
                               x*x+y*y,rcond=None)[0]
    cx,cy,k = solution
    return cx,cy,(k+cx*cx+cy*cy)**.5


def isolate(image):
    # Ignore compression noise in the white background. The outer black line
    # encloses the interior whites, including the loop before cutting its hole.
    raw = largest(image.min(axis=2)<127)
    closed = ndi.binary_closing(np.pad(raw,3),structure=disk(2))[3:-3,3:-3]
    body = ndi.binary_fill_holes(closed)
    samples = []
    for y in range(350,1220,2):
        xs = np.flatnonzero(body[y])
        samples.extend(((xs[0],y),(xs[-1],y)))
    cx,cy,radius = fit_circle(np.array(samples))
    # The source crop cuts into the outer line at six o'clock. Extrapolate
    # the already-traced circular border only where its contour meets that crop.
    original_last = len(image)
    bottom_samples = []
    for yy in range(1220,original_last):
        xx = np.flatnonzero(body[yy])
        bottom_samples.extend(((xx[0],yy),(xx[-1],yy)))
    bottom_x,bottom_y,bottom_radius = fit_circle(np.array(bottom_samples))
    size_y = int(np.ceil(bottom_y+bottom_radius+3))
    y,x = np.ogrid[:size_y,:image.shape[1]]
    width_in_pixels = np.flatnonzero(body.any(axis=0))
    scale = 100.0/(width_in_pixels[-1]-width_in_pixels[0]+1)
    body = np.pad(body,((0,size_y-original_last),(0,0)))
    radial = np.hypot(x-bottom_x,y-bottom_y)
    extension = (y>=original_last) & (radial<=bottom_radius+.30)
    body |= extension
    # Fit the original interior arc from the connected white opening.
    whites,_ = ndi.label(image.min(axis=2)>=140)
    opening = whites == whites[81,626]
    edge = opening & ~ndi.binary_erosion(opening)
    yy,xx = np.nonzero(edge[:100])
    hx,hy,source_hole = fit_circle(np.column_stack((xx,yy)))
    hole_radius = TARGET_HOLE/(2*scale)
    hole_dist = np.hypot(x-hx,y-hy)
    return body,extension,radial,hole_dist,(cx,cy,radius,scale,hx,hy,source_hole,hole_radius,bottom_radius)


def masks(image):
    body,extension,radial,hole,fit = isolate(image)
    cx,cy,radius,scale,hx,hy,source_hole,hole_radius,bottom_radius = fit
    h,w = body.shape
    y,x = np.ogrid[:h,:w]
    rgb = np.pad(image,((0,h-len(image)),(0,0),(0,0)),constant_values=255).astype(float)
    r,g,b = np.moveaxis(rgb,-1,0)
    value = .2126*r+.7152*g+.0722*b
    eye_regions = (((x>=450)&(x<=550))|((x>=689)&(x<=802)))&(y>=357)&(y<=466)
    tongue = (x>=530)&(x<=664)&(y>=687)&(y<=767)
    red = ((r-g>25)&(r-b>23)&(r>=61)&~eye_regions) | (tongue&(r>156)&(r-g>17))
    green = (g-r>9)&(g-b>=5)&(g>15)
    dog = (y>=205)&(y<=904)&(x>=218)&(x<=1039)
    white = value>np.where(dog,153,144)
    # Keep compact negative-space accents derived from actual gray pixels.
    # Broad dark-gray shading remains black so it cannot overpower the ears.
    gray = (value>=42)&(value<=112)&(np.ptp(rgb,axis=2)<15)
    left_ear = (x<428)&(y>=244)&(y<592)
    right_ear = (x>797)&(y>=250)&(y<663)
    brows = (((x>=438)&(x<=548))|((x>=688)&(x<=811)))&(y>=312)&(y<=415)
    nose = (x>=511)&(x<=662)&(y>=556)&(y<643)
    accents = ndi.binary_opening(gray&(left_ear|right_ear|brows|nose),structure=disk(3))
    # Use narrower portions of the actual fur highlights. Preserve strong
    # contour cues and let the darkest shading merge into the black coat.
    accents = np.where(nose,ndi.binary_erosion(accents,structure=disk(5)),
                       ndi.binary_erosion(accents,structure=disk(5.15)))
    white |= accents
    labels = np.ones(body.shape,np.uint8)
    labels[white]=0
    trees = (y>=610)&(y<=975)&((x<380)|(x>870))
    green |= ndi.binary_dilation(green&trees,structure=disk(1))&trees&~red
    labels[green]=3
    labels[red]=2
    labels[extension]=np.where(radial[extension] >= bottom_radius-5.6,1,2)
    # Thin snowflake outlines retain their centers and gain a printable core.
    flakes = (((x>=122)&(x<=270))|((x>=987)&(x<=1129)))&(y>=471)&(y<=640)
    outline = (labels==1)&flakes
    labels[ndi.binary_dilation(outline,structure=disk(1))&flakes]=1
    labels[(hole>=hole_radius)&(hole<=hole_radius+5.6)&(y<113)] = 1
    old_shoulder=(hole>hole_radius+5.6)&(hole<source_hole+4)&(y<107)&(x>588)&(x<665)
    labels[old_shoulder] = 0
    shape = body & (hole>=hole_radius)
    labels[~shape] = TRANSPARENT

    # Remove isolated slivers and flecks that lack a nozzle-sized core.
    # Keep the original contour of surviving components, with a one-pixel
    # smoothing pass only on the fur paint so jagged raster hairs do not trace.
    raw_labels = labels.copy()
    labels.fill(TRANSPARENT)
    for ink in range(4):
        own = (raw_labels==ink)
        if ink in (0,1):
            smoothed = ndi.median_filter(own,size=3)
            fur = dog & (y>=220)&(y<908)&~eye_regions &~tongue &~nose & shape
            own = np.where(fur,smoothed,own)
        components,n = ndi.label(own)
        core = ndi.distance_transform_edt(own)>=MIN_FEATURE/(2*scale)
        retain = np.zeros(n+1,bool)
        retain[np.unique(components[core])]=True
        retain[0]=False
        labels[retain[components]&shape] = ink
    lost = (labels==TRANSPARENT)&shape
    nearest = ndi.distance_transform_edt(labels==TRANSPARENT,return_distances=False,return_indices=True)
    labels[lost] = labels[tuple(nearest[:,lost])]
    return labels,raw_labels,fit


def paths(mask):
    # Trace exact pixel edges by joining the horizontal runs as rectangles.
    # Simplify all four polygons together afterward to keep shared edges shared.
    runs = []
    for y,row in enumerate(mask):
        transitions = np.flatnonzero(np.diff(np.pad(row,(1,1)).astype(np.int8)))
        runs.extend((lo,y,hi,y+1) for lo,hi in transitions.reshape((-1,2)))
    return s.union_all(s.box(*np.array(runs).T))


def ring_string(ring):
    xy = list(ring.coords)[:-1]
    return "M"+" ".join(f"{x:.3f},{y:.3f}" for x,y in xy)+"Z"


def paint(labels):
    rgba = np.zeros((*labels.shape,4),dtype=np.uint8)
    active=labels<4
    rgba[active,:3]=PALETTE[labels[active]]
    rgba[active,3]=255
    return Image.fromarray(rgba)


def board(original,converted):
    width,height=original.size
    pad=28
    frame=Image.new("RGB",(width*2+pad*3,max(height,converted.height)+112),"#E8EBEB")
    draw=ImageDraw.Draw(frame)
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",28)
    for i,(title,im) in enumerate((("Approved artwork",original),("Four-color conversion",converted))):
        xx=pad+i*(width+pad)
        draw.text((xx,19),title,font=font,fill="#111116")
        frame.paste(im,(xx,68),im if im.mode=="RGBA" else None)
    frame.save(HERE/"Pepper_Comparison.png")


def main():
    original=Image.open(SOURCE).convert("RGB")
    labels,raw,fit=masks(np.array(original))
    cx,cy,radius,scale,hx,hy,source_hole,hole_radius,bottom_radius=fit
    traced=np.array([paths(labels==i) for i in range(4)],dtype=object)
    assert all(g.is_valid for g in traced)
    # Node the complete line network once. Neighboring regions then carry
    # identical edge vertices even when a third color meets that edge.
    edges=s.union_all([g.boundary for g in traced])
    faces=s.get_parts(s.polygonize(s.get_parts(edges)))
    assert s.coverage_is_valid(faces)
    pts=s.get_coordinates(s.point_on_surface(faces)).astype(int)
    ink_index=labels[pts[:,1],pts[:,0]]
    simplified_faces=s.coverage_simplify(faces,CONTOUR_TOLERANCE_MM/scale,
                                         simplify_boundary=True)
    assert s.coverage_is_valid(simplified_faces)
    simplified=[s.union_all(simplified_faces[ink_index==i]) for i in range(4)]
    model=s.union_all(simplified)
    assert model.geom_type=="Polygon" and len(model.interiors)==1
    # Replace the raster-sized temporary opening with the nominal circular
    # print dimension. Its center is the one fitted to the supplied opening.
    old_hole = s.Polygon(model.interiors[0])
    nominal_hole = s.Point(hx+.5,hy+.5).buffer(hole_radius,quad_segs=64)
    simplified[1] = simplified[1].union(old_hole)
    simplified = [geo.difference(nominal_hole) for geo in simplified]
    model = s.union_all(simplified)
    assert model.geom_type=="Polygon" and len(model.interiors)==1
    assert abs(sum(g.area for g in simplified)-model.area)<1e-6
    h,w=labels.shape
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",viewBox=f"0 0 {w} {h}",
                   width=f"{w*scale:.6f}mm",height=f"{h*scale:.6f}mm")
    ET.SubElement(svg,"title").text="Pepper Christmas 2026 · traced four-color approval artwork"
    for name,rgb,geo in zip(LABELS,PALETTE,simplified):
        element=ET.SubElement(svg,"g",id=name,fill="#"+"".join(f"{v:02X}" for v in rgb))
        for i,p in enumerate(s.get_parts(geo),1):
            d=" ".join(ring_string(r) for r in (p.exterior,*p.interiors))
            ET.SubElement(element,"path",id=f"{name}_{i:03}",d=d,attrib={"fill-rule":"evenodd"})
    ET.indent(svg)
    ET.ElementTree(svg).write(HERE/"Pepper_Christmas_2026_Artwork.svg",encoding="utf-8",xml_declaration=True)
    converted=paint(labels)
    converted.save(HERE/"Pepper_Christmas_2026_Four_Color.png")
    board(original,converted)
    text_check = {}
    for key,(x0,y0,x1,y1) in {
        "Pepper":(359,891,880,1053),"Christmas 2026":(350,1068,896,1137)
    }.items():
        ink = labels[y0:y1,x0:x1]==1
        opened = ndi.binary_opening(ink,structure=disk(.30/scale))
        text_check[key] = round(100*opened.sum()/ink.sum(),2)
    metrics={
        "source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "source_size_px":original.size,"vector_viewbox_px":[w,h],
        "pixel_scale_mm":scale,"main_diameter_mm":100.0,
        "fitted_circle_px": [cx,cy,radius],
        "target_hole_diameter_mm": TARGET_HOLE,
        "traced_hole_equivalent_diameter_mm": round(2*scale*np.sqrt(s.Polygon(model.interiors[0]).area/np.pi),4),
        "minimum_loop_wall_mm":round(s.distance(model.exterior,model.interiors[0])*scale,4),
        "source_opening_diameter_mm_estimate":round(2*source_hole*scale,4),
        "restored_bottom_rows":int(np.count_nonzero(np.any(labels[original.height:]<4,axis=1))),
        "cleanup_reassigned_pixels":int(np.count_nonzero(labels!=raw)),
        "svg_component_count":{label:int(s.get_num_geometries(poly)) for label,poly in zip(LABELS,simplified)},
        "lettering_area_retained_by_0_60mm_round_opening_percent":text_check,
        "svg_coverage_valid":bool(s.coverage_is_valid(simplified_faces)),
    }
    (HERE/"Trace_Measurements.json").write_text(json.dumps(metrics,indent=2)+"\n")
    print(json.dumps(metrics,indent=2))

if __name__=="__main__":
    main()
