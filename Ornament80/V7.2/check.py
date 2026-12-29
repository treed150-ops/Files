from test72 import *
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
ref=[[(flip(p,i)^k).volume() for k in keepers] for i in range(0,91,2)]
for x,(s,t) in zip((80,128,176),cases.items()):
 a=tr.load(f'stl/{s}_{t:.2f}.stl')
 assert a.is_watertight and a.is_volume and a.body_count==1 and min(a.area_faces)>0
 for y,m in [(135,a),(108,center(tag(f'{s} {t:.2f}')))]:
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
  eq(span(P),5.04);eq(span(4.40),t)
  print('%s clip X %+.1f mm   throat %.3f   bore %.3f   ideal symmetric spread %.3f per jaw'%(s,pos,span(4.4),span(P),(4.66-t)/2))
 for diff in (obj-p,p-obj):
  assert abs((diff-block(40,8,10,0,-5,1.5)).volume())<.0001
 clear(obj.translate((0,-5,0)),rail)
 assert (obj.translate((0,-1.65,0))^rail).volume()>0
 for k in keepers:assert (obj.translate((0,0,.35))^k).volume()>0
 for i in range(0,91,2):
  q=flip(obj,i)
  clear(q,rail);clear(q,(obj+rail+keepers[0]).translate((0,0,-27)))
  eq([(q^k).volume() for k in keepers],ref[i//2])
 print(s,'watertight, width 38. Retention interference present. Rail and adjacent joint clear 0–90° every 2°. Both catch contacts match V7.1.')
print('No physical testing. Rigid contact is a geometry check only. PLA stress, force, retention and cycle life remain unverified.')
