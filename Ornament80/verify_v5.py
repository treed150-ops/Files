"""Independent mesh and plate checks, plus assembled hardware clearance."""
from locks import *
from zipfile import ZipFile
from itertools import combinations
import xml.etree.ElementTree as ET
from shapely.affinity import translate
check()
meshes={p.stem:tr.load(p) for p in Path('stl').glob('*.stl')}
for n,a in meshes.items():
 assert a.is_volume and a.body_count==1 and a.is_watertight and min(a.area_faces)>0,n
 assert max(a.extents)<256 and abs(a.bounds[0,2])<.001
 print(n,a.extents.round(3),round(a.volume*.001,3),'cm3')
for name,counts in [('Approval',[15]),('Ornament80',[1,1,3,3,1]),('Retrofit',[5]),('Locks',[6])]:
 file=name+'_V5.3mf'
 s=tr.load(file)
 with ZipFile(file) as f:
  assert f.testzip() is None
  cfg=ET.fromstring(f.read('Metadata/model_settings.config'))
  root=ET.fromstring(f.read('3D/3dmodel.model'))
  settings=json.loads(f.read('Metadata/project_settings.config'))
  assert settings['nozzle_diameter']==['0.6'] and settings['layer_height']=='0.3'
 poses={e.get('objectid'):np.fromstring(e.get('transform'),sep=' ') for e in root.findall('.//{*}item')}
 assert len(poses)==len(s.graph.nodes_geometry)==sum(counts)
 for i,(plate,count) in enumerate(zip(cfg.findall('plate'),counts,strict=True)):
  bounds=[]
  for item in plate.findall('model_instance'):
   j=item.find("metadata[@key='object_id']").get('value')
   obj=cfg.find(f"object[@id='{j}']")
   k=obj.find("metadata[@key='name']").get('value')
   a=s.geometry[obj.find('part').get('id')]
   assert a.is_volume and np.array_equal(a.triangles,meshes[k].triangles)
   assert np.array_equal(poses[j][:9],np.eye(3).flatten())
   b=a.bounds+poses[j][9:]-[307.2*(i%3),-307.2*(i//3),0]
   assert np.min(b)>=-1e-5 and np.max(b)<=256 and abs(b[0,2])<1e-5
   bounds.append(b)
  assert len(bounds)==count
  for a,b in combinations(bounds,2):
   assert np.any(a[1,:2]<b[0,:2]) or np.any(b[1,:2]<a[0,:2])
 print(name,'plate counts',counts,'volume',round(s.volume*.001,2),'cm3')

def span(k,z,outer):
 lines=meshes[k].section([0,0,1],[0,0,z]).discrete
 return (max if outer else min)([np.ptp(p[:,:2],axis=0) for p in lines],key=lambda a:a[0])
for low,h,high,c,w in [('Body_V5',80,'Body_V5',fit,W),('Body_V5',80,'Lid_V5',lidfit,W),('Lid_V5',lidH,'Body_V5',fit,W),('TestBase',24,'TestBox',fit,64),('TestBase',24,'TestLid',lidfit,64),('TestLid',lidH,'TestBox',fit,64)]:
 for z in (.3,1.5,2.7):
  np.testing.assert_allclose(span(low,h-eng+z,False),w+2*max(0,z-2.4),atol=.0001)
  np.testing.assert_allclose(span(high,z,True),w-2*(c+max(0,.6-z)),atol=.0001)
 print(high,'on',low,'gap',c)
# Swept arc of both opposed levers. Compare six transitions, including the test stack.
for w,h,lower,upper in [(W,H,vbody,vbody),(W,H,vbody,vlid),(W,H,retro,vlid),
 (64,24,mounted(shell(64,24,fit),64,24,bottom=False),mounted(shell(64,24,fit),64,24,top=False)),
 (64,24,mounted(shell(64,24,fit),64,24,bottom=False),mounted(shell(64,lidH,lidfit),64,lidH,True))]:
 mate=upper.translate((0,0,h-eng))
 assert (lower^mate).volume()<.0001
 for angle in [0,23,throw]:
  both=pair(moving(angle),w,h-eng-pivot)
  assert (both^(lower+mate)).volume()<.0001
# Insertion travel at open position. Profile includes the grip and stop.
open_cam=rotate(outline,throw,origin=(0,0))
assert open_cam.distance(LineString([(0,pitch),(0,pitch+150)]))>pinR
assert (27-pivot-7.2)-(catch+4)>.7
assert min(40.8,32)>max(abs(v) for v in outline.bounds)
print('PASS. Intentional spring deflection at crest requires physical confirmation.')
