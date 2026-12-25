"""Run from the V7 directory after generating both plates."""
from coupon import *
from itertools import combinations
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
def check(a,b):
 np.testing.assert_allclose(a,b,atol=.00015)
def clear(a,b):
 assert abs((a^b).volume())<1e-6
def blocked(a,b):
 assert (a^b).volume()>.001
def lines(m,x):
 return m.section([1,0,0],[x,0,0]).discrete
def crossings(m,x,z):
 pts=[]
 for p in lines(m,x):
  for a,b in zip(p,p[1:]):
   if min(a[2],b[2])<=z<max(a[2],b[2]):
    pts.append(a[1]+(b[1]-a[1])*(z-a[2])/(b[2]-a[2]))
 return sorted(pts)
def recover(m,s,angle):
 # Undo only the centering and print rotation. All measurements use the saved STL.
 t=m.copy()
 t.apply_transform(tr.transformations.rotation_matrix(np.radians(-angle),[1,0,0]))
 t.apply_translation(np.array(s.bounding_box())[:3]-t.bounds[0])
 return t
models={}
for mat,items in plates.items():
 f='V7_'+mat+'_Test.3mf'
 scene=tr.load(f)
 with ZipFile(f) as z:
  assert z.testzip() is None
  cfg=ET.fromstring(z.read('Metadata/model_settings.config'))
  model=ET.fromstring(z.read('3D/3dmodel.model'))
  settings=json.loads(z.read('Metadata/project_settings.config'))
  assert settings['filament_type']==[mat] and settings['nozzle_diameter']==['0.6']
  assert settings['layer_height']=='0.3' and settings['line_width']=='0.6'
 assert len(cfg.findall('plate'))==1 and len(scene.graph.nodes_geometry)==3
 poses={el.get('objectid'):np.fromstring(el.get('transform'),sep=' ') for el in model.findall('.//{*}item')}
 bounds=[]
 for item,(name,x,y) in zip(cfg.findall('plate/model_instance'),items,strict=True):
  j=item.find("metadata[@key='object_id']").get('value')
  obj=cfg.find(f"object[@id='{j}']")
  assert name==obj.find("metadata[@key='name']").get('value')
  a=scene.geometry[obj.find('part').get('id')]
  saved=tr.load('stl/'+name+'.stl')
  assert np.array_equal(a.triangles,saved.triangles) and a.is_volume
  assert saved.is_watertight and saved.body_count==1 and min(saved.area_faces)>0
  check(poses[j][:9],np.eye(3).flatten());check(poses[j][-3:],[x,y,0])
  b=a.bounds+poses[j][-3:]
  assert b.min()>=-1e-5 and b.max()<=256
  check(b[0,2],0)
  bounds.append(b)
  models[name]=recover(saved,wall_piece(name),-90) if mat=='PLA' else recover(saved,paddle(name[-1]),45)
  print(name,'single watertight volume, print envelope',a.extents.round(3))
 for a,b in combinations(bounds,2):
  assert np.any(a[1,:2]+8<b[0,:2]) or np.any(b[1,:2]+8<a[0,:2])
 print(mat,round(scene.volume*(.00124 if mat=='PLA' else .00127),3),'g before supports, brim and purge')
base=wall_piece('BASE')
for n,c in [('BOX',fit),('LID',lidfit)]:
 upper=wall_piece(n)
 clear(upper,base)
 for z in (.3,1.5,2.7):
  check(min(crossings(models[n],26,z))-max(crossings(models['BASE'],26,z)),c+max(0,.6-z)+max(0,z-2.4))
 for x in [-15.3,15.3]:
  axle=min(lines(models[n],x),key=lambda p:p[:,1].mean())
  check(np.ptp(axle[:,1:],axis=0),[4.66,4.66])
 print(n,'gap',c,'engagement 3.0, axle diameter 4.66')
rail=hinge()
envelopes=[]
for k,delta in variants.items():
 p=paddle(k)
 a=models['Paddle_'+k]
 check(a.extents[0],38)
 for x in [-15.3,15.3]:
  section=max(lines(a,x),key=lambda v:v[:,2].max())
  v=section[:,1:]
  # Measure throat parallel to Z in the flat entry and bore across its center.
  values=[]
  for u,b in zip(v,v[1:]):
   if min(u[0],b[0])<=-4.54<max(u[0],b[0]):
    values.append(u[1]+(b[1]-u[1])*(-4.54-u[0])/(b[0]-u[0]))
  mouth=sorted(values,key=lambda q:abs(q-Z))[:2]
  check(abs(mouth[1]-mouth[0]),4.16+2*delta)
  check(min(crossings(a,x,Z)[1:]),-P-2.52-delta)
 clear(p,rail)
 blocked(p.translate((0,-1.65,0)),rail)
 clear(p.translate((0,-4,0)),rail)
 clear(p,base)
 clear(p.translate((0,0,.10)),base)
 blocked(p.translate((0,0,.35)),base)
 print(k,'bore',round(5.04+2*delta,2),'throat',round(4.16+2*delta,2),'nominal spread per jaw',round(.25-delta,2))
 for angle in range(0,91,2):
  g=flip(p,angle)
  envelopes.append(g.bounding_box())
  clear(g,rail)
  if angle>=12:clear(g,base)
  if angle in (0,6,78,90):
   for name in ('LID','BOX'):clear(g,wall_piece(name))
 # Straight separation at full opening
 for h in range(0,18,2):clear(flip(p,78).translate((0,0,h)),base)
# Same lip and arms on every paddle. Rigid overlap during passage is intentional.
s=paddle('S')
for angle in range(12):
 g=flip(s,angle)
 drop=0
 while abs((g.translate((0,0,-drop))^keeper()).volume())>.00001:
  drop+=.01
  assert drop<.5
 print('Angle',angle,'deg: equivalent vertical lip relief',round(drop,2),'mm')
gap=27+min(v[2] for v in envelopes)-max(v[5] for v in envelopes)
assert gap>2.5
print('Shallow 27 mm pitch: %.3f mm between swept paddle bounds'%gap)
print('Geometric checks only. Snap force, strain, release, wear and security need physical testing.')
