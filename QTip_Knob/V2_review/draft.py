import numpy as np,trimesh as t,manifold3d as d
from scipy.spatial import Delaunay
from scipy.interpolate import CubicSpline
from numpy import sin,cos,pi,exp
def solid(m):
 a=d.Manifold(d.Mesh64(np.array(m.vertices),np.array(m.faces,dtype=np.uint64)))
 assert a.status()==d.Error.NoError
 return a
def mesh(a):
 b=a.to_mesh64()
 return t.Trimesh(b.vert_properties[:,:3],b.tri_verts,process=False)
m=t.load('../Lid_with_knob.3mf').to_geometry()
base=solid(m).trim_by_plane((0,0,-1),-4)
H=8.964
pts=[]
def groove(x,y,w):
 u=np.linspace(-1,1,13)[:,None]
 dx,dy=np.gradient(x),np.gradient(y)
 off=u*w/2/np.hypot(dx,dy)
 X=x-dy*off;Y=y+dx*off
 r=np.hypot(X,Y)
 fade=np.clip((39.22-np.hypot(x,y)-.42)/.75,0,1)*np.clip((np.hypot(x,y)-9.5)/.75,0,1)
 Z=H-.24*cos(u*pi/2)**2*fade
 pts.extend(np.stack([X,Y,Z],axis=-1)[r<39.75])
x=np.arange(-40,40,.21)
rows=[]
for i in range(-20,21):
 b=2.09*i+.28*sin(i*1.32)
 y=b+1.13*sin(x*.089+b*.11)+.48*sin(x*.164-b*.26)+.16*sin(x*.056+i*1.56)
 y+=2.12*np.tanh((i-5.5)*3)*exp(-((x-16)/8)**2-((i-5.5)/5)**2)
 rows.append(y)
 groove(x,y,.755+.075*sin(i*2+x*.14))
print('spacing',np.percentile(np.diff(rows,axis=0),[0,10,50,90,100]))
a=np.linspace(0,2*pi,192,endpoint=False)
xx=16+4.6*cos(a)
yy=np.interp(xx,x,(rows[25]+rows[26])/2)+1.22*sin(a)
groove(xx,yy,.70)
a=np.arange(720)*pi/360
rim=np.c_[40.03679657*cos(a),40.040802*sin(a)]
v=np.vstack([np.c_[rim,np.full(len(a),H)],pts])
f=Delaunay(v[:,:2]).simplices
n=len(v);i=np.arange(len(a));j=(i+1)%len(a)
v=np.vstack([v,np.c_[rim,np.full(len(a),3.9)],[0,0,3.9]])
f=np.vstack([f,np.c_[i+n,j+n,j],np.c_[i+n,j,i],np.c_[j+n,i+n,i*0+len(v)-1]])
top=solid(t.Trimesh(v,f,process=False))
lid=(base+top)-d.Manifold.cylinder(4,2.65,2.65,256).translate((0,0,H-3.2))
p=np.array([[8.62,H],[8.4,9.06],[7,9.34],[6.4,9.6],[5.9,10.1],[5.6,10.7],[5.5,11.5],[5.5,13],[5.6,13.7],[5.9,14.5],[6.5,15.4],[9.4,18.5],[9.85,19.3],[10,20.1],[9.95,20.8],[9.7,21.5],[9.2,22.2],[8.5,22.7],[7.5,23.1],[6,23.5],[4,23.8],[2,23.95],[0,24]])
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
q=CubicSpline(s,p,bc_type=((1,[-.85,.53]),(1,[-1,0])))(np.linspace(0,s[-1],225));q[-1]=[0,24]
k=t.creation.revolve(np.vstack([[0,H-3],[2.15,H-3],[2.5,H-2.65],[2.5,H],q]),sections=320)
for name,o in [('lid',mesh(lid)),('knob',k)]:
 print(name,o.is_volume,o.bounds,o.euler_number,o.body_count,flush=True)
 o.export('/tmp/'+name+'.stl')
cut=d.Manifold.cube((100,50,40)).translate((-50,0,0))
ring=(d.Manifold.cylinder(2.04,40,40,360)-d.Manifold.cylinder(3,37.12,37.12,360))
for name,obj in [('body',lid),('pin',solid(k)),('ring',ring)]:
 mesh(obj^cut).export('/tmp/'+name+'.stl')
import pymeshlab as ml
for name in ['lid','knob']:
 ms=ml.MeshSet();ms.load_new_mesh('/tmp/'+name+'.stl')
 ms.compute_selection_by_self_intersections_per_face()
 print(name,ms.current_mesh().selected_face_number(),flush=True)
for name,obj in [('grain',top^d.Manifold.cube((30,30,4)).translate((0,-3,H-2.4))),('socket',lid^d.Manifold.cylinder(6,10,10,192).translate((0,0,H-4.8))),('gauge',solid(k)^d.Manifold.cylinder(4.8,10,10,192).translate((0,0,H-3.1)))]:
 part=mesh(obj)
 assert part.is_volume and part.body_count==1 and part.euler_number==2
 part.export('/tmp/'+name+'.stl')
 ms=ml.MeshSet();ms.load_new_mesh('/tmp/'+name+'.stl');ms.compute_selection_by_self_intersections_per_face()
 print(name,part.extents,ms.current_mesh().selected_face_number())
