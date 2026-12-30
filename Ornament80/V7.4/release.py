"""Run from V7.4 with PYTHONPATH=../V7/Production/source."""
from export import projects
from pathlib import Path
from zipfile import ZipFile
import hashlib, itertools, xml.etree.ElementTree as ET
import numpy as np
import trimesh as tr

original=Path('../V7.3/stl/D_+0.25.stl').read_bytes()
digest=hashlib.sha256(original).hexdigest()
assert digest=='39d804eb960efbfe3636dcfc45bac47bb9fa92f39c1e309c34433113c3326ad6'
key='Universal_PLA_Latch_D_V7.4'
stl=Path(key+'.stl')
stl.write_bytes(original)
a=tr.load(stl)
assert stl.read_bytes()==original and a.is_volume and a.is_watertight and a.body_count==1
print('Exact V7.3 D STL, one watertight volume. SHA-256',digest)
print('Print orientation envelope (mm)',a.extents.round(4))
profile='Metadata/project_settings.config'
model='3D/3dmodel.model'
def arrays(m):
 return [[tuple(v.attrib.values()) for v in group] for group in m]
with ZipFile('../V7.3/PLA_Reach_Test_V7.3.3mf') as z:
 settings=z.read(profile)
 xml=ET.fromstring(z.read(model))
 ref=arrays(xml.find('.//{*}object[@id="1"]/{*}mesh'))
assert settings==Path('../V7.2/PLA.json').read_bytes()
print('Original V7.3 settings SHA-256',hashlib.sha256(settings).hexdigest())
for cols,rows in [(2,1),(2,2),(3,2),(4,3)]:
 n=cols*rows
 title=f'PLA_D_{n}x_V7.4'
 plan=[(key,128+48*(x-(cols-1)/2),128+36*(y-(rows-1)/2)) for y in range(rows) for x in range(cols)]
 projects({key:a},[(title,plan)],title,'../V7.2/PLA.json')
 f=title+'.3mf'
 with ZipFile(f) as z:
  assert not z.testzip() and z.read(profile)==settings
  xml=ET.fromstring(z.read(model))
  meshes=xml.findall('.//{*}mesh')
  assert len(meshes)==n and all(arrays(m)==ref for m in meshes)
  cfg=ET.fromstring(z.read('Metadata/model_settings.config'))
  assert len(cfg.findall('plate'))==1 and len(cfg.findall('plate/model_instance'))==n
  assert len(cfg.findall('object'))==n
 scene=tr.load(f)
 parts=scene.dump()
 assert len(parts)==n
 for _,x,y in plan:
  m=min(parts,key=lambda g:np.linalg.norm(g.bounds.mean(0)[:2]-[x,y]))
  assert m.is_volume and m.body_count==1
  np.testing.assert_allclose(m.triangles,a.triangles+[x,y,0],rtol=0,atol=1e-7)
  assert m.bounds[0,2]==0 and m.bounds[1,2]<256
 for u,v in itertools.combinations(parts,2):
  assert np.any(abs(u.bounds.mean(0)-v.bounds.mean(0))>a.extents+10)
 margin=min(scene.bounds[0,:2].min(),256-scene.bounds[1,:2].max())
 assert margin>5
 print(f,n,'exact copies, unchanged profile and orientation, zero tags. XY margin before brim %.2f mm.'%margin)
print('P2S 256 mm cube. Geometry and saved project checks only. Verify generated supports in Preview.')
