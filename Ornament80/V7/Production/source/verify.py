"""Digital verification of production meshes, plates and coordination."""
from production import *
from itertools import combinations
from zipfile import ZipFile
from xml.etree import ElementTree as ET

def clear(a,b,tol=.0001):
 v=(a^b).volume()
 assert abs(v)<tol,v
def eq(a,b): np.testing.assert_allclose(a,b,atol=.00015)
def recover(t,original,angle=0):
 a=t.copy()
 a.apply_transform(tr.transformations.rotation_matrix(np.radians(-angle),[1,0,0]))
 a.apply_translation(np.array(original.bounding_box())[:3]-a.bounds[0])
 return a
def solid(a):
 g=M(md.Mesh(np.ascontiguousarray(a.vertices,dtype=np.float32),np.ascontiguousarray(a.faces,dtype=np.uint32)))
 assert g.status()==md.Error.NoError
 return g
def section(m,z):
 return [np.ptp(p[:,:2],axis=0) for p in m.section([0,0,1],[0,0,z]).discrete]
def seat(m,h,clearance):
 for z in [.3,1.5,2.7]:
  # Only mating contours have spans over 200 in this band.
  plug=max(section(m,z),key=lambda d:d[0])
  socket=min([x for x in section(m,h-eng+z) if x[0]>200],key=lambda x:x[0])
  eq(plug,W-2*(clearance+max(0,.6-z)))
  eq(socket,W+2*max(0,z-2.4))
 print('Seat at',h,'mm, plug clearance',clearance,'socket 228, lead-in 0.6')
assert (fit,lidfit,mount,cross,tagfit)==(.20,.10,.20,.20,.35)
assert hashlib.sha256(Path('stl/Paddle_S.stl').read_bytes()).hexdigest()=='3170a9933543182a21023ef66501e472941b177dc8f1ea1bce4a54c37bb4cade'
for f in sorted(Path('stl').glob('*.stl')): load(f.stem)
p=solid(recover(parts['Paddle_S'],latch(),45))
print('S STL byte identity confirmed. No remeshing of printed paddle.')
assert len(parts)==12
for name,(profile,plan) in layouts().items():
 file='plates/'+name+'.3mf'
 scene=tr.load(file)
 with ZipFile(file) as z:
  assert z.testzip() is None
  cfg=ET.fromstring(z.read('Metadata/model_settings.config'))
  root=ET.fromstring(z.read('3D/3dmodel.model'))
  d=json.loads(z.read('Metadata/project_settings.config'))
  assert d==json.load(open('source/'+profile+'.json'))
 poses={e.get('objectid'):np.fromstring(e.get('transform'),sep=' ') for e in root.findall('.//{*}item')}
 assert len(poses)==len(scene.graph.nodes_geometry)==sum(len(items) for title,items in plan)
 cols=int(np.ceil(np.sqrt(len(plan))))
 for i,(plate,(title,items)) in enumerate(zip(cfg.findall('plate'),plan,strict=True)):
  bounds=[]
  for it,(k,x,y) in zip(plate.findall('model_instance'),items,strict=True):
   j=it.find("metadata[@key='object_id']").get('value')
   obj=cfg.find(f"object[@id='{j}']")
   assert obj.find("metadata[@key='name']").get('value')==k
   a=scene.geometry[obj.find('part').get('id')]
   assert a.is_volume and np.array_equal(a.triangles,parts[k].triangles)
   eq(poses[j][:9],np.eye(3).flatten())
   shift=poses[j][9:]-[307.2*(i%cols),-307.2*(i//cols),0]
   eq(shift,[x,y,0])
   b=a.bounds+shift;eq(b[0,2],0)
   assert b.max()<=256 and b.min()>=-.0001
   bounds.append(b)
  for a,b in combinations(bounds,2):
   assert np.any(a[1,:2]+3<b[0,:2]) or np.any(b[1,:2]+3<a[0,:2])
  margin=min(min(b[0,:2].min(),256-b[1,:2].max()) for b in bounds)
  assert margin>5
  print(file,i+1,title,'minimum model edge margin %.2f mm'%margin)
base=plain(80)
jigpart=jig_wall()
kit=hinge()+keeper().translate((0,0,77))
clear(base,pair(jigpart));clear(base,pair(kit))
for d in range(0,12):clear(jigpart.translate((0,-d,0)),kit)
print('Jig clears V4 ribs, flare and both pads during outward removal.')
retro=base+pair(kit)
boxes={h:mounted(plain(h),h) for h in sizes}
lidpart=locking_lid()
for h,m in boxes.items():
 seat(parts['Body'+str(h)],h,fit)
 bars=grid(h)
 total=union(bars)
 assert abs(total.volume()-sum(a.volume() for a in bars))<.005
 clear(total,m);clear(label_at(h),m)
 eq(parts['Divider'+str(h)].extents,[222.6,height(h),1.8])
 print(h,'divider height',height(h),'freeboard',round(h-eng-floor-height(h),2),'mm. All stations and installed card clear.')
for i in range(26): clear(label_at(30).translate((0,0,i)),boxes[30])
seat(parts['Universal_Lid'],12,lidfit)
for h,lower in [*boxes.items(),(80,retro)]:
 for upper in [*boxes.values(),retro,lidpart]:
  clear(lower+label_at(h),upper.translate((0,0,h-eng)))
  clear(union(grid(h)),upper.translate((0,0,h-eng)))
 print(h,'stack checks passed for 30, 80, 120, retrofit and lid above')
for m in [*boxes.values(),retro]:
 clear(lidpart,m.rotate((0,0,90)).translate((0,0,9)))
print('Above-lid quarter-turn passed.')
# Measure actual hinge spans in the archived S and integral mounts.
for h,m in [*boxes.items(),(12,lidpart)]:
 key='Universal_Lid' if h==12 else 'Body'+str(h)
 a=recover(parts[key],m)
 for x in [-15.3,15.3]:
  loops=a.section([0,1,0],[0,x,0]).discrete
  shaft=max(loops,key=lambda path:max(path[:,0]))
  eq(np.ptp(shaft[:,[0,2]],axis=0),[4.66,4.66])
print('Both axle ends on measured side are 4.66 mm on all four modules.')
# Isolate the closest consecutive connections and simulate rotation around local X.
neighbor=(p+hinge()+keeper()).translate((0,0,-27))
finger=M.sphere(8,64).translate((0,-16.9,-17.95))
tip=block(9,10,2,0,-12,-14.4)
clear(p,finger);clear(p,tip)
assert (p^finger.translate((0,.05,0))).volume()>0
for off in range(18):
 clear(finger.translate((0,-off,0)),neighbor)
 clear(tip.translate((0,-off,0)),neighbor)
env=[]
for a in range(0,91,2):
 g=flip(p,a);env.append(g.bounding_box())
 clear(g,hinge());clear(g,neighbor)
 if a==0 or a>=12:
  clear(g,keeper());clear(g,keeper(True))
 for probe in (finger,tip):
  clear(flip(probe,a),neighbor+hinge()+keeper())
gap=27+min(t[2] for t in env)-max(t[5] for t in env)
assert gap>2.5
print('Shallow: 0 to 90 degrees at 2 degree increments. Independent paddle Z clearance %.3f mm.'%gap)
print('16 mm spherical fingertip and 9 x 2 mm reach probe clear lower closed hardware during approach and swing.')
assert (finger^flip(p,78).translate((0,0,-27))).volume()>0
print('Lower paddle open at 78 degrees blocks finger path. Release upper first, or close lower before accessing upper.')
for a in (0,12,30,60,78,90):
 for z in (0,27):
  pos=flip(p,a)
  if z==0:clear(pair(pos),boxes[30])
  else:clear(pair(pos,z),boxes[30]+label_at(30))
 clear(pair(flip(p,a),36,ends),boxes[30]+label_at(30))
 clear(pair(flip(p,a)),lidpart)
 if a!=0:clear(pair(flip(p,a),9,ends),lidpart)
clear(pair(p,9,ends),lidpart)
print('Shallow labels and perpendicular lid joints clear. Intentional elastic lip passage from prior coupon tests retained.')
print('Digital checks only. No fatigue, adhesion or strength qualification.')
# Check the actual printed reference mesh if the archive accompanies the checkout.
archive=Path('../../archive/Ornament80_V4.zip')
if archive.exists():
 import io
 with ZipFile(archive) as f:
  old=tr.load(io.BytesIO(f.read('Ornament80/stl/Medium.stl')),file_type='stl')
  for name,out in [('Divider','Divider80'),('Label','Label')]:
   assert f.read('Ornament80/stl/'+name+'.stl')==Path('stl/'+out+'.stl').read_bytes()
 eq(old.extents,parts['Body80'].extents*[0,1,1]+[231.6,0,0])
 oldsolid=solid(recover(old,base))
 clear(oldsolid,pair(jigpart));clear(oldsolid,pair(kit))
 clear(oldsolid,lidpart.translate((0,0,77)),.005)
 print('Archived V4 mesh clears jig, pads and lid. Original divider and label STLs match byte for byte.')
for angle in (60,78,90):
 lower_open=flip(p,angle).translate((0,0,-27))
 for a in range(0,91,2):clear(flip(tip,a),lower_open)
print('The thin reach probe also clears an adjacent latch opened to 60, 78 or 90 degrees.')
for a in [0,6,12,78,90]:
 for m in [*boxes.values(),lidpart,retro]:clear(pair(flip(p,a)),m)
 if not (0<a<12):
  for h,m in [*boxes.items(),(80,retro)]:clear(pair(flip(p,a),h-eng),m)
print('Opposed S paddle check at each actual module station passed outside the designed snap transient.')

# Check the exported lid independently of the lid generator.
cap_mesh=parts['Universal_Lid']
assert cap_mesh.is_watertight and cap_mesh.is_volume
eq(cap_mesh.extents,[244.86,242.9,12])
cap_solid=solid(cap_mesh)
for sign in (-1,1):
 clear(cap_solid,block(46,4.2,6,0,sign*84,floor+.001))
 for rib_check in (block(1.8,inside,3,42*sign,0,floor),
                   block(inside,1.8,3,0,42*sign,floor)):
  assert (rib_check-cap_solid).volume()<.001
assert abs(cap_mesh.volume-152817.95334)<.01
print('Watertight lid, four full ribs, both handle and ridge regions empty above the 2.4 mm deck.')
print('Lid volume %.2f mm³, unsliced PLA %.2f g.'%(cap_mesh.volume,cap_mesh.volume*.00124))
