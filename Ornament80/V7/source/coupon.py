from core import *
from pathlib import Path
import json,sys,subprocess
# x across, negative y outward, z vertical. Bearing plane z=0
def profile(points,x,w):
 return md.CrossSection([[(-d,z) for d,z in points]],md.FillRule.EvenOdd).extrude(w).rotate((90,0,90)).translate((x-w/2,0,0))
def rect(w,h,d,z,r,t,x=0):
 return M.batch_hull([M.cylinder(t,r,circular_segments=40).rotate((90,0,0)).translate((x+i*(w/2-r),-d,z+j*(h/2-r))) for i in [-1,1] for j in [-1,1]])
def ax(w,r,x,d,z):
 return M.cylinder(w,r,circular_segments=72).rotate((0,90,0)).translate((x-w/2,-d,z))
def bar(w,r,x,d,z):
 return M.batch_hull([M.sphere(r,24).translate((x+i*(w/2-r),-d,z)) for i in [-1,1]])
P=6.1;Z=6.25
def flip(m,a):
 return m.translate((0,P,-Z)).rotate((-a,0,0)).translate((0,-P,Z))
def latch(delta=0.):
 m=rect(38,9.8,8.1,-2.0,2.9,2.4)
 for i in [-1,1]:
  x=15.3*i
  c=ax(7,3.95,x,P,Z)-ax(9,2.52+delta,x,P,Z)
  c-=profile([(0,Z+3.0),(4.45,Z+2.08+delta),(P,Z+2.08+delta),(P,Z-2.08-delta),(4.45,Z-2.08-delta),(0,Z-3)],x,9)
  m+=c+profile([(7.65,4.15),(9.91,6.2),(10.5,2.2),(10.5,0),(7.9,.5)],x,7)
 # transverse flexure, wide radiused release pad
 m-=rect(31,1.5,7,-4.35,.74,5)
 m+=rect(14.4,7.25,8.1,-8.7,2.6,2.4)
 m+=profile([(8.3,-5.82),(6.5,-5.82),(5.77,-5.08),(5.25,-5.08),(5.25,-5.72),(7.85,-7.75),(8.35,-7.75)],0,12)
 m+=rect(13.6,2.8,10.22,-10.55,1.35,1.38)
 for z in [-10.98,-10.08]:
  m+=bar(9,.33,0,11.58,z)
 for z in [-1.7,-.25,1.2]:
  m-=bar(20,.48,0,10.52,z)
 return m
def hinge(lid=False):
 m=rect(38,5.5,.12,6.1,1.6,1.35)
 m+=profile([(1,3.5),(3.2,3.5),(6.4,4.75),(6.4,7.95),(3.2,8.7),(1,8.7)],0,21.8)
 m+=ax(37.7,2.33,0,P,Z)
 for x in [-8,8,0]:
  m+=profile([(1,3.4),(3,3.4),(6,4.1),(6,5.35),(1,5.35)],x,2.4)
 return m
def keeper(lid=False):
 m=rect(36,3.6 if lid else 7.4,.12,-3.93 if lid else -5.85,1.15,1.8)
 m+=profile([(1,-2.35),(4.9,-2.35),(7.45,-4.18),(7.45,-4.99),(6.95,-5.45),(6.55,-5.45),(6.05,-4.91),(1,-4.91)],0,19)
 if not lid:
  for x in [-8.4,8.4]:
   m+=profile([(1.3,-8.85),(5.05,-5.4),(5.05,-4.45),(1.3,-4.45)],x,1.8)
 return m

# Coupon frame: z=0 at perimeter bearing seat, -Y outward.
# Short samples end on a common Y=wall inner datum. No full body is constructed.
from export import projects
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from zipfile import ZipFile
def letters(txt,x,z,d,reverse=False,size=5):
 p=TextPath((0,0),txt,size=size,prop=FontProperties(family='DejaVu Sans',weight='bold'))
 a=md.CrossSection(p.to_polygons(),md.FillRule.EvenOdd)
 u,v,b,h=a.bounds()
 m=a.translate((-(u+b)/2,-(v+h)/2)).extrude(.72).rotate((90,0,0))
 if reverse:m=m.rotate((0,0,180))
 return m.translate((x,-d,z))
variants={'L':.10,'S':0.,'T':-.10}
def paddle(k):
 return latch(variants[k])+letters(k,0,-.22,8.22,True,5.9)
def wall_piece(k):
 base=k=='BASE'
 cap=k=='LID'
 height=12 if cap else H
 y0=-(height-eng) if base else 0
 section=shell(W,height,lidfit if cap else fit).translate((0,W/2,y0))
 # Seating and lead-in surfaces are left unmodified. The thin web replaces glue.
 bottom,top=(-14,3) if base else (0,12 if cap else 17)
 m=section^block(65,wall+3,top-bottom,0,(wall-3)/2,bottom)
 if base:
  m+=rect(35,7.2,-.24,-5.85,1,.65)+keeper()
  m+=letters(k,-25.25,-7,-.12,size=4.35)
 else:
  m+=rect(37.7,5.3,-.24,6.1,1.5,.62)+hinge()
  m+=letters(k,-25.25,5.25,-.12,size=4.55)
 return m
parts={}
def save(n,m,angle):
 m=m.rotate((angle,0,0)).simplify(.00005)
 assert len(m.decompose())==1,n
 q=m.to_mesh()
 t=tr.Trimesh(q.vert_properties[:,:3],q.tri_verts)
 t.update_faces(t.nondegenerate_faces(height=1e-6));t.remove_unreferenced_vertices()
 t.apply_translation(-t.bounds.mean(axis=0))
 t.apply_translation([0,0,t.extents[2]/2])
 f='stl/'+n+'.stl'
 t.export(f)
 a=tr.load(f)
 print(n,a.is_volume,a.body_count,a.extents.round(3),a.volume,flush=True)
 assert a.is_volume and a.body_count==1 and min(a.area_faces)>0,n
 parts[n]=a
plates={'PLA':[('BASE',128,94),('BOX',128,128),('LID',128,162)],
 'PETG':[('Paddle_'+k,x,128) for k,x in zip(variants,[70,128,186])]}
def build():
 Path('stl').mkdir(exist_ok=True)
 for n,x,y in plates['PLA']:save(n,wall_piece(n),-90)
 for k in variants:save('Paddle_'+k,paddle(k),45)
 for mat,items in plates.items():
  projects(parts,[(mat+' V7 tests',items)],'V7_'+mat+'_Test','source/'+mat+'.json')
  print(mat,sum(parts[k].volume for k,x,y in items)*(.00124 if mat=='PLA' else .00127))
if __name__=='__main__':build()
