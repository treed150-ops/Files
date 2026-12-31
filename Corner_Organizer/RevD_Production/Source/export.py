from model import *
from pathlib import Path
import itertools
D=json.load(open('/tmp/production.json'))
pinTest=mesh(m.Manifold.cylinder(28,2.1,2.1,8).rotate((0,0,22.5)).rotate((0,90,0)))
wall=disk(17,17,14).union(box(8,0,70,6)).union(box(9,3,25,18)).difference(disk(17,17,10.4))
anchor=extr(wall,18,330)
for x in (40,61):anchor-=pin(x,3,339,2.6)
parts={}; assembly=[]
def center(a):
 a=a.copy();a.apply_translation(-a.bounds.mean(axis=0));return a
def save(n,a):
 a=center(a);a.apply_translation([0,0,a.extents[2]/2])
 a.export('STL/'+n+'.stl')
 b=tm.load('STL/'+n+'.stl')
 print(n,b.extents.round(4),round(b.volume*.00127,2),b.is_volume,b.area_faces.min())
 assert b.is_volume and len(b.split(only_watertight=False))==1 and b.area_faces.min()>0
 parts[n]=b
def rot(a,d,axis=(1,0,0)):return a.copy().apply_transform(tm.transformations.rotation_matrix(radians(d),axis))
for g,v,f,*_ in D:
 a=tm.Trimesh(v,f,process=False)
 n=dict(s='Deck',r='Upper',l='Lower',u='Clip',p='Foot' if g=='p0' else 'Post',c='Cap',k='Pin')[g[0]]
 if n=='Pin':
  if n not in parts:save('OptionalRound21',rot(a,90))
  a=rot(center(pinTest),90,(0,0,1)).apply_translation(a.bounds.mean(0)+[0,.5,0])
 if n not in parts:
  b=rot(a,180) if n in ['Deck','Upper','Lower','Cap'] else pinTest if n=='Pin' else rot(a,90,(0,0,1)) if n=='Clip' else a
  save(n,b)
 assembly.append((n,a))
assert len(assembly)==48
save('WallCollar',mesh(anchor))
assembly.append(('WallCollar',mesh(anchor)))
items=[]
for n,a in assembly:
 assert a.is_volume,n
 o=m.Manifold(m.Mesh(np.array(a.vertices,np.float32),np.array(a.faces,np.uint32)))
 assert o.status()==m.Error.NoError and len(o.decompose())==1,n
 for nn,b,q in items:
  if (np.minimum(a.bounds[1],b.bounds[1])>np.maximum(a.bounds[0],b.bounds[0])).all():
   assert (o^q).volume()<.001,(n,nn,(o^q).volume())
 items.append((n,a,o))
ref=tm.util.concatenate([a for n,a in assembly])
print('assembly',ref.bounds,ref.is_volume,'span',np.ptp(ref.vertices[:,:2]@[1,-1])/sqrt(2))
combined=m.Manifold.batch_boolean([o for _,_,o in items],m.OpType.Add)
mesh(combined).export("Reference/Assembled.stl")
assert tm.load("Reference/Assembled.stl").is_volume
# Probe circular and square openings at the actual assembly coordinates
def bore(n,z,x,y,d):
 a=next(a for k,a in assembly if k==n)
 cuts=a.section([0,0,1],[x,y,z]).discrete
 ring=min(cuts,key=lambda r:abs(np.ptp(r[:,0])-d)+np.linalg.norm((r.max(0)+r.min(0))[:2]/2-[x,y]))
 assert np.max(abs((ring.max(0)+ring.min(0))[:2]/2-[x,y]))<.001
 assert np.max(abs(np.ptp(ring[:,:2],axis=0)-d))<.001,(n,d)
for x,y,t in stands:
 bore('Deck',22,x,y,5.5);bore('Lower',32,x,y,5.5);bore('Upper',32,x,y,5)
 print('seat',round(x,4),round(y,4),'aligned')
for x,y in P:bore('Deck',22,x,y,12.3)
for n,z in [('Post',27),('Cap',387),('Foot',23)]:bore(n,z,17,17,12 if n=='Foot' else 12.3)
print('49 solids passed, no pair overlap above 0.001 mm3')
