"""Render only the actual reduced V6 samples."""
from v6 import *
import tempfile,subprocess
from pathlib import Path
def pose(m):
 return m.rotate((90,0,0))
def scenes():
 # Local Y is vertical in the test assembly. Shift exploded parts along insertion axes.
 for name,a,gap in [('Closed',0,0),('Open',65,0),('Exploded',0,1)]:
  items=[(edge('Base'),'297E72'),(edge('Lid').translate((0,gap*9,0)),'88C3A8'),
         (moving(2,a).translate((0,0,18*gap)),'E98332')]
  for y in (-pivot,catch+gap*9):
   items.extend([(pin(2).translate((0,y,(40 if y<0 else 24)*gap)),'343E55'),
                 (key(2).translate((-39*gap,y,0)),'EEBF50')])
  yield name,[(pose(m),c) for m,c in items],(-9 if gap else 0,-gap*13,2 if gap else 0),(.64,-1,.42) if gap else (.29,-1,.24),116 if gap else 55
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as td:
  jobs=[]
  for name,items,target,direction,span in scenes():
   job=[]
   for i,(m,color) in enumerate(items):
    q=m.simplify(.0001).to_mesh()
    path=str(Path(td)/(name+str(i)+'.stl'))
    tr.Trimesh(q.vert_properties[:,:3],q.tri_verts).export(path)
    job.append((path,color))
   jobs.append((name,job,target,direction,span))
  path=str(Path(td)/'jobs.json')
  Path(path).write_text(json.dumps(jobs))
  subprocess.run(['blender','-b','-t','2','--factory-startup','-P','render.py','--',path],check=True)
