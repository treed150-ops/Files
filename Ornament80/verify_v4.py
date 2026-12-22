"""Run from the V4 directory. Importing design checks solid interference."""
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from itertools import combinations
import numpy as np
import trimesh as tr
import design as d

assert (d.fit,d.lidfit,d.mount,d.cross,d.tagfit)==(.20,.10,.20,.20,.35)
dims={'Medium':[231.6,232.9,80],'Lid':[231.6,231.6,12],
      'Divider':[222.6,69.6,1.8],'Label':[60,20,1.2]}
parts={}
for k,size in dims.items():
    a=parts[k]=tr.load('stl/'+k+'.stl')
    assert a.is_volume and a.is_watertight and a.body_count==1
    np.testing.assert_allclose(a.extents,size,atol=.0001)
    print(k,a.extents.round(3),round(a.volume*.00124,3),'g')

def span(k,z,outer):
    contours=parts[k].section([0,0,1],[0,0,z]).discrete
    return (max if outer else min)([np.ptp(p[:,:2],axis=0) for p in contours],key=lambda a:a[0])
for base,seat,top,c in [('Medium',77,'Lid',.1),('Medium',77,'Medium',.2),('Lid',9,'Medium',.2)]:
    for z in (.3,.9,1.5,2.1,2.7):
        socket=span(base,seat+z,False)
        plug=span(top,z,True)
        np.testing.assert_allclose(socket,228+2*max(0,z-2.4),atol=.0001)
        np.testing.assert_allclose(plug,228-2*(c+max(0,.6-z)),atol=.0001)
    print(top,'on',base,'gap per side',c)

file='Ornament80_V4.3mf'
project=tr.load(file)
with ZipFile(file) as f:
    assert f.testzip() is None
    config=ET.fromstring(f.read('Metadata/model_settings.config'))
    model=ET.fromstring(f.read('3D/3dmodel.model'))
poses={e.get('objectid'):np.fromstring(e.get('transform'),sep=' ') for e in model.findall('.//{*}item')}
plan=[['Medium'],['Lid'],['Divider']*3,['Divider']*3,['Label']]
assert len(config.findall('plate'))==5 and len(poses)==len(project.graph.nodes_geometry)==9
for i,(plate,expected) in enumerate(zip(config.findall('plate'),plan)):
    names=[]
    bounds=[]
    for item in plate.findall('model_instance'):
        j=item.find("metadata[@key='object_id']").get('value')
        obj=config.find(f"object[@id='{j}']")
        k=obj.find("metadata[@key='name']").get('value')
        names.append(k)
        a=project.geometry[obj.find('part').get('id')]
        assert a.is_volume and np.array_equal(a.triangles,parts[k].triangles)
        assert np.array_equal(poses[j][:9],np.eye(3).flatten())
        b=a.bounds+poses[j][9:]-[307.2*(i%3),-307.2*(i//3),0]
        assert np.min(b)>=-1e-5 and np.max(b)<=256 and abs(b[0,2])<1e-5
        bounds.append(b)
    assert names==expected
    for a,b in combinations(bounds,2):
        assert np.any(a[1,:2]<b[0,:2]) or np.any(b[1,:2]<a[0,:2])
    print('Plate',i+1,names)
print('PLA total',round(project.volume*.00124,2),'g')
