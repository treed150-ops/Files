from pathlib import Path
import cv2 as cv,numpy as np,trimesh,re,sys
pal=dict(zip('Black White Royal Gold Red Skin Blonde Brown Gray'.split(),'141417 FFFAF4 0649CF FFCE09 E31926 F6AB70 FFC460 985320 494953'.split()))
out=np.full((1512,1512,3),245,np.uint8)
lines=[]
for path in sorted(Path('STL').glob('*.stl')):
 if not path.name.startswith(('02','03','04')):continue
 a=trimesh.load(path)
 center=a.bounds.mean(axis=0)[:2]
 color=list(bytes.fromhex(pal[path.stem.split('_')[-1]]))[::-1]
 z0=a.bounds[0,2]+(0 if path.name.startswith('02') else .5)
 xy=np.zeros(2);kind=''
 def pt(p):return tuple(np.round((p-100+center)*[12,-12]+756).astype(int))
 for l in (Path(sys.argv[1])/(path.name+'.gcode')).read_text().splitlines():
  if l.startswith(';Z:'):z=round(z0+float(l[3:]),3)
  if l.startswith(';TYPE:'):kind=l[6:]
  if l.startswith('G1 X'):
   p=np.array(list(map(float,re.findall(r'[XY]([-\d.]+)',l))))
   if len(p)!=2:continue
   if ' E' in l and 'Skirt' not in kind:lines.append((z,pt(xy),pt(p),color))
   xy=p
for z,a,b,c in sorted(lines,key=lambda l:l[0]):cv.line(out,a,b,c,2,cv.LINE_AA)
cv.imwrite('Toolpaths.png',out)
