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
d=185-116*sqrt(2)
P=[(17,17),(185,d),(d,185)]
def xy(a,r=209):return (r*cos(radians(a)),r*sin(radians(a)))
arc=[xy(a) for a in np.linspace(12,78,100)]
outline=Polygon([(4,4),(185,0),*arc,(0,185)]).union(disk(185,d,20)).union(disk(d,185,20)).union(disk(4,4,4)).union(box(4,0,185,4)).union(box(0,4,4,185)).convex_hull
# One-piece perimeter. Round the rear corner more generously than the deck.
outer=outline.buffer(-11,24).buffer(10.4,24)
band=outer.difference(outer.buffer(-5))
assert len(band.interiors)==1
for x,y in P[1:]:
 # Crescent on the inside of the return, 0.55 radial clearance
 a=atan2(y,x)
 guide=disk(x,y,15.5).difference(disk(x,y,10.55))
 guide=guide.intersection(Polygon([(x,y)]+[(x+22*cos(t),y+22*sin(t)) for t in np.linspace(a-.56,a+.56,40)]))
 band=band.union(guide)
assert band.geom_type=='Polygon' and len(band.interiors)==1
print('rail bounds',band.bounds,'post gaps',[round(band.distance(Point(p))-10,3) for p in P])
assert all(band.distance(Point(p))>10.45 for p in P)
stands=[(48,4.5,-90),(155,4.5,-90),(4.5,48,180),(4.5,155,180)]+[(*xy(a,204.5),a) for a in (28,62)]
holes=[(x,y) for x in range(36,180,24) for y in range(36,180,24) if hypot(x,y)<184 and abs(x-y)>10 and abs(x+y-180)>8]
scene=[]
def add(group,o,col='ink',bev=.7):
 a=mesh(o);scene.append([group,a.vertices.tolist(),a.faces.tolist(),col,bev])
if __name__=='__main__':

 for i,z in enumerate([25,255,485]):
  g='s'+str(i);r='r'+str(i)
  p=outline
  for x,y in P:p=p.difference(key(x,y,.25))
  for x,y in holes:p=p.difference(disk(x,y,2))
  ribs=outline.buffer(-4).difference(outline.buffer(-8))
  for a,b in [((28,28),(140,140)),((12,168),(168,12))]:ribs=ribs.union(LineString([a,b]).buffer(2))
  for x,y in P:ribs=ribs.difference(disk(x,y,13))
  guard=extr(band,9,z+41)
  for x,y,a in stands:
   p=p.difference(disk(x,y,2.75))
   ribs=ribs.difference(disk(x,y,8.5))
   guard+=extr(disk(x,y,2.9),42,z)
   guard+=m.Manifold.cylinder(3,4.25,2.9,48).translate((x,y,z+2))
   guard+=extr(disk(x,y,4.25),2,z)
   guard+=extr(disk(x,y,2.5),5.25,z-5.25)+extr(disk(x,y,1.75),2.35,z-7.6)+extr(disk(x,y,2.5),1.5,z-9.1)
   clip=box(-7,-4,3.8,4).buffer(-1).buffer(1).difference(disk(0,0,1.95).union(box(0,-1.65,5,1.65)))
   add('u'+str(i),extr(clip,2,z-7.4).rotate((0,0,a)).translate((x,y,0)),'graph',.18)
  assert guard.decompose().__len__()==1
  add(g,extr(p,5,z-5)+extr(ribs,6,z-11))
  add(r,guard,bev=.35)
  for j,(x,y) in enumerate(P):
   def body(rad,h,b):return extr(disk(x,y,rad),h,b)
   b=z-25 if i==0 else z-230
   o=body(10,z-5-b,b)+extr(key(x,y),20,z-5)-pin(x,y,z+8)
   if not i:o+=body(12,5,0)
   else:o-=extr(key(x,y,.25),17,b-1)+pin(x,y,b+8)
   add('p'+str(i),o)
   if i==2:add('cap',body(10,19,z)-extr(key(x,y,.25),17,z-1)-pin(x,y,z+8))
   add('k'+str(i),pin(x,y,z+8,2).translate((0,-6,0)).trim_by_plane((0,1,0),y-11),'graph',.25)
 json.dump(scene,open('/tmp/revB.json','w'))
