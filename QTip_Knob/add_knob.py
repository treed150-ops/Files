"""Run with the original wood_lid_for_q_tip_holder.3mf as argument.
Requires trimesh, numpy, lxml manifold3d and pymeshfix.
"""
import numpy as np, trimesh as t, manifold3d as d, sys
p=[[0,0],[9,0],[9,1],[8.8,1.3],[8.4,1.5],[7,1.8],[6.4,2.1],[5.9,2.6],[5.6,3.2],[5.5,4],[5.5,5.5],[5.6,6.2],[5.9,7],[6.5,7.9],[9.4,11],[9.85,11.8],[10,12.6],[9.95,13.3],[9.7,14],[9.2,14.7],[8.5,15.2],[7.5,15.6],[6,16],[4,16.3],[2,16.45],[0,16.5]]
k=t.creation.revolve(p,sections=144)
k.export('Knob.stl')
m=t.load(sys.argv[1]).to_geometry()
m.apply_translation([-m.bounds[:,0].mean(),-m.bounds[:,1].mean(),-m.bounds[0,2]])
k.apply_translation([0,0,7.5])
def solid(x):
 s=d.Manifold(d.Mesh64(np.asarray(x.vertices),np.asarray(x.faces,dtype=np.uint64)))
 assert s.status()==d.Error.NoError
 return s
s=solid(m)+solid(k)
parts=sorted(s.decompose(),key=lambda a:-a.volume())
print(len(parts),[(x.volume(),x.genus()) for x in parts[:5]])
b=parts[0].simplify(0.005).to_mesh64()
out=t.Trimesh(b.vert_properties[:,:3],b.tri_verts,process=False)
print(out.is_volume,out.bounds,out.euler_number)
assert out.is_volume
out.export('Lid_with_knob.3mf')
import trimesh as t, pymeshfix
path='Lid_with_knob.3mf'
m=t.load(path).to_geometry()
v,f=pymeshfix.clean_from_arrays(m.vertices,m.faces.astype('int32'))
m=t.Trimesh(v,f)
print(m.is_volume,m.volume,m.bounds,m.euler_number)
m.export(path)
assert t.load(path).to_geometry().is_volume
