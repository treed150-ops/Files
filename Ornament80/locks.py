"""Ornament80 V5. Station coordinates X along face, Y up, Z out."""
from design import *
from shapely.geometry import Point,Polygon,LineString,box as rectangle
from shapely.affinity import rotate
from shapely.ops import unary_union
from math import sin,cos,radians
from export import projects
import json
depth=3.45
pivot=6.
catch=9.
pitch=pivot+catch
lidH=21.
padW=36
pilot=1.05
pinR=2.7
play=.20
throw=65
spring=1.8
camT=3.
throat=.55
sides=(90,270)
ends=(0,180)
def cyl(r,h,z=0):
 return M.cylinder(h,r,circular_segments=64).translate((0,0,z))
def station(m,w,z,a):
 return m.rotate((90,0,0)).translate((0,-w/2,z)).rotate((0,0,a))
def pad(integral=False,upper=False):
 # Pads use the central smooth bay. The outer face always registers the pin.
 if integral:
  start=-7.2 if upper else -5.75
  root=block(padW,.12,.48,0,start+.06,-.45)
  toe=block(padW,.12,depth+.45,0,start+3.6+.06,-.45)
  m=M.batch_hull([root,toe])+block(padW,4-start-3.6,depth+.45,0,(start+3.6+4)/2,-.45)
 else:
  m=block(padW,8,depth-.15,0,0,.15)
 return m-cyl(pilot,depth+1,-.5)
def pair(m,w,z,angles=sides):
 return union([station(m,w,z,a) for a in angles])
def mounted(base,w,h,is_lid=False,top=True,bottom=True):
 if top:base+=pair(pad(True,True),w,h-eng-pivot,ends if is_lid else sides)
 if bottom:base+=pair(pad(True),w,catch)
 return base
def pin():
 return (cyl(pinR,3.6)+cyl(4.5,1.5,3.6))-cyl(1.4,6,-.2)
def xy(r,a):
 return (r*sin(radians(a)),r*cos(radians(a)))
def profile():
 # Continuous curved PETG cantilever. Local minimum radius gives the cam crest.
 arc=[]
 for a in range(-21,44):
  r=pitch-14+np.interp(a,[-21,0,7,23,30,43],[17,16.77,16.74,16.7-throat,16.42,17.7])
  arc.append(xy(r+spring/2,a))
 handle=xy(13,112)
 return unary_union([LineString(arc).buffer(spring/2,quad_segs=12),
   Polygon([(-4.7,-.8),(0,0),(-2.78,11),(-2.78,16.4),(-5.5,18.35),(-7,17.6)]),
   Point(0,0).buffer(5,quad_segs=24),
   LineString([(0,0),handle]).buffer(2.5),Point(handle).buffer(3.1)])
outline=profile()
cam=M.extrude(md.CrossSection([np.array(outline.exterior.coords)[:-1]],md.FillRule.EvenOdd),camT)-cyl(pinR+play,5,-1)
def moving(angle):
 return cam.rotate((0,0,angle)).translate((0,0,depth+.3))
def jig():
 # Centering wings index off the two ribs at +/-42. Open top notch.
 m=block(44,75.15,2.4,0,75.15/2)+block(81.6,6,2.4,0,20)+block(81.6,6,2.4,0,60)
 for y in (catch,H-eng-pivot):
  m-=block(padW+.3,8.30,4,0,y,-.5)
 m-=block(34,33,4,0,40,-.5)
 return m
vbody=mounted(body,W,H)
vlid=mounted(lid(height=lidH),W,lidH,True)
retro=body+pair(pad(),W,H-eng-pivot)+pair(pad(),W,catch)
def check():
 # Nominal solids, including modules shifted to the common bearing plane.
 for lower,h in [(vbody,H),(vlid,lidH),(retro,H)]:
  for upper in (vbody,vlid,retro):
   assert (lower ^ upper.translate((0,0,h-eng))).volume()<1e-5
 assert (vbody ^ union(grid)).volume()<1e-5
 assert (vlid.translate((0,0,H-eng)) ^ union(grid)).volume()<1e-5
 assert (body ^ station(jig(),W,0,90)).volume()<1e-5
 assert (retro ^ station(jig(),W,0,90)).volume()<1e-5
 assert abs(retro.volume()-body.volume()-4*pad().volume())<.001
 # Sample actual hook outline against keeper. Negative numbers indicate elastic travel.
 from shapely.affinity import translate
 shapes=[rotate(outline,a,origin=(0,0)) for a in range(throw+1)]
 gaps=np.array([m.distance(Point(0,pitch))-pinR for m in shapes])
 print('Cam gaps at seat, crest, open',gaps[0],gaps.min(),gaps[-1], 'peak angle',gaps.argmin())
 assert gaps[0]>=0 and -.61<gaps.min()<-.45 and 15<gaps.argmin()<30
 assert shapes[-1].distance(LineString([(0,pitch),(0,pitch+60)]))>pinR+.3
 assert rotate(outline,-2,origin=(0,0)).distance(Point(0,pitch))<pinR
 # Independent motion envelopes at the shortest proposed box spacing.
 env=unary_union(shapes)
 other=translate(env,yoff=27)
 print('Adjacent sweep gap',env.distance(other))
 assert env.distance(other)>.3
 assert env.distance(Point(0,27))>pinR
 assert env.distance(Point(0,pitch-27))>pinR
 assert depth+.3>card+2*tagfit+1.2
 # Axial checks on pin, flange, pads and lever.
 for a in (0,23,throw):
  m=moving(a)
  assert (m ^ pin().translate((0,0,depth))).volume()<1e-6
  assert (m ^ pad(True,True)).volume()<1e-6
 assert (moving(0) ^ pin().translate((0,pitch,depth))).volume()<1e-6
 assert (moving(throw) ^ pin().translate((0,pitch,depth))).volume()<1e-6
def build():
 check()
 for n,m in [('Body_V5',vbody),('Lid_V5',vlid),('Divider',div),('Label',block(60,20,card)),
             ('UpperBracket',pad()),('LowerCatchBase',pad()),('CamLever',cam),
             ('ShoulderPin',pin().rotate((180,0,0))),('Jig',jig()),
             ('TestBase',mounted(shell(64,24,fit),64,24,bottom=False)),
             ('TestBox',mounted(shell(64,24,fit),64,24,top=False)),
             ('TestLid',mounted(shell(64,lidH,lidfit),64,lidH,True))]:
  add(n,m)
 def plate(name,items,petg=False):
  projects(parts,items,name,'PETG.json' if petg else 'P2S.json')
  for title,objs in items:
   print(title,round(sum(parts[n].volume for n,x,y in objs)*(.00127 if petg else .00124),2))
 d=json.load(open('P2S.json'))
 d.update(filament_settings_id=['Bambu PETG HF @BBL P2S 0.6 nozzle'],filament_type=['PETG'],filament_colour=['#DE7438'],sparse_infill_density='100%',sparse_infill_pattern='rectilinear')
 json.dump(d,open('PETG.json','w'),indent=2)
 def kit(y):
  return [('CamLever',x,y) for x in [53,90]]+[('ShoulderPin',x,y) for x in [123,142,161,180]]
 tests=[('TestBase',45,167),('TestBox',128,167),('TestLid',211,167)]+kit(94)+kit(54)
 plate('Approval_V5',[('Two joint tests',tests)],True)
 plate('Locks_V5',[('One joint',kit(128))],True)
 plate('Retrofit_V5',[('V4 adapter',[('Jig',94,128)]+[(n,177,y) for n,ys in [('UpperBracket',[98,118]),('LowerCatchBase',[138,158])] for y in ys])])
 strips=[('Divider',128,y) for y in [52,128,204]]
 plate('Ornament80_V5',[('Body',[('Body_V5',128,128)]),('Lid',[('Lid_V5',128,128)]),('Grid A',strips),('Grid B',strips),('Label',[('Label',128,128)])])
if __name__=='__main__':build()
