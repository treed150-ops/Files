from pathlib import Path
import trimesh,numpy as np,manifold3d as m,cv2 as cv,json
from itertools import combinations
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from collections import Counter
colors=dict(zip('Black White Royal Gold Red Skin Blonde Brown Gray'.split(),'141417 FFFAF4 0649CF FFCE09 E31926 F6AB70 FFC460 985320 494953'.split()))
models={}
layers=[]
def add(a,i,z,offset=0):
 for h in np.unique(a.triangles_center[:,2].round(3)[a.face_normals[:,2]>.99]):
  p=a.triangles[(a.face_normals[:,2]>.99)&(abs(a.triangles_center[:,2]-h)<.0001),:,:2]
  layers.append((z+h,i,p,offset))
for path in sorted(Path('STL').glob('*.stl')):
 a=trimesh.load(path)
 assert a.is_volume and a.is_watertight and a.is_winding_consistent and a.nondegenerate_faces().all(),path
 k=path.stem
 if k.startswith('00'):continue
 if k.startswith('01'):a.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
 z=[0,3.2,3.2,3.7,3.7][int(k[:2])]
 add(a,k.split('_')[-1],z,int(k[:2]))
 a.apply_translation([0,0,z])
 models[k]=m.Manifold(m.Mesh(a.vertices.astype('f'),a.faces.astype('uint32')))
 assert models[k].status()==m.Error.NoError
for path in Path('.').glob('*.3mf'):
 with ZipFile(path) as f:
  root=ET.fromstring(f.read('3D/3dmodel.model'))
  assert len(root.findall('.//{*}mesh'))==len(ET.fromstring(f.read('Metadata/model_settings.config')).findall('.//part'))
def render(kind):
 out=np.full((1600 if kind==2 else 1260,1400,3),244,np.uint8)
 for z,i,p,o in sorted(layers,key=lambda a:a[0]):
  if kind==0:
   u=p[:,:,0]*10+700;v=630-p[:,:,1]*10
  else:
   u=700+(p[:,:,0]*.96+p[:,:,1]*.28)*10
   v=(740 if kind==2 else 650)+(.28*p[:,:,0]-.96*p[:,:,1])*7.6-z*6.5
   if kind==2:v+=230*(2-o if o<3 else -1)
  color=list(bytes.fromhex(colors[i]))[::-1]
  for q in np.stack((u,v),axis=2).round().astype('int32'):cv.fillConvexPoly(out,q,color)
 cv.imwrite(['Front.png','Angle.png','Exploded.png'][kind],out)
for k in range(3):render(k)
overlaps={}
for (k,a),(l,b) in combinations(models.items(),2):
 v=(a^b).volume()
 if v>1e-6:overlaps[k+' + '+l]=v
print(overlaps)
print('volume',sum(a.volume() for a in models.values()))
assert not overlaps
def diagram(mode):
 out=np.full((3080 if mode==2 else 1360,1500,3),246,np.uint8)
 def label(s,x,y,size=1.15):
  cv.putText(out,s,(x,y),cv.FONT_HERSHEY_DUPLEX,size,(48,40,32),2,cv.LINE_AA)
 if mode==2:
  label('SYDNEY   /   VERMONT STORM',90,90,1.6)
  label('03    Sydney',240,230);label('04    Dad',1020,230)
  label('02    Faceplate    /    Two shallow seats',100,880)
  label('01    Backing    /    Bond to the smooth face',100,1990)
 for j in ([1,2,3,4] if mode!=3 else [1]):
  for height in np.arange(0,5.65,.05):
   for k,a in models.items():
    if int(k[:2])!=j:continue
    z=5.61-height if mode==3 else height+.011
    if not a.bounding_box()[2]<z<a.bounding_box()[5]:continue
    paths=[]
    for p in a.slice(z).to_polygons():
     x,y=p.T
     if mode==3:u=750+x*10;v=680+y*10
     else:
      u=750+10*(.98*x+.199*y)
      v=7.5*(.199*x-.98*y)-z*6.6+([0,2540,1450,520,520][j] if mode==2 else 710)
     paths.append(np.stack((u,v),axis=1).round().astype('int32'))
    c=np.array(list(bytes.fromhex(colors[k.split('_')[-1]]))[::-1],float)
    if mode==3 and z>1.1:c*=.39
    if mode!=3:c*=.76+.24*((z*10)%1)
    if paths:cv.fillPoly(out,paths,c.tolist())
 if mode==3:
  for x,y in [(0,41),(0,-41),(41,0),(-41,0)]:
   cv.ellipse(out,(750+x*10,680+y*10),(76,76),0,10,170,(90,87,85),2,cv.LINE_AA)
 cv.imwrite(['','Angle.png','Exploded.png','Rear.png'][mode],out)
for mode in (1,2,3):diagram(mode)
for j in [2,3,4]:
 last=None
 for h in np.arange([0,0,3.25,3.75,3.75][j],5.65,.1):
  sec=sum((v.slice(h) for k,v in models.items() if int(k[:2])==j),m.CrossSection())
  if last!=None:assert (sec-last.offset(.04)).area()<.0001
  last=sec
