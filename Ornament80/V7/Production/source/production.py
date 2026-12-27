"""V7 production geometry. Run scripts from Production. Units mm."""
from approved import *
from export import projects
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import hashlib
sizes=(30,80,120)
sides=(90,270)
ends=(0,180)
bond=.12
def pair(m,z=0,angles=sides):
 return union([m.translate((0,-W/2,z)).rotate((0,0,a)) for a in angles])
def rail(fused):
 return hinge()+rect(37.7,5.3,-.24,6.1,1.5,.62) if fused else hinge()
def catch(fused,cap=False):
 m=keeper(cap)
 if fused:
  m+=rect(35,3.4 if cap else 7,-.24,-3.93 if cap else -5.85,1.1,.62)
 return m
def mounted(m,h,cap=False):
 return m+pair(rail(True))+pair(catch(True,cap),h-eng,ends if cap else sides)
def locking_lid():
 return mounted(lid(),12,True)
def jig():
 # The open saddle clears the V4 rim flare starting at z=75.2.
 m=block(47,75.1,2.4,0,37.55)
 for y in (19,59):
  m+=block(81.6,5.4,2.4,0,y)
 m-=block(38.4,5.9,4,0,6.1,-.5)
 m-=block(36.4,8.3,4,0,71.4,-.5)
 m-=block(36,37,4,0,38.8,-.5)
 for t,y in [('CATCH',62.5),('RAIL',14)]:
  p=TextPath((0,0),t,size=5.7,prop=FontProperties(family='DejaVu Sans',weight='bold'))
  cs=md.CrossSection(p.to_polygons(),md.FillRule.EvenOdd)
  x0,y0,x1,y1=cs.bounds()
  m+=cs.extrude(.7).translate((-(x1+x0)/2,y-(y0+y1)/2,2.3))
 return m
def jig_wall():
 return jig().rotate((90,0,0))
def label_origin(h):
 return (-W/2-2.1,9.6) if h==30 else (-W/2,h/2-10)
def label_at(h):
 y,z=label_origin(h)
 return block(60,card,20,0,y-card/2-tagfit,z)
def pocket(h):
 y,z=label_origin(h)
 if h!=30:return holder(y,z)
 # Raise card channel beyond the 1.8 rim, with a common ramp under it.
 w=60+2*tagfit+2.4
 return holder(y,z)+ramp(w,-W/2,z-1.2,5.2)+block(w,2.1,19.2,0,-W/2-1.05,z-1.2)
def plain(h):
 bits=[shell(W,h,fit),pocket(h)]
 for j in range(4):
  side=[rails(x,-W/2+wall,floor) for x in stations]
  for x in [-96,-69,-42,42,69,96]:
   side.extend([ramp(rib,-W/2,6,rib).translate((x,0,0)),block(rib,rib+.2,h-eng-6,x,-W/2-rib/2+.1,6)])
  bits.append(union(side).rotate((0,0,90*j)))
 return union(bits)
def height(h):
 return round((h-eng-floor-5)/.6)*.6
def divider(h):
 return strip(inside-2*end,height(h),stations)
def grid(h,xs=stations):
 d=divider(h)
 z=floor+height(h)/2
 return [m for x in xs for m in (d.rotate((90,0,0)).translate((0,x+blade/2,z)),
 d.rotate((-90,0,90)).translate((x+blade/2,0,z)))]
parts={}
def save(k,m):
 assert len(m.decompose())==1,k
 q=m.simplify(.0001).to_mesh()
 a=tr.Trimesh(q.vert_properties[:,:3],q.tri_verts)
 a.update_faces(a.nondegenerate_faces(height=.000001));a.remove_unreferenced_vertices()
 a.apply_translation(-a.bounds.mean(axis=0));a.apply_translation([0,0,a.extents[2]/2])
 a.export('stl/'+k+'.stl')
 load(k)
def load(k):
 a=tr.load('stl/'+k+'.stl')
 print(k,a.extents.round(3),a.is_volume,flush=True)
 assert a.is_volume and a.body_count==1 and a.extents.max()<256,k
 parts[k]=a
def single(k):
 return (k,[(k,128,128)])
def layouts():
 def row(k,n,ys):return [(k,128,y) for y in ys[:n]]
 return {
 '01_Retrofit_PLA':('PLA',[('Jig and mounts',[('Jig',92,128)]+[(k,170,y) for k,ys in [('Rail',(96,115)),('Catch',(137,157))] for y in ys])]),
 '02_Universal_Lid_PLA':('Shell',[single('Universal_Lid')]),
 '03_S_Pair_PETG':('PETG',[('One connection',[('Paddle_S',96,128),('Paddle_S',160,128)])]),
 '04_Bodies_PLA':('Shell',[single('Body'+str(h)) for h in (80,30,120)]),
 '05_Dividers_PLA':('Flat',[('30 set',row('Divider30',6,[58,86,114,142,170,198]))]+
 [('80 '+i,row('Divider80',3,[52,128,204])) for i in 'AB']+
 [('120 '+i,row('Divider120',2,[69,187])) for i in 'ABC']+[single('Label')])}
def build():
 assert hashlib.sha256(Path('stl/Paddle_S.stl').read_bytes()).hexdigest()=='3170a9933543182a21023ef66501e472941b177dc8f1ea1bce4a54c37bb4cade'
 load('Paddle_S')
 save('Rail',rail(False).rotate((-90,0,0)))
 save('Catch',catch(False).rotate((-90,0,0)))
 save('Jig',jig())
 save('Universal_Lid',locking_lid())
 for h in sizes:save('Body'+str(h),mounted(plain(h),h))
 load('Label');load('Divider80')
 for h in (30,120):save('Divider'+str(h),divider(h))
 for name,(profile,plan) in layouts().items():
  projects(parts,plan,'plates/'+name,'source/'+profile+'.json')
if __name__=='__main__':build()
