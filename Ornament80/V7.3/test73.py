"""V7.3 test only. Installed section coordinates are outward distance and height."""
from test72 import *
import test72
name='PLA_Reach_Test_V7.3'
cases={'D':.25,'E':.50,'F':.75}
stock=test72.variant(4.35)
def lip(t):
 # Lower the full-width nose and its underside ramp. R0.25 tangent crown
 # preserves snap action behind the nose as the paddle rotates about P,Z.
 d,z,r=5.82,-5.45,.25
 def tangent(x,y,sgn):
  return atan2(y-z,x-d)+sgn*np.arccos(r/np.hypot(x-d,y-z))
 a=tangent(6.50,-5.82-t,1)
 b=tangent(5.42,-5.08-t,-1)%(2*pi)
 return [(8.3,-5.82-t),(6.5,-5.82-t)]+arc(d,z,r,a,b)+[(5.42,-5.08-t),(5.25,-5.08-t),(5.25,-5.72-t),(7.85,-7.75-t),(8.35,-7.75-t)]
def variant(t):
 # The back of the lip joins the continuous flat inner face at d=8.1.
 return (stock-block(12.2,4.1,3.1,0,-6.05,-8.16))+profile(lip(t),0,12)
def make():
 parts={};items=[]
 for x,(s,t) in zip((80,128,176),cases.items()):
  key=f'{s}_{t:+.2f}'
  a=center(variant(t).rotate((0,-78,0)))
  a.export(f'stl/{key}.stl')
  parts[key]=tr.load(f'stl/{key}.stl')
  parts['ID_'+key]=center(tag(key.replace('_',' ')))
  items.extend([(key,x,135),('ID_'+key,x,108)])
 projects(parts,[('PLA reach D E F',items)],name,'../V7.2/PLA.json')
if __name__=='__main__':make()
