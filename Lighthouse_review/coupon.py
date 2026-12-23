from shapely.geometry import box,Point
from trimesh.creation import extrude_polygon
from trimesh import load_mesh
side=.20
gap=.12
def solid(p,h):return extrude_polygon(p,h,engine='earcut')
key=box(4,4,17,8).union(Point(17,6).buffer(3)).buffer(1)
socket=solid(box(0,0,23,12),2).difference(solid(key.buffer(side),1).apply_translation([0,0,1.4]),engine='manifold')
insert=solid(key,1.28).apply_translation([23,0,0])
file='Alignment_Fit_Coupon.stl'
(socket+insert).export(file)
mesh=load_mesh(file)
assert mesh.is_volume and len(mesh.split())==2
print(mesh.bounds,mesh.volume)
