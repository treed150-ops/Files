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
