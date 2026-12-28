from shapely.geometry import Point,Polygon,box,LineString
import numpy as np, trimesh as tm, manifold3d as m,json
from math import *
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
def extr(p,h,z=0):
 return m.CrossSection.even_odd([np.array(r.coords)[:-1] for q in getattr(p,'geoms',[p]) for r in [q.exterior,*q.interiors]]).extrude(h).translate((0,0,z))
def key(x,y,c=0):
 return box(x-6-c,y-6-c,x+6+c,y+6+c).buffer(-1.5).buffer(1.5,1)
def disk(x,y,r):return Point(x,y).buffer(r,24)
def pin(x,y,z,r=2.3):return m.Manifold.cylinder(32,r,r,32).rotate((90,0,0)).translate((x,y+16,z))
def mesh(o):
 a=o.to_mesh()
 return tm.Trimesh(a.vert_properties[:,:3],a.tri_verts)
def coupon():
 s=extr(box(0,0,116,35).buffer(-3).buffer(3),2.4)
 for i in range(5):
  x=12+23*i;c=.15+.05*i
  s+=extr(box(x-10,12,x+10,32).buffer(-3).buffer(3),18.4)
  s-=extr(key(x,22,c),21,-1)
  s-=pin(x,22,10.4)
  t=TextPath((0,0),f'{c:.2f}',size=6.6,prop=FontProperties(weight='bold'))
  s+=m.CrossSection.even_odd(t.to_polygons()).extrude(.72).translate((x-t.get_extents().width/2-.35,4,2.4))
 s+=extr(disk(12,-16,10),4)+extr(key(12,-16),19)-pin(12,-16,12)
 # flat bottom gauge bar
 s+=m.Manifold.cylinder(28,2.1,2.1,8).rotate((0,0,22.5)).rotate((0,90,0)).translate((32,-16,2.1*cos(pi/8)))
 a=mesh(s);a.export('Fit.stl');a=tm.load('Fit.stl')
 print(a.extents,a.volume,a.is_volume,len(a.split()),a.is_watertight)
 if not a.is_volume:raise ValueError()
d=185-116*sqrt(2)
P=[(17,17),(185,d),(d,185)]
def xy(a,r=209):return (r*cos(radians(a)),r*sin(radians(a)))
arc=[xy(a) for a in np.linspace(12,78,100)]
outline=Polygon([(4,4),(185,0),*arc,(0,185)]).union(disk(185,d,20)).union(disk(d,185,20)).union(disk(4,4,4)).union(box(4,0,185,4)).union(box(0,4,4,185)).convex_hull
rail=LineString([xy(a,204) for a in np.linspace(12,78,100)])
holes=[(x,y) for x in range(36,180,24) for y in range(36,180,24) if hypot(x,y)<184 and abs(x-y)>10 and abs(x+y-180)>8]
scene=[]
def add(group,o,col='ink',bev=.7):
 a=mesh(o);scene.append([group,a.vertices.tolist(),a.faces.tolist(),col,bev])
if __name__=='__main__':
 coupon()
 for i,z in enumerate([25,255,485]):
  g='s'+str(i);r='r'+str(i)
  p=outline
  for x,y in P:p=p.difference(key(x,y,.25))
  for x,y in holes:p=p.difference(disk(x,y,2))
  ribs=outline.buffer(-4).difference(outline.buffer(-8))
  for a,b in [((28,28),(140,140)),((12,168),(168,12))]:ribs=ribs.union(LineString([a,b]).buffer(2))
  for x,y in P:ribs=ribs.difference(disk(x,y,13))
  add(g,extr(p,5,z-5)+extr(ribs,6,z-11))
  add(r,extr(rail.buffer(3),9,z+41),bev=1.2)
  for a in [12,36,54,78]:
   x,y=xy(a,204);add(r,extr(disk(x,y,3.6),43,z)+extr(disk(x,y,4.8),6,z))
  for j,(x,y) in enumerate(P):
   def body(rad,h,b):return extr(disk(x,y,rad),h,b)
   b=z-25 if i==0 else z-230
   o=body(10,z-5-b,b)+extr(key(x,y),20,z-5)-pin(x,y,z+8)
   if not i:o+=body(12,5,0)
   else:o-=extr(key(x,y,.25),17,b-1)+pin(x,y,b+8)
   add('p'+str(i),o)
   if i==2:add('cap',body(10,19,z)-extr(key(x,y,.25),17,z-1)-pin(x,y,z+8))
   add('k'+str(i),pin(x,y,z+8,2).translate((0,-6,0)).trim_by_plane((0,1,0),y-11),'graph',.25)
  for j,(x,y,w,h) in enumerate([(49,51,23,154),(48,116,26,88),(117,46,24,123),(104,111,21,69)]):
   h+=i*9
   add('b',body(w,h*.77,z),['sage','ivory','amber','milk'][(i+j)%4],4)
   add('b',body(w*.62,h*.23,z+h*.77),'gold' if j%2 else 'milk',1)
   add('b',body(w+.2,h*.25,z+h*.23),'paper',.1)
 json.dump(scene,open('/tmp/m.json','w'))
