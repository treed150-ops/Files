from model import *
# Lower rail upside down. Markings face up in print orientation.
parts=[]
for i,c in enumerate([.15,.20,.25,.30,.35]):
 x=i*23
 tab=box(x-10,-6,x+10,16).buffer(-2).buffer(2)
 obj=extr(tab,5)+extr(disk(x,0,4.1),27.5)-extr(disk(x,0,2.5+c),30,-1)
 t=TextPath((0,0),f'{c:.2f}',size=6.5,prop=FontProperties(weight='bold'))
 obj+=m.CrossSection.even_odd(t.to_polygons()).extrude(.72).translate((x-t.get_extents().width/2-.35,7.3,5))
 parts.append(obj)
# Grip stands in for top band. Shoulder is 22.5 below rail top.
stem=extr(disk(0,0,9),5)+extr(disk(0,0,2.9),22.5)
stem+=m.Manifold.cylinder(1.4,2.9,3.95,48).translate((0,0,21.1))
stem+=extr(disk(0,0,2.5),32.75,22.5)+extr(disk(0,0,1.75),2.35,55.25)+extr(disk(0,0,2.5),1.5,57.6)
parts.append(stem.translate((2,33,0)))
deck=extr(box(-16,-4.5,16,18),5)-extr(disk(0,0,2.75),7,-1)
rib=box(-16,-.5,16,3.5).difference(disk(0,0,8.5))
parts.append((deck+extr(rib,6,5)).translate((37,29,0)))
clip=box(-7,-4,3.8,4).buffer(-1).buffer(1).difference(disk(0,0,1.95).union(box(0,-1.65,5,1.65)))
for x in (69,87):parts.append(extr(clip,2).translate((x,33,0)))
tm.util.concatenate([mesh(o) for o in parts]).export('RailFit.stl')
for filename,n in [('RailFit.stl',9),('StructuralFit.stl',3)]:
 a=tm.load(filename)
 print(filename,a.bounds,a.extents,a.volume*.00127,len(a.split(only_watertight=False)),a.is_volume)
 assert a.is_volume and len(a.split())==n and all(s.is_volume for s in a.split())
