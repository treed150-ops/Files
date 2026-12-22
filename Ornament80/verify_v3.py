"""Read saved meshes back and check across-flat dimensions on both axes."""
import numpy as np
import trimesh as tr
from zipfile import ZipFile
from xml.etree import ElementTree as ET

def read(name):
    m=tr.load(f'stl/{name}.stl')
    assert m.is_volume and m.is_watertight and m.body_count==1
    return m

def spans(m,z):
    lines=m.section([0,0,1],[0,0,z]).discrete
    return np.array(sorted([np.ptp(line[:,:2],axis=0) for line in lines],key=lambda xy:xy[0]))

def check(body,lid,w,h,c):
    # The body seat starts 3 mm below the top. Check both 45 degree ramps.
    for dz in (.15,.30,.75,1.5,2.25,2.70,2.85):
        opening=spans(body,h-3+dz)[0]
        plug=spans(lid,dz)[-1]
        np.testing.assert_allclose(opening,w+2*max(0,dz-2.4),atol=.0001)
        np.testing.assert_allclose(plug,w-2*(c+max(0,.6-dz)),atol=.0001)
        if dz==1.5:
            print(w,opening,plug,'clearance per side',(opening-plug)/2)
    np.testing.assert_allclose(spans(body,h-3.01)[0],w-4.8,atol=.0001)
    np.testing.assert_allclose(spans(lid,10.5)[0],w,atol=.0001)

check(read('Medium'),read('Lid'),228,80,.20)
check(read('L0.20_socket'),read('L0.20_plug'),36,12,.20)
names=[]
mass=0
for c in (.05,.10,.15):
    code=f'L{c:.2f}'
    pair=[code+'_BODY',code+'_LID']
    names.extend(pair)
    b,l=map(read,pair)
    check(b,l,36,12,c)
    grams=(b.volume+l.volume)*.00124
    print(code,grams,'g')
    mass+=grams
file='Coupons_V3.3mf'
with ZipFile(file) as z:
    root=ET.fromstring(z.read('Metadata/model_settings.config'))
    assert len(root.findall('plate'))==1
    assert len(root.findall('plate/model_instance'))==6
    assert sorted(n.get('value') for n in root.findall("object/metadata[@key='name']"))==sorted(names)
scene=tr.load(file)
assert len(scene.graph.nodes_geometry)==6
assert all(m.is_volume for m in scene.geometry.values())
assert (scene.bounds[0]>=0).all() and (scene.bounds[1]<=256).all()
assert abs(scene.volume*.00124-mass)<.001
print(scene.bounds,mass,'g total')
