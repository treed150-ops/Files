"""Read the exact closed polygon paths in the approved editable SVG."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import numpy as np
import shapely as s


def artwork(path):
    root = ET.parse(path).getroot()
    _,_,width,_ = map(float,root.attrib["viewBox"].split())
    scale = float(root.attrib["width"].removesuffix("mm"))/width
    inks = {}
    for group in root.findall("{*}g"):
        color = group.attrib["id"].split("_",2)[2]
        inks[color] = []
        for item in group.findall("{*}path"):
            rings = [np.array([(float(x),float(y)) for x,y in
                              re.findall(r"(-?[\d.]+),(-?[\d.]+)",section)])
                     for section in re.findall(r"M([^Z]+)Z",item.attrib["d"])]
            poly = s.Polygon(rings[0],rings[1:])
            assert poly.is_valid, (color,item.attrib["id"],s.is_valid_reason(poly))
            inks[color].append(poly)
    return scale,inks


if __name__=="__main__":
    scale,inks=artwork(Path(__file__).resolve().parent.parent/"Pepper_Christmas_2026_Artwork.svg")
    for c,regions in inks.items():
        print(c)
        for i,p in sorted(enumerate(regions,1),key=lambda row: -row[1].area)[:32]:
            print(i,tuple(round(v,1) for v in p.bounds),int(p.area),len(p.interiors))
