# Run with Python, manifold3d, numpy and trimesh
from manifold3d import Manifold as M
import trimesh
def disc(x,y,z,r,h):
    return M.cylinder(h,r,circular_segments=48).translate((x,y,z))
def pill(a,b,y,r,z,h):
    return M.batch_hull([disc(x,y,z,r,h) for x in (a,b)])
rail=pill(20,180,20,20,0,9)
for x in (10,190):
    rail-=disc(x,20,-1,2.3,12)
    rail-=disc(x,20,5,4.6,6)
for x in (34,78,122,166):
    rail-=disc(x,24,4.2,10.2,6)
    rail+=pill(x-2,x+2,10,2,8,6)
m=rail.to_mesh()
t=trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts)
assert t.is_volume and t.body_count==1 and t.euler_number==-2
print(t.extents,t.volume)
t.export('Rail.stl',file_type='stl_ascii')
assert trimesh.load('Rail.stl').is_volume
