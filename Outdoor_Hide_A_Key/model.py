"""Outdoor spare key case. All dimensions in mm. Both parts in print orientation."""
from manifold3d import Manifold as M
import trimesh
def disk(x,y,z,r,h):
    return M.cylinder(h,r,circular_segments=32).translate((x,y,z))
def box(w,d,z,h,r):
    return M.batch_hull([disk(i*(w/2-r),j*(d/2-r),z,r,h) for i in (-1,1) for j in (-1,1)])
def save(part,name,chi):
    m=part.to_mesh()
    t=trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts)
    assert t.is_volume and t.body_count==1 and t.euler_number==chi
    t.apply_translation(-t.bounds[0])
    t.export(name+'.stl',file_type='stl_ascii')
    assert trimesh.load(name+'.stl').is_volume
    print(name,t.extents,t.volume)
# 7 mm floor, 10 mm clear storage
base=box(118,44,0,17,8)-box(94,34,7,12,4)
# Cap underside has a shallow gasket track. Rim contacts base around track.
cap=box(123.8,49.8,0,8,10.9)-box(118.8,44.8,3,6,8.4)
track=box(102,42,2.3,1,8)-box(96,36,2,2,5)
cap-=track
for i in [-1,1]:
    base-=disk(i*34,0,-1,10.25,6.2)
    base-=disk(i*54,0,10,2.05,8)
    cap-=disk(i*54,0,-1,1.8,6)
save(base,'Base',2)
save(cap,'Cover',-2)
