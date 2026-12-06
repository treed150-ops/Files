"""Inspect actual Bambu Studio print lines against the approved artwork."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
from PIL import Image,ImageDraw
import shapely as s

from build import SVG, union
from read_art import artwork

PARAM=re.compile(r"([XYEIJ])(-?\d*\.?\d+)")
INKS=np.array([[255,255,255],[15,15,16],[224,0,22],[0,63,22],[63,72,74]],np.uint8)


def audit(gcode,project,output):
    scale,art=artwork(SVG)
    bounds=union(*(r for regions in art.values() for r in regions)).bounds
    with ZipFile(project) as z:
        model=ET.fromstring(z.read("3D/3dmodel.model"))
    offx,offy,_=map(float,model.find("./{*}build/{*}item").attrib["transform"].split()[-3:])
    x0,y0,x1,y1=bounds
    ox=(x0+x1)/2
    oy=(y0+y1)/2
    raster=Image.new("L",(1254,1264),4)
    canvas=ImageDraw.Draw(raster)
    roles=Counter()
    z=None
    widths={}
    slot=0
    x=y=0.
    radius=0.22
    role="Custom"
    layers=set()
    color_layers=set()
    xy=lambda xx,yy: (ox+(xx-offx)/scale,oy-(yy-offy)/scale)
    for row in gcode.open():
        if row.startswith("; Z_HEIGHT: "):
            z=float(row.partition(":")[2])
            layers.add(z)
        elif row.startswith("; FEATURE: "):
            role=row.partition(":")[2].strip()
        elif row.startswith("; LINE_WIDTH: "):
            radius=float(row.partition(":")[2])
        elif re.match(r"^T[0-3]\s",row):
            slot=int(row[1])
        elif row.startswith(("G0 ","G1 ","G2 ","G3 ")):
            a={key:float(v) for key,v in PARAM.findall(row.partition(";")[0])}
            xx,yy=a.get("X",x),a.get("Y",y)
            movable = (xx,yy)!=(x,y) or ("I" in a and "J" in a)
            if z is not None and movable and a.get("E",0)>0 and role not in ("Custom","Prime tower"):
                pp,qq=xy(x,y),xy(xx,yy)
                if all(x0-1<ix<x1+1 and y0-1<iy<y1+1 for ix,iy in (pp,qq)):
                    coords=[pp,qq]
                    if row[:2] in ("G2","G3") and ("I" in a or "J" in a):
                        cx,cy=x+a.get("I",0),y+a.get("J",0)
                        start=math.atan2(y-cy,x-cx)
                        finish=math.atan2(yy-cy,xx-cx)
                        delta=((finish-start)%(2*math.pi) if row.startswith("G3") else
                               -((start-finish)%(2*math.pi)))
                        if abs(delta)<1e-8 and (xx,yy)==(x,y):
                            delta=2*math.pi if row.startswith("G3") else -2*math.pi
                        r=math.hypot(x-cx,y-cy)
                        count=max(2,math.ceil(abs(delta)*r/.15))
                        coords=[xy(cx+r*math.cos(t),cy+r*math.sin(t))
                                for t in np.linspace(start,start+delta,count)]
                    canvas.line(coords,fill=slot,width=max(1,round(radius/scale)))
                    roles[role]+=1
                    widths[slot]=min(widths.get(slot,float("inf")),radius)
                    color_layers.add((slot,z))
            x,y=xx,yy
    actual=np.array(raster)
    Image.fromarray(INKS[actual]).save(output/"Pepper_Final_Toolpath_Check.png")
    yy,xx=np.ogrid[:actual.shape[0],:actual.shape[1]]
    points=s.points(np.broadcast_arrays(xx+.5,yy+.5)[0],np.broadcast_arrays(xx+.5,yy+.5)[1])
    accents=[]
    for color,regions in art.items():
        ink=list(art).index(color)
        for i,p in enumerate(regions,1):
            if p.buffer(-.225/scale).is_empty or (color=="White" and i in (5,6,20,21,23)):
                xlo,ylo,xhi,yhi=p.bounds
                ixa,ixb=int(xlo),int(xhi)+1
                iya,iyb=int(ylo),int(yhi)+1
                target=s.contains(p,points[iya:iyb,ixa:ixb])
                hit=np.count_nonzero((actual[iya:iyb,ixa:ixb]==ink)&target)
                accents.append({"region":f"AMS_{ink+1}_{color}_{i:03}",
                                "contains_0_45mm_disk":not p.buffer(-.225/scale).is_empty,
                                "visible_matching_toolpath_pixels":int(hit)})
    assert sorted(widths)==list(range(4))
    assert not any("support" in role.lower() for role in roles)
    assert len(layers)==50
    metrics={
        "layer_count":len(layers),"no_support_extrusions":True,
        "actual_extrusion_roles":dict(roles),"color_layer_pairs":len(color_layers),
        "minimum_reported_line_width_mm_by_slot":{i+1:v for i,v in widths.items()},
        "small_feature_checks":accents,
    }
    print(json.dumps(metrics,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("gcode",type=Path)
    p.add_argument("project",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    audit(a.gcode,a.project,a.output)
