"""Reduced screw-free trials. X along face, Y up, Z out from nominal wall."""
from design import *
from export import projects
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
from math import sin,cos,radians
import json
pivot,catch=6.,9.
pitch=pivot+catch
radius=3.
bore=3.1
lever_bore=3.15
width=26.
depth=7.8
thickness=3.
shoulder=depth+3.6
key_z=3.6
travel=65
def cyl(r,h,z=0):
 return M.cylinder(h,r,circular_segments=96).translate((0,0,z))
def flat(poly,h):
 return M.extrude(md.CrossSection([np.array(poly.exterior.coords)[:-1]],md.FillRule.EvenOdd),h)
def dots(n,x,y,z):
 return union([cyl(.72,1,z-.6).translate((x,y+(i-(n-1)/2)*2.2,0)) for i in range(n)])
def window():
 return block(40,3,2.4,0,0,key_z-1.2)
def pin(n):
 # Head down on the bed. The engraved bar indicates the key axis.
 r=[2.9,3.0][n-1]
 m=cyl(r,shoulder-.3,.3)+cyl(5.1,1.8,shoulder)
 return m-window()-block(7.2,1.2,1,0,-2,shoulder+1.2)-dots(n,0,1.35,shoulder+1.8)
def key(n):
 # One solid crossbar carries the axial force. The outer arm only retains the key.
 lip=[.5,.8][n-1]
 right=width/2+.3
 arm=Polygon([(-15,4.3),(right,4.3),(right,4-lip),(right+.9,4-lip),
              (right+2.4,4.3),(right+4,4.3),(right+4,5.5),(-15,5.5)])
 body=block(30,2.4,1.8,-.2)+block(4.2,8.5,1.8,-15.4,1.25)+flat(arm,1.8)
 return (body-dots(n,-15.5,0,1.8)).translate((0,0,key_z-.9))
def pad(back=.15):
 # Independent flat adhesive back for the V4 bay. Test edges fuse this to their walls.
 m=block(width,9.4,depth-back,0,-.7,back)+block(width,10.8,2.4,0,0,depth-2.4)
 return m-cyl(bore,10,-1)-window()
def edge(kind):
 # Trim exact mid-face sections of the V4 stacking profiles to 26 mm.
 # Clipping leaves a 10 mm partial floor on each male edge.
 bottom=kind=='Base'
 h=20
 w=48
 shell_part=shell(w,h,lidfit if kind=='Lid' else fit)
 start=0
 end=h if bottom else 14
 band=block(width,16,end-start,0,-w/2+5,start)
 m=(shell_part^band).translate((0,w/2,-(h-eng) if bottom else 0)).rotate((-90,0,0))
 m+=pad(-.18).translate((0,-pivot if bottom else catch,0))
 # Small identification recesses on the inner top wall of the two male sections.
 if not bottom:
  n=1 if kind=='Box' else 2
  for i in range(n):
   m-=cyl(.8,.9,-wall-.2).translate(((i-(n-1)/2)*3,11,0))
 return m
def xy(r,a):
 return r*sin(radians(a)),r*cos(radians(a))
def profile(n):
 # Longer return through the left side. Independent stop finger below the spring.
 # Blend the root and keep a 1.8 mm constant-section working arm.
 crest=[.41,.50][n-1]
 arc=[]
 for a in range(-41,47):
  r=np.interp(a,[-41,-20,0,7,27,34,46],[18.5,18.3,18.12,18.08,pitch+radius-crest,17.94,18.25])
  arc.append(xy(r+.9,a))
 handle=xy(15,104)
 stem=LineString([(-2,1),(-7,7),(-12.6,14.3)]).buffer(2.05)
 stop=LineString([(-3,2),(-5,9),(-4.6,14.7)]).buffer(1.5)
 return unary_union([stem,stop,Point(-12.6,14.3).buffer(2.25),
                     LineString(arc).buffer(.9),Point(0,0).buffer(5.3),
                     LineString([(0,0),handle]).buffer(2.5),Point(handle).buffer(3.6)])
def lever(n):
 return flat(profile(n),thickness)-cyl(lever_bore,5,-1)-dots(n,*xy(15,104),thickness)
def moving(n,a):
 return lever(n).rotate((0,0,a)).translate((0,-pivot,depth+.3))
files={'PETG':'Pin_Test_PETG_V6','PLA':'Latch_Test_PLA_V6'}
def build():
 pet=[];pla=[]
 for n in (1,2):
  pn=['Pin58','Pin60'][n-1];kn=['KeyLight','KeyFirm'][n-1];ln=['LeverLight','LeverFirm'][n-1]
  add(pn,pin(n).rotate((180,0,0)))
  add(kn,key(n))
  add(ln,lever(n))
  y=110+32*(n-1)
  pet.extend([(pn,78,y),(pn,95,y),(kn,127,y),(kn,171,y)])
  pla.append((ln,103+50*(n-1),105))
 for i,k in enumerate(['Base','Box','Lid']):
  add(k,edge(k).rotate((0,90,0)))
  pla.append((k,88+40*i,152))
 for mat,items in [('PLA',pla),('PETG',pet)]:
  projects(parts,[(mat+' V6 only',items)],files[mat],mat+'.json')
  print(mat,round(sum(parts[k].volume for k,x,y in items)*(.00124 if mat=='PLA' else .00127),3),'grams')
if __name__=='__main__':build()
