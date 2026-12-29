from design71 import *
def clear(a,b):
 v=(a^b).volume()
 assert abs(v)<.0001,v
def check(n,m):
 a=mesh(m)
 assert a.is_volume and a.body_count==1 and a.extents.max()<256
 print(n,a.extents.round(2),round(a.volume*.00124,2),'g solid equivalent',flush=True)
boxes={h:mounted(plain(h),h) for h in sizes}
bases={h:base(h) for h in sizes}
for h in sizes:
 check('Bottom '+str(h),bases[h])
 assert abs((bases[h]-boxes[h]).volume())<.0001
 assert abs((boxes[h]-bases[h]-pair(rail(True))).volume())<.0001
check('Smooth',cap)
u=locking_lid()
for m in (cap,u):
 for a in (0,6,12,45,78,90):clear(m,pair(flip(p,a)))
for m in (cap-u,u-cap): clear(m,block(260,260,3.19)-skin(W,(2.4,-wall),(4,-wall)))
print('Underside and peripheral mating region through Z 3.19 unchanged. Two opposing paddles clear both lids at 0,6,12,45,78,90 degrees.',flush=True)
for h in sizes:
 for b in [bases[h],boxes[h]]:
  for m in [*boxes.values(),u,cap]:clear(b,m.translate((0,0,h-eng)))
  for angle in (0,12,45,78,90):clear(b,pair(flip(p,angle),h-eng))
 print(h,'both receivers clear 3 stackable bodies and both lids. Catch sweep clear at 0,12,45,78,90 degrees.',flush=True)
from zipfile import ZipFile
def eq(a,b):np.testing.assert_allclose(a,b,atol=.0001)
assert (fit,lidfit,mount,cross,tagfit)==(.20,.10,.20,.20,.35)
models={'Finishing_Lid':cap.rotate((180,0,0)),'Universal_Lid':u,'Smooth_S':p.rotate((45,0,0))}
for h in sizes:
 models['Stackable_'+str(h)]=boxes[h]
 models['Bottom_'+str(h)]=bases[h]
for k,nom in models.items():
 load(k)
 a=parts[k]
 assert a.is_watertight and min(a.area_faces)>0
 orig=mesh(nom)
 eq(a.extents,orig.extents)
 np.testing.assert_allclose(a.volume,orig.volume,rtol=.00001)
 if k=='Finishing_Lid':
  z=a.triangles[:,:,2]
  area=a.area_faces[np.max(z,axis=1)<.00001].sum()
  assert area>51950
  print('Flat exterior at bed, planar area',round(area,2),'mm²')
 if k.startswith('Stackable') or k in ('Universal_Lid','Smooth_S'):
  src=Path('../V7/V7.1/Latch_V7.1.stl') if k=='Smooth_S' else Path('../V7/Production/stl/'+k.replace('Stackable_','Body')+'.stl')
  assert src.read_bytes()==Path('stl/'+k+'.stl').read_bytes()
print('Single watertight volumes. V7 stackables, universal lid and smooth V7.1 latch byte identical.')
for angle in range(91):
 q=flip(p,angle)
 clear(q,hinge())
 clear(q,(p+hinge()+keeper()).translate((0,0,-27)))
 for c in (keeper(),keeper(True)):
  eq((q^c).volume(),(flip(latch(),angle)^c).volume())
  if angle==0 or angle>=12:clear(q,c)
for c in (keeper(),keeper(True)):
 assert (p.translate((0,0,.35))^c).volume()>0
print('Articulation 0–90° by 1°. Adjacent 27 mm joint clear, contact volumes match Standard through both snap transitions. Locked lip capture confirmed.')
files=sorted(Path('plates').glob('*/*.3mf'))
assert len(files)==20
for f in files:
 k=f.stem[4:] if f.stem.startswith('PLA_') else 'Smooth_S'
 with ZipFile(f) as z:
  assert z.testzip()==None
  cfg=json.loads(z.read('Metadata/project_settings.config'))
  assert float(cfg['nozzle_diameter'][0])==int(f.parent.name)/10
 a=tr.load(f).to_geometry()
 pieces=sorted(a.split(only_watertight=False),key=lambda t:-t.volume)
 n=int(f.stem[-2]) if k=='Smooth_S' else 1
 feet=2 if k.startswith('Stackable') or k=='Universal_Lid' else 0
 assert len(pieces)==n+feet and all(t.is_volume for t in pieces)
 for t in pieces[:n]:
  eq(t.extents,parts[k].extents)
  eq(t.volume,parts[k].volume)
  eq(t.bounds[0,2],0)
 for pad in pieces[n:]:
  eq(pad.extents,[8,43,2*float(cfg['layer_height'])])
  eq(pad.bounds[0,2],0)
  assert pad.intersection(pieces[0]).volume==0
 margin=min(a.bounds[0,:2].min(),256-a.bounds[1,:2].max())
 assert margin>5 and a.bounds[1,2]<256
 print(f,'model margin %.2f mm, disposable pads %d'%(margin,feet),flush=True)
print('Geometry checks only. Bambu Studio toolpaths, adhesion, flex force and durability require separate verification.')
