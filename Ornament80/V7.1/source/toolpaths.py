"""Report PrusaSlicer extrusion centerline bounds and material. No printer commands shipped."""
from pathlib import Path
import re,sys
from PIL import Image,ImageDraw,ImageFont
root=Path('/tmp/slice71')
def tracks(f,limit=256):
 z=0; kind='';last=None
 for line in f.open():
  if line.startswith(';Z:'):
   z=float(line[3:])
   if z>limit:return
  if line.startswith(';TYPE:'):kind=line[6:].strip()
  if not line.startswith('G1 X'):continue
  a=line.split()
  if len(a)<3 or a[2][0]!='Y':continue
  point=float(a[1][1:]),float(a[2][1:])
  if ' E' in line and last:yield z,kind,last,point
  last=point
def draw():
 im=Image.new('RGB',(1640,1050),'#f9f8f3');d=ImageDraw.Draw(im)
 def text(x,y,t,size,b=False):
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
  d.text((x,y),t,fill='#16453f',font=font)
 text(65,40,'Deep stackable   /   Lower hinge support',48,True)
 text(68,112,'0.4 mm nozzle    •    PrusaSlicer toolpath check    •    Right rail, viewed from above',27)
 f=root/'04PLA_Stackable_120.stl.gcode'
 for i,(low,high,title) in enumerate([(0,.21,'01   Shared foot'),(.42,2.25,'02   Support'),(2.26,4.21,'03   Axle start')]):
  x=68+i*516
  text(x,188,title,32,True)
  # Equal plan scale across both axes.
  def xy(v):return x+240+(v[1]-128.65)*10,510-(v[0]-244)*10
  d.rectangle([x,297,x+480,690],fill='#e9eeeb')
  d.line((x,390,x+480,390),'#9d5045',2)
  text(x+10,350,'Bed edge',20)
  count=0
  for z,kind,a,b in tracks(f,high):
   if z<=low or min(a[0],b[0])<227:continue
   if max(abs(a[1]-128.65),abs(b[1]-128.65))>24:continue
   support='Support' in kind
   count+=int(support)
   d.line([xy(a),xy(b)],fill='#cc7615' if support else '#11685b',width=4)
  text(x,715,'Z %.2f to %.2f mm'%(low,high),23)
  print(title,'support segments',count)
 text(65,815,'Green shows model material including the removable foot. Amber shows automatic support.',27,True)
 text(65,870,'Keep supports enabled on model surfaces so they can start on the foot. Remove both feet after cooling.',25)
 text(65,918,'Inspect the Bambu Studio preview for coverage beneath both axle ends before starting a full box.',25)
 im.save('Support.png')
if __name__=='__main__':
 if 'draw' in sys.argv:draw()
 else:
  for f in sorted(root.glob((sys.argv[1] if len(sys.argv)>1 else "*")+".stl.gcode")):
   data=f.read_bytes()
   grams=float(re.search(rb'; filament used \[g\] = ([\d.]+)',data)[1])
   coords=re.findall(rb'^G1 X([\d.\-]+) Y([\d.\-]+) E',data,re.M)
   x,y=zip(*[(float(i),float(j)) for i,j in coords])
   margin=min(min(x),min(y),256-max(x),256-max(y))
   print(f.name.split('.stl')[0],grams,round(margin,3),flush=True)
