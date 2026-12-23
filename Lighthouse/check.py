import json,trimesh as tm,numpy as np
from manifold3d import Manifold, Mesh
D=json.load(open('geometry.json'))
def load(k):
 t=tm.load_mesh('Components/'+k+'.stl')
 assert t.is_volume and t.body_count==1
 obj=Manifold(Mesh(np.float32(t.vertices),np.uint32(t.faces)))
 assert obj.status().name=='NoError'
 return obj.translate([0,0,D[k]['bottom']])
allparts={k:load(k) for k in D}
for k,t in allparts.items():
 print(k,t.bounding_box(),flush=True)
 for n,o in allparts.items():
  if k<n:
   v=(t^o).volume()
   if v>1e-6:print('Overlap',k,n,v,flush=True)
