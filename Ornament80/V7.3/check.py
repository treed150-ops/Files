from test73 import *
from itertools import combinations
def eq(a,b):np.testing.assert_allclose(a,b,atol=.0001)
def clear(a,b):assert abs((a^b).volume())<.0001
with ZipFile(name+'.3mf') as f:
 assert not f.testzip()
 cfg=json.loads(f.read('Metadata/project_settings.config'))
 assert (cfg['layer_height'],cfg['nozzle_diameter'],cfg['filament_type'])==('0.16',['0.4'],['PLA'])
scene=tr.load(name+'.3mf')
items=scene.dump()
assert len(items)==6
for a in items:
 assert a.is_volume and a.body_count==1 and a.bounds.min()>-.0001 and a.bounds.max()<256
 eq(a.bounds[0,2],0)
for a,b in combinations(items,2):assert np.any(abs(a.bounds.mean(0)-b.bounds.mean(0))>(a.extents+b.extents)/2+10)
print('P2S PLA 0.4 / 0.16. Six separated closed solids, clearance for 5 mm brims.',scene.bounds)
rail=hinge()
keepers=[keeper(),keeper(True)]
for x,(s,t) in zip((80,128,176),cases.items()):
 a=tr.load(f'stl/{s}_{t:+.2f}.stl')
 assert a.is_watertight and a.is_volume and a.body_count==1 and min(a.area_faces)>0
 for y,m in [(135,a),(108,center(tag(f'{s} {t:+.2f}')))]:
  match=min(items,key=lambda g:np.linalg.norm(g.bounds.mean(0)[:2]-[x,y]))
  eq(match.bounds.mean(0)[:2],[x,y]);eq(match.volume,m.volume)
  eq(match.triangles,m.triangles+[x,y,0])
 obj=variant(t)
 a.apply_transform(tr.transformations.rotation_matrix(np.radians(78),[0,1,0]))
 a.apply_translation(np.array(obj.bounding_box()[:3])-a.bounds[0])
 eq(a.extents[0],38)
 for pos in [-15.3,15.3]:
  pts=max(a.section([1,0,0],[pos,0,0]).discrete,key=lambda q:q[:,2].max())[:,1:]
  def span(d):
   v=[u[1]+(w[1]-u[1])*(-d-u[0])/(w[0]-u[0]) for u,w in zip(pts,pts[1:]) if min(u[0],w[0])<=-d<max(u[0],w[0])]
   return abs(np.diff(sorted(v,key=lambda z:abs(z-Z))[:2])[0])
  eq(span(P),5.04);eq(span(4.40),4.35)
  print('%s clip X %+.1f mm   throat %.3f   bore %.3f   ideal symmetric spread %.3f per jaw'%(s,pos,span(4.4),span(P),(4.66-4.35)/2))
 for diff in (obj-stock,stock-obj):
  assert abs((diff-block(12.01,3,3.5,0,-6.75,-8.55)).volume())<.0001
 pts=np.vstack(a.section([1,0,0],[0,0,0]).discrete)
 near=pts[(pts[:,2]<-5)&(pts[:,2]>-9)&(pts[:,1]>-5.251)]
 eq(near[:,1].max(),-5.25);eq(near[:,2].max(),-5.08-t)
 for c in keepers:
  clear(obj,c)
  assert (obj.translate((0,0,.34))^c).volume()>0
 for i in range(0,91,2):
  q=flip(obj,i)
  clear(q,rail);clear(q,(obj+rail+keepers[0]).translate((0,0,-27)))
  for c in keepers:
   if i>=12 or i==0:clear(q,c)
   if i==4:assert (q^c).volume()>0
 print(s,'lip nose Z',round(near[:,2].max(),3),'mm. Inward projection 2.85. No solid changes beyond lip. Clear at rest, captured at 0.34 mm lift, snap at 4°, free by 12°. Hinge and shallow neighbor clear through 90° sampled every 2°.')
from shapely.geometry import Polygon
from shapely.affinity import rotate,translate
from test73 import lip
def section(m):
 return max([Polygon([(-y,z) for y,z in pts[:,1:]]) for pts in mesh(m).section([1,0,0],[0,0,0]).discrete],key=lambda a:a.area)
c=section(keeper())
u=Polygon([(8.3,-5.82),(6.5,-5.82),(5.77,-5.08),(5.25,-5.08),(5.25,-5.72),(7.85,-7.75),(8.35,-7.75)])
def measure(q):
 def lift(g):
  low,high=-.7,1.3
  for _ in range(16):
   v=(low+high)/2
   if translate(g,0,v).intersects(c):high=v
   else:low=v
  return (low+high)/2
 hit=[i/10 for i in range(141) if rotate(q,i/10,(P,Z)).intersects(c)]
 print('vertical clearance %.3f mm, rigid snap contact %s, peak downward relief %.3f mm'%(lift(q),f'{hit[0]}–{hit[-1]}°' if hit else 'none',max([-lift(rotate(q,i,(P,Z))) for i in hit]+[0])))
print('Nominal center section, 0.1° increments. Relief means vertical translation needed to avoid overlap at that angle. No force prediction.')
print('V7.2',end=' ');measure(u)
for s,t in cases.items():
 print(s,'simple shift',end=' ');measure(translate(u,0,-t))
 print(s,'test geometry',end=' ');measure(Polygon(lip(t)))
print('Physical retention, wobble, release, durability and offsets on actual hardware unknown.')
