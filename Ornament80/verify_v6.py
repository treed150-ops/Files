"""Saved-file checks and rigid kinematics. No component generation."""
from v6 import *
from itertools import combinations
from zipfile import ZipFile
from xml.etree import ElementTree as ET
def clear(a,b):
 assert (a^b).volume()<1e-6
def collides(a,b):
 assert (a^b).volume()>1e-4
def close(a,b):
 np.testing.assert_allclose(a,b,atol=.0001)
def saved(name):
 m=tr.load('stl/'+name+'.stl')
 assert m.is_volume and m.is_watertight and m.body_count==1 and min(m.area_faces)>0
 return m
assert (fit,lidfit,mount,cross,tagfit)==(.20,.10,.20,.20,.35)
for mat,count in [('PETG',8),('PLA',5)]:
 f=files[mat]+'.3mf'
 s=tr.load(f)
 with ZipFile(f) as z:
  assert z.testzip() is None
  cfg=ET.fromstring(z.read('Metadata/model_settings.config'))
  model=ET.fromstring(z.read('3D/3dmodel.model'))
  settings=json.loads(z.read('Metadata/project_settings.config'))
  assert settings['filament_type']==[mat] and settings['nozzle_diameter']==['0.6']
  assert settings['layer_height']=='0.3' and settings['enable_support']=='0'
 assert len(cfg.findall('plate'))==1 and len(s.graph.nodes_geometry)==count
 poses={el.get('objectid'):np.fromstring(el.get('transform'),sep=' ') for el in model.findall('.//{*}item')}
 bounds=[]
 for item in cfg.findall('plate/model_instance'):
  j=item.find("metadata[@key='object_id']").get('value')
  obj=cfg.find(f"object[@id='{j}']")
  name=obj.find("metadata[@key='name']").get('value')
  a=s.geometry[obj.find('part').get('id')]
  assert np.array_equal(a.triangles,saved(name).triangles)
  close(poses[j][:9],np.eye(3).flatten())
  b=a.bounds+poses[j][-3:]
  assert b.min()>=-1e-5 and b.max()<=256
  close(b[0,2],0)
  bounds.append(b)
  print(name,a.extents.round(3),'mm')
 assert len(bounds)==count
 for a,b in combinations(bounds,2):
  assert np.any(a[1,:2]<b[0,:2]) or np.any(b[1,:2]<a[0,:2])
 print(mat,round(s.volume*(.00124 if mat=='PLA' else .00127),3),'g')
def spans(name,axis,value):
 v=np.eye(3)[axis]
 return [np.delete(np.ptp(p,axis=0),axis) for p in saved(name).section(v,value*v).discrete]
for i in (1,2):
 pn=['Pin58','Pin60'][i-1]
 diam=5.6+.2*i
 close(spans(pn,2,4)[0],[diam]*2)
 close(spans(pn,2,1)[0],[10.2]*2)
 for j in (1,2):
  k=key(j)
  clear(pin(i),k)
  clear(k,pad())
  # Axial movement hits crossbar even with 0.3 slot float each way.
  collides(pin(i).translate((0,0,.7)),k.translate((0,0,.3)))
  collides(k.translate((0,0,.4)),pad())
  # Unflexed tooth and outside shoulder block both slide directions.
  collides(k.translate((-1,0,0)),pad())
  collides(k.translate((1,0,0)),pad())
  # Even a downward pin shift to the wall leaves lever room.
  clear(pin(i).translate((0,0,-.3)),lever(j).translate((0,0,depth+.15)))
  clear(pin(i),lever(j).translate((0,0,depth+.3)))
  collides(pin(i),lever(j).translate((0,0,depth+1)))
 print(pn,'cross retention, retaining head and key stops verified')
 ln=['LeverLight','LeverFirm'][i-1]
 assert any(np.allclose(x,[6.3]*2,atol=.0001) for x in spans(ln,2,1.2))
# In print coordinates the outer face is X min. Probe at the solid front cheek.
for k in ['Base','Box','Lid']:
 # Transform the saved triangles back to local coordinates to check cut surfaces.
 m=saved(k)
 m.apply_transform(tr.transformations.rotation_matrix(-np.pi/2,[0,1,0]))
 b=np.array(edge(k).bounding_box())
 m.apply_translation(b[:3]-m.bounds[0])
 paths=m.section([0,0,1],[0,0,6.4]).discrete
 assert any(np.allclose(np.ptp(p[:,:2],axis=0),[6.2,6.2],atol=.0001) for p in paths)
 # Inspect a straight run away from the bore. Sample the shared insertion zone.
 pts=m.section([1,0,0],[10,0,0]).discrete
 for y in (.3,1.5,2.7):
  hits=[]
  for pts2 in pts:
   for p,q in zip(pts2,pts2[1:]):
    if min(p[1],q[1])<=y<max(p[1],q[1]):
     hits.append(p[2]+(q[2]-p[2])*(y-p[1])/(q[1]-p[1]))
  if k=='Base': close(min(hits),max(0,y-2.4))
  else:close(max(hits),-(fit if k=='Box' else lidfit)-max(0,.6-y))
 print(k,'socket diameter and seating profile verified')
for top in ['Box','Lid']:
 clear(edge('Base'),edge(top))
 for i in [1,2]:
  for angle in (0,27,travel):
   clear(moving(i,angle),edge('Base')+edge(top))
  for height in [-pivot,catch]:
   clear((key(i)+pin(i)).translate((0,height,0)),edge('Base')+edge(top))
# Clear worst-case local V4 wall, adhesive footprint and neighboring hardware.
for height in [-pivot,catch]:
 clear(pad().translate((0,height,0)),edge('Base')-pad(-.18).translate((0,-pivot,0)))
assert 27-pitch>5.5+5.4+.8
assert width/2<42-rib/2 and key_z-.9>rib
sweeps=[]
for n in (1,2):
 p=profile(n)
 assert len(p.interiors)==0
 sweep=[rotate(p,a,origin=(0,0)) for a in np.arange(0,travel+.1,.5)]
 gap=np.array([s.distance(Point(0,pitch))-radius for s in sweep])
 assert 0<gap[0]<.2 and 26<=np.argmin(gap)/2<=28
 assert rotate(p,-2,origin=(0,0)).distance(Point(0,pitch))<2.9
 assert sweep[-1].distance(LineString([(0,pitch),(0,60)]))>radius+.5
 assert all(m.distance(Point(0,pitch-27))>radius for m in sweep)
 sweeps.extend(sweep)
 print('Lever',n,'closed gap, crest travel, angle, open gap',gap[0],-gap.min(),gap.argmin()/2,gap[-1])
 for r in (2.9,3.):
  takeup=(lever_bore-r)+2*(bore-r)
  if r==3.: assert -gap.min()-takeup>.045
  print('Diameter',r*2,'nominal crest minus worst radial take-up',round(-gap.min()-(radius-r)-takeup,3))
env=unary_union(sweeps)
distance=env.distance(translate(env,yoff=27))
assert distance>1.4
print('27 mm hardware spacing, nominal sweep separation',distance)
print('PASS: modeled fits only. Flexure, force, wear and print accuracy require physical tests.')
