"""Ornament 80 • millimetres. Run from this directory."""
import numpy as np, trimesh as tr, manifold3d as md
from pathlib import Path
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
M=md.Manifold
W,H,R=228.,80.,5.
wall,floor,rib=2.4,2.4,1.8
eng,fit,lead=3.,.20,.60
lidfit=.20  # V2 reference only, awaiting V3 tests
lid_trials=(.05,.10,.15)
blade,mount,cross,end=1.8,.20,.20,.30
card,tagfit=1.2,.35
inside=W-2*wall
D=round((H-eng-floor-5)/.6)*.6
stations=[inside*f for f in (-.25,-1/6,0,1/6,.25)]
def block(w,d,h,x=0,y=0,z=0):
 return M.cube((w,d,h)).translate((x-w/2,y-d/2,z))
def union(parts):return M.batch_boolean(parts,md.OpType.Add)
def ramp(w,y,z,p): # flared shelf, front faces -Y
 return M.batch_hull([block(w,.4,.1,0,y+.2,z-p-.1),block(w,p+.4,.1,0,y+.2-p/2,z)])
def skin(w,*levels):
 pts=[]
 for z,o in levels:
  for j in range(4):
   for a in np.linspace(j*np.pi/2,(j+1)*np.pi/2,13):
    pts.append([(1 if j in [0,3] else -1)*(w/2-R)+(R+o)*np.cos(a),
                (1 if j<2 else -1)*(w/2-R)+(R+o)*np.sin(a),z])
 return M.hull_points(np.array(pts))
def shell(w,h,c,base=True):
 s=h-eng
 outer=union([skin(w,(0,-c-lead),(lead,-c)),skin(w,(lead,-c),(eng,-c)),
  skin(w,(eng,-c),(eng+c,0)),skin(w,(eng+c,0),(s-rib,0)),
  skin(w,(s-rib,0),(s,rib)),skin(w,(s,rib),(h,rib))])
 return outer-union([skin(w,(floor if base else -1,-wall),(s,-wall)),
  skin(w,(s,0),(h-lead,0)),skin(w,(h-lead,0),(h,lead),(h+1,lead))])
def rails(x,y,z):
 gap=blade+2*mount
 return union([block(1.2,2.6,9,x+i*(gap+1.2)/2,y+1.2,z) for i in [-1,1]])
def holder(y,z,clearance=tagfit):
 a=30+clearance
 p=card+2*clearance+1.2
 bits=[ramp(2*a+2.4,y,z-1.2,p),block(2*a+2.4,p+.2,1.2,0,y+.1-p/2,z-1.2)]
 for i in [-1,1]:
  bits.extend([block(1.2,p+.2,18,i*(a+.6),y+.1-p/2,z),
               block(3.6,1.2,18,i*(a-.6),y-p+.6,z)])
 return union(bits)
def box():
 bits=[shell(W,H,fit),holder(-W/2,H/2-10)]
 for j in range(4):
  side=[rails(x,-W/2+wall,floor) for x in stations]
  for x in [-96,-69,-42,42,69,96]:
   side.extend([ramp(rib,-W/2,6,rib).translate((x,0,0)),
     block(rib,rib+.2,H-eng-6,x,-W/2-rib/2+.1,6)])
  bits.append(union(side).rotate((0,0,90*j)))
 return union(bits)
def lid(w=W,c=lidfit):
 # supported peripheral ring and two pinch handles inside the bearing line
 m=shell(w,12,c)
 if w>100:
  for i in [-1,1]:
   m+=block(46,3,6,0,i*84,floor)
   for x in range(-20,21,4):
    m+=block(1.2,4.2,6,x,i*84,floor)
  for x in [-42,42]:
   m+=block(1.8,inside+.4,3,x,0,floor)
   m+=block(inside+.4,1.8,3,0,x,floor)
 return m
def strip(l,h,xs):
 m=block(l,h,blade)
 for x in xs:m-=block(blade+2*cross,h/2+1.3,blade+2,x,h/4+.35,-1)
 return m
def mark(m,t,z,x=0,y=0,cut=False):
 p=TextPath((0,0),t,size=5.4,prop=FontProperties(family='DejaVu Sans',weight='bold'))
 a=md.CrossSection(p.to_polygons(),md.FillRule.EvenOdd)
 u,v,b,d=a.bounds()
 stamp=a.extrude(.7).translate((x-(u+b)/2,y-(v+d)/2,z-(.6 if cut else .1)))
 return m-stamp if cut else m+stamp
parts={}
def add(name,m):
 assert len(m.decompose())==1,name
 mesh=m.simplify(0.0001).to_mesh()
 obj=tr.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts)
 obj.update_faces(obj.nondegenerate_faces(height=1e-6))
 obj.remove_unreferenced_vertices()
 obj.apply_translation(-obj.bounds.mean(axis=0))
 obj.apply_translation([0,0,obj.extents[2]/2])
 path='stl/'+name+'.stl'
 obj.export(path)
 a=tr.load(path)
 print(name,a.extents.round(3),a.is_volume,flush=True)
 assert a.is_volume and a.body_count==1 and max(a.extents)<256 and a.bounds[0,2]>=-1e-5,name
 parts[name]=a
Path('stl').mkdir(exist_ok=True)
body=box()
cover=lid()
div=strip(inside-2*end,D,stations)
assert (body ^ cover.translate((0,0,H-eng))).volume()<1e-5
assert (body ^ body.translate((0,0,H-eng))).volume()<1e-5
grid=[]
for x in stations:
 grid.extend([div.rotate((90,0,0)).translate((0,x+blade/2,floor+D/2)),
 div.rotate((-90,0,90)).translate((x+blade/2,0,floor+D/2))])
assert (body ^ union(grid)).volume()<1e-5
assert abs(union(grid).volume()-len(grid)*div.volume())<.001
# Check both lid interfaces and the production label at its stop.
assert (cover ^ body.translate((0,0,12-eng))).volume()<1e-5
assert (body ^ block(60,card,20,0,-W/2-card/2-tagfit,H/2-10)).volume()<1e-5

def build_medium():
 # Explicit rebuild only. The archived V2 test uses its original value.
 add('Medium',body)
 add('Lid',cover)
 add('Divider',div)
 add('Label',block(60,20,card))
 tests=[]
 t='L0.20'
 socket=mark(shell(36,12,fit),t,floor)
 plug=mark(lid(36,.20),t,floor)
 assert (socket ^ plug.translate((0,0,12-eng))).volume()<1e-5
 for k,m,x in [('socket',socket,103),('plug',plug,153)]:
  n=t+'_'+k
  add(n,m)
  tests.append((n,x,170))
 for x,c in zip([50,128,206],[.30,.35,.40]):
  t=f'T{c:.2f}'
  track=block(68,wall,28,0,wall/2)+holder(0,6,c)+mark(block(68,15,1.8,0,9),t,1.8,0,9)
  gauge=mark(block(60,20,card),t,card,0,0,True)
  assert (track ^ gauge.rotate((90,0,0)).translate((0,-c,16))).volume()<1e-5
  add(t+'_track',track)
  add(t+'_label',gauge)
  tests.extend([(t+'_track',x,123),(t+'_label',x,90)])
 plates=[('V2 lid and label',tests),('Medium',[('Medium',128,128)]),('Universal lid',[('Lid',128,128)]),('Dividers A',[('Divider',128,y) for y in [52,128,204]]),('Dividers B',[('Divider',128,y) for y in [52,128,204]]),('Label',[('Label',128,128)])]
 from export import projects
 projects(parts,plates)

def build_v3():
 from export import projects
 tests=[]
 for x,c in zip((74,128,182),lid_trials,strict=True):
  code=f'L{c:.2f}'
  socket=mark(mark(shell(36,12,fit),code,floor,0,4),'BODY',floor,0,-4)
  plug=mark(mark(lid(36,c),code,floor,0,4),'LID',floor,0,-4)
  assert (socket ^ plug.translate((0,0,12-eng))).volume()<1e-5
  for role,m,y in [('BODY',socket,103),('LID',plug,153)]:
   name=code+'_'+role
   add(name,m)
   tests.append((name,x,y))
 projects(parts,[('V3 lid fit',tests)],'Coupons_V3')

if __name__=='__main__':
 build_v3()
