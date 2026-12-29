from pathlib import Path
import sys
from toolpaths import tracks,root
data={}
for row in sys.stdin:
 k,g,m=row.split()
 data[k[2:],k[:2]]=float(g),float(m)
assert len(data)==20
print("""# Reference filament usage

PrusaSlicer 2.9.2 G-code per plate, including support, pads and any brim. Use Bambu Studio's own sliced totals for your printer. Different support algorithms, printer calibration lines, purge, flow settings and spool densities can change consumption. These are reference estimates, not Bambu Studio slice results.

| Plate | 0.4 mm (g) | 0.6 mm (g) | 0.4 / 0.6 edge margin (mm) |
|---|---:|---:|---:|""")
for k in ['PLA_'+t+'_'+str(h) for t in ('Bottom','Stackable') for h in [30,80,120]]+['PLA_Finishing_Lid','PLA_Universal_Lid','PETG_Smooth_S_2x','PETG_Smooth_S_6x']:
 (a,b),(c,d)=[data[k,n] for n in ('04','06')]
 assert min(b,d)>.32
 print(f'| {k} | {a:.2f} | {c:.2f} | {b:.2f} / {d:.2f} |')
print("""
## Method

Combined meshes exported at the project placements with the same copies and sacrificial geometry. Used 1.75 mm filament, PLA 1.24 g/cm³ and PETG 1.27 g/cm³. Settings in source/estimate.sh approximate the Bambu projects. Grams come from the slicer filament-used field. Edge margins measure the nearest extrusion centerline endpoint for linear XY extrusion moves, including generated support, against a 256 mm square. These margins exclude printer-specific startup paths. The model-only report is in Validation.txt.

## Rail support checks

The reference slices below contain generated support beneath both axle ends at each opposing rail. A positive support path check does not measure adhesion or ease of removal.
""")
for f in sorted(root.glob('*.stl.gcode')):
 if 'Stackable' not in f.name and 'Lid' not in f.name:continue
 cap='Finishing' in f.name
 found=set()
 for z,k,a,b in tracks(f,1 if cap else 3.92):
  if 'Support' not in k or (not cap and z<2): continue
  for x,y in (a,b):
   if 118.2<abs(x-128)<122.8 and 11<abs(y-128)<19.9: found.add((x>128,y>128))
 print('*',f.name.split('.stl')[0],len(found),'of 4 axle ends')
