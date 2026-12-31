from pathlib import Path
import re,json,sys
mass=secs=0
for p in sorted(Path(sys.argv[1]).glob('*/plate_1.gcode')):
 n=p.parent.name
 report=json.loads((p.parent/'result.json').read_text())
 assert report['return_code']==0
 txt=p.read_text()
 for key,val in [('wall_loops','5'),('layer_height','0.24'),('top_shell_layers','5'),('bottom_shell_layers','5'),('sparse_infill_pattern','gyroid'),('sparse_infill_density','25%'),('filament_type','PETG'),('nozzle_diameter','0.6')]:
  assert f'; {key} = {val}\n' in txt,(key,val)
 g=float(re.search(r'total filament weight .* : ([\d.]+)',txt)[1])
 time=re.search('total estimated time: (.*)',txt)[1]
 mult=3 if n[:2] in ['01','02','03'] else 1
 mass+=g*mult;secs+=mult*sum(int(t)*dict(h=3600,m=60,s=1)[u] for t,u in re.findall(r'(\d+)([hms])',time))
 print(n,g,time,report['error_string'])
 if n.startswith(('05','Test')):
  seen=set();sparse=set()
  for line in txt.splitlines():
   if line.startswith('; start printing object'):idx=int(line.split()[-1]);seen.add(idx)
   if line.startswith('; FEATURE: Sparse'):sparse.add(idx)
  print('objects',len(seen),'sparse paths only in',sorted(sparse))
  assert not sparse-set(range(101,107)) and (not n.startswith('Test') or not sparse)
 if n.startswith('03'):
  import math
  centers=[(x+25.60392,230.39608-y) for x,y in [(48,4.5),(155,4.5),(4.5,48),(4.5,155),(180.5628,96.0069),(96.0069,180.5628)]]
  distances=[];support=False
  for line in txt.splitlines():
   if line.startswith('; FEATURE:'):support=line.startswith('; FEATURE: Support')
   if support and line.startswith(('G1 ','G2 ','G3 ')) and ' E' in line and ' X' in line and ' Y' in line:
    x,y=[float(line.split(k)[1].split()[0]) for k in (' X',' Y')]
    distances.extend(math.hypot(x-u,y-v) for u,v in centers)
  print('nearest support extrusion endpoint to lower sleeve axis',min(distances))
  assert min(distances)>3.1
print('including extra test clips',mass,secs/3600)
