from build import *
from zipfile import ZipFile
from itertools import combinations
def eq(a,b):np.testing.assert_allclose(a,b,atol=.0001)
def clear(a,b):assert abs((a^b).volume())<.0001
old=Path('../Production/stl/Paddle_S.stl')
assert old.read_bytes()==Path('../stl/Paddle_S.stl').read_bytes()
assert hashlib.sha256(old.read_bytes()).hexdigest()=='3170a9933543182a21023ef66501e472941b177dc8f1ea1bce4a54c37bb4cade'
def read(path):
 a=tr.load(path)
 assert a.is_volume and a.is_watertight and a.body_count==1 and min(a.area_faces)>0
 a.apply_transform(tr.transformations.rotation_matrix(-np.pi/4,[1,0,0]))
 a.apply_translation(np.array(p.bounding_box()[:3])-a.bounds[0])
 eq(a.bounds,np.array(p.bounding_box()).reshape(2,3))
 return a
a=read(key+'.stl');b=read(old)
print('Single watertight solid, positive winding and nonzero facets. Installed bounds (mm)',a.bounds.round(5))
print('Volume mm³ original / smooth',round(b.volume,3),round(a.volume,3))
for x in (-15.3,15.3):
 v=max(a.section([1,0,0],[x,0,0]).discrete,key=lambda q:q[:,2].max())[:,1:]
 def span(d):
  values=[u[1]+(w[1]-u[1])*(-d-u[0])/(w[0]-u[0]) for u,w in zip(v,v[1:]) if min(u[0],w[0])<=-d<max(u[0],w[0])]
  lo,hi=sorted(values,key=lambda z:abs(z-Z))[:2]
  return abs(hi-lo)
 eq(span(P),5.04);eq(span(4.54),4.16)
 print('Clip X',x,'bore 5.04, throat 4.16, axle 4.66, radial clearance 0.19 mm')
# Compare against archived STL in assembly coordinates.
def solid(t):return M(md.Mesh(t.vertices.astype('f'),t.faces.astype('uint32')))
new,ref=map(solid,(a,b))
zones=block(21,.6,4.2,0,-10.25,-2.35)+block(14,.4,3,0,-11.75,-12)+block(7,.7,5.5,0,-7.8,-3)
residual=sum(abs(((u-v)-zones).volume()) for u,v in [(new,ref),(ref,new)])
print('Outside detail zones, symmetric difference mm³',round(residual,6))
assert residual<.01
clear(new,block(29,5,1.44,0,-9,-5.06))
print('Central flexure opening clear. Slot ends, locking bar and lip outside edit zones.')
clear(p,hinge());assert (p.translate((0,-1.65,0))^hinge()).volume()>0
original=latch()
for k in [keeper(),keeper(True)]:
 clear(p,k);clear(p.translate((0,0,.1)),k)
 assert (p.translate((0,0,.35))^k).volume()>0
 for angle in range(91):
  q=flip(p,angle)
  clear(q,hinge());clear(q,(p+hinge()+keeper()).translate((0,0,-27)))
  eq((q^k).volume(),(flip(original,angle)^k).volume())
  if angle==0 or angle>=12:clear(q,k)
print('0–90° in 1° steps. Hinge and 27 mm neighboring joint clear. Both catch contact volumes match V7 throughout. Retention and vertical lip capture present.')
for h in sizes:
 m=mounted(plain(h),h)
 for ang in (0,12,45,78,90):
  q=flip(p,ang)
  clear(pair(q),m);clear(pair(q,h-eng),m)
lid_model=locking_lid()
for ang in (0,12,45,78,90):
 q=flip(p,ang)
 clear(pair(q),lid_model);clear(pair(q,9,ends),lid_model)
print('Opposing stations checked on 30/80/120 and universal lid at 0,12,45,78,90°. Retrofit rail and catch use the same tested geometry.')
for n in (2,6):
 f=f'PETG_{n}x_V7.1.3mf'
 scene=tr.load(f)
 with ZipFile(f) as z:
  assert not z.testzip() and json.loads(z.read('Metadata/project_settings.config'))['nozzle_diameter']==['0.4']
 copies=scene.dump()
 assert len(copies)==n
 for m in copies:
  assert m.is_volume and m.bounds[0,2]==0 and m.bounds[1,2]<256
  assert m.bounds[0,:2].min()>4 and m.bounds[1,:2].max()<252
  eq(m.volume,a.volume)
 for u,v in combinations(copies,2):assert np.any(abs(u.bounds.mean(0)-v.bounds.mean(0))>u.extents+8)
 print(f,'passed, occupied bounds',scene.bounds.round(3))
print('CAD checks only. Elastic force, printed fit and fatigue require physical trials.')
