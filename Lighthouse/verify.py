from zipfile import ZipFile
import xml.etree.ElementTree as ET
from pathlib import Path
import json
import numpy as np
from trimesh import load_mesh
for path in sorted(Path('.').glob('*.3mf')):
 with ZipFile(path) as z:
  assert z.testzip() is None
  cfg=ET.fromstring(z.read('Metadata/model_settings.config'))
  settings=json.loads(z.read('Metadata/project_settings.config'))
  colors=settings['filament_colour']
  obj={}
  for ob in cfg.findall('object'):
   ids=[int(part.find("metadata[@key='extruder']").get('value')) for part in ob.findall('part')]
   obj[ob.get('id')]=set(ids)
  print(path,len(obj))
  for p in cfg.findall('plate'):
   used=set()
   for item in p.findall('model_instance'):
    used.update(obj[item.find("metadata[@key='object_id']").get('value')])
   assert len(used)<=4
   print('  ',p.find("metadata[@key='plater_name']").get('value'),[colors[i-1] for i in sorted(used)])
  assert len(cfg.findall('plate'))==(3 if path.name.startswith('Christmas') else 1)
for path in sorted(Path('.').rglob('*.stl')):
 t=load_mesh(path)
 assert t.is_volume and t.is_watertight and t.is_winding_consistent
 if path.parent.name!='Colors':
  print(path,t.body_count,'solids',np.round(t.extents,4))
  assert t.body_count==(2 if 'Coupon' in path.name else 1)
print('Passed',len(list(Path('.').rglob('*.stl'))),'STLs')
