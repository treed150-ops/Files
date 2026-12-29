"""Run from V7.2 with sibling V7 sources on PYTHONPATH (see README)."""
from build import p,mesh
from production import *
from math import sqrt,atan,atan2,sin,cos,pi
from zipfile import ZipFile
name='PLA_Clip_Test_V7.2'
cases={'A':4.30,'B':4.40,'C':4.50}
def arc(d,z,r,start,end):
 return [(d+r*cos(a),z+r*sin(a)) for a in np.linspace(start,end,17)]
def entry(t):
 # Tangent R0.40 return to the nominal bore and R0.60 lead into the flat.
 r=.40
 d=P-sqrt((2.52+r)**2-(t+r)**2)
 theta=atan2(Z-(Z+t+r),P-d)
 run=arc(d,Z+t+r,r,-pi/2,theta)
 # Finish inside the original polygonal bore.
 run.append((d+(r+.05)*cos(theta),Z+t+r+(r+.05)*sin(theta)))
 lead=arc(4.32,Z+t+.6,.6,-pi/2-atan(.40),-pi/2)
 v=[(1,lead[0][1]+.4*(lead[0][0]-1))]+lead+run
 return v+[(x,2*Z-z) for x,z in reversed(v)]
def blend():
 # Fillet at the outside of the ring against the near-vertical stock web.
 r=.65
 k=(7.9-7.65)/(4.15-.5)
 b=7.9+k*.5-r*sqrt(1+k*k)
 z=1.7
 for i in range(10):z=Z-sqrt((3.95+r)**2-(b-k*z-P)**2)
 d=b-k*z
 return arc(d,z,r,atan(k),atan2(Z-z,P-d))+[(7.05,3.1),(8.2,3.1),(8.2,1.65)]
def variant(t):
 m=p
 for x in [-15.3,15.3]:
  m=(m-profile(entry(t/2),x,7.1))+profile(blend(),x,7)
 return m
def tag(s):
 path=TextPath((0,0),s,size=5.4,prop=FontProperties(family='DejaVu Sans',weight='bold'))
 c=md.CrossSection(path.to_polygons(),md.FillRule.EvenOdd)
 l,b,r,t=c.bounds()
 return block(26,8,.64)+c.translate((-(l+r)/2,-(b+t)/2)).extrude(.51).translate((0,0,.61))
def center(m):
 a=mesh(m)
 a.apply_translation(-a.bounds.mean(axis=0))
 a.apply_translation([0,0,a.extents[2]/2])
 return a
def make():
 parts={};items=[]
 for x,(s,t) in zip((80,128,176),cases.items()):
  key=f'{s}_{t:.2f}'
  a=center(variant(t).rotate((0,-78,0)))
  a.export(f'stl/{key}.stl')
  parts[key]=tr.load(f'stl/{key}.stl')
  parts['ID_'+key]=center(tag(key.replace('_',' ')))
  items.extend([(key,x,135),('ID_'+key,x,108)])
 cfg=json.loads(Path('../V7.1/source/PETG04.json').read_text())
 cfg.update(filament_settings_id=['Bambu PLA Basic @BBL P2S 0.4 nozzle'],filament_type=['PLA'],layer_height='0.16',initial_layer_print_height='0.16',print_settings_id='0.16mm Optimal @BBL P2S',support_top_z_distance='0.16',support_bottom_z_distance='0.16',support_interface_top_layers='3',support_threshold_angle='40',support_base_pattern_spacing='1.5',brim_width='5',outer_wall_speed='40',inner_wall_speed='65',support_on_build_plate_only='0',support_object_xy_distance='0.35')
 Path('PLA.json').write_text(json.dumps(cfg,indent=2)+'\n')
 projects(parts,[('PLA clip trials A B C',items)],name,'PLA.json')
if __name__=='__main__':make()
