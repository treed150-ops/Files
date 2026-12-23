from relief import *
from scipy.spatial import Delaunay
import trimesh as tm, os,json
from pathlib import Path
os.makedirs('Components',exist_ok=True)
os.makedirs('Colors',exist_ok=True)
names=['White','Ice','Pine','Scarlet','Slate','Walnut','Black','Gold']
S=1520
def resize(a):return cv.resize(a,(S,S),interpolation=cv.INTER_NEAREST)
def grow(a,n=2):return cv.dilate(a.astype('uint8'),cv.getStructuringElement(cv.MORPH_ELLIPSE,(2*n+1,2*n+1)))>0
def clean(a,fill=0):
 for i in range(30):
  A,B,D,E=a[:-1,:-1],a[1:,:-1],a[:-1,1:],a[1:,1:]
  q=(A!=B)&(A!=D)&(E!=B)&(E!=D)&((A==E)|(B==D))
  if not q.any():return a
  y,x=np.where(q)
  for j,k in zip(y,x):
   sub=a[j:j+2,k:k+2]
   if fill and not sub.all(): sub[sub==0]=sub.max()
   elif sub[0,0]==sub[1,1]:sub[0,0]=sub[0,1]
   else:sub[0,1]=sub[0,0]
 raise ValueError('saddle')
def mainmask(m):
 _,l,s,_=cv.connectedComponentsWithStats(m.astype('uint8'),4,cv.CV_32S)
 return l==1+np.argmax(s[1:,4])
def mesh(m,H,b):
 # Unit grid boundary edges are constrained by empty diameter circles.
 y,x=np.where(m)
 Y,X=y.min()-2,x.min()-2
 sl=np.s_[Y:y.max()+3,X:x.max()+3]
 m=m[sl];h=H[sl]
 corners=np.zeros_like(m)
 for dy,dx in [(0,1),(1,0)]:
  e=m!=np.roll(m,(dy,dx),(0,1))
  corners|=e|np.roll(e,(dx,dy),(0,1))
 if np.ptp(h):
  corners[::8,::8]|=m[::8,::8]
  corners|=(m & (cv.dilate(h,np.ones((3,3),np.uint8))-cv.erode(h,np.ones((3,3),np.uint8))>.18))
  v=np.abs(h-cv.blur(h,(5,5)))>.023
  corners[::2,::2]|=(v&m)[::2,::2]
 y,x=np.where(corners)
 tri=Delaunay(np.c_[x,y]).simplices
 j=y[tri].sum(1)//3;k=x[tri].sum(1)//3
 f=tri[m[j,k]][:,::-1]
 z=h[y,x]
 a=np.c_[(x+X-731)*.1,(762-y-Y)*.1,z]
 n=len(x);v=np.vstack((a,a.copy()));v[n:,2]=b
 edges=np.vstack([f[:,[i,(i+1)%3]] for i in range(3)])
 _,idx,count=np.unique(np.min(edges,1).astype('int64')*n+np.max(edges,1),return_index=True,return_counts=True)
 i,j=edges[idx[count==1]].T
 F=np.vstack([f,f[:,::-1]+n,np.c_[j,i,i+n],np.c_[j,i+n,j+n]])
 obj=tm.Trimesh(v,F,process=False)
 obj.remove_unreferenced_vertices()
 assert obj.is_volume and obj.volume>0
 return obj
def vertex(h,m):
 def sums(t):return t+np.roll(t,1,0)+np.roll(t,1,1)+np.roll(np.roll(t,1,0),1,1)
 return sums(h*m)/np.maximum(sums(m.astype('float32')),1)
def write(obj,file):
 obj.export(file)
 t=tm.load_mesh(file)
 assert t.is_volume and t.is_watertight and t.is_winding_consistent,file
 print(file,len(t.faces),round(t.volume,3),flush=True)
 return float(t.volume)
P=list(parts);data=[]
for i,k in enumerate(P):
 items=parts[k]
 if i==0:items=base+items
 z,c=map(resize,raster(items))
 m=z>0
 if i:
  # Broaden bearing edges and close tight internal corners.
  r=4 if i==1 else 2
  M=~grow(~grow(m,r+3),3)
  c[M&~m]=[0,6,5,2,2,2,2,2,5][i]
  if i==1:c[M&~m&~grow((c==6)&m,5)]=7
  z[M&~m]=[0,3.28,3.4,4.3,4.3,4.3,4.3,4.65,4.05][i]
  m=M
 else:
  yy,xx=np.ogrid[:S,:S]
  rr=(xx-730)**2+(yy-119)**2
  m[rr<32**2]=True;z[rr<32**2]=2;c[rr<32**2]=0
  m[rr<25.55**2]=False
 data.append([m,z,c])
B=[0,2.24,2.24,2.84,2.84,2.84,2.84,3.56,1.64]
occupied=np.zeros_like(m)
for i in [8,2,1,3,4,5,6,7,0]:
 m,z,c=data[i]
 if i==7:m&=~grow(occupied&~data[2][0],3)
 elif i:m&=~grow(occupied,3)
 m[:]=clean(mainmask(m).astype('uint8'),1)>0
 if i:occupied|=m
 print(P[i],m.sum(),cv.connectedComponents(m.astype('uint8'),connectivity=4)[0]-1,flush=True)
# Trim tiny colour islands before partitioning
for i,(m,z,c) in enumerate(data):
 for a in np.unique(c[m]):
  n,l,s,_=cv.connectedComponentsWithStats(((c==a)&m).astype('uint8'),connectivity=4)
  small=(s[:,4]<18)[l]&m
  if small.any():
   c[small]=[0,6,5,2,2,2,2,2,5][i]
 z[m]=np.maximum(z[m],B[i]+.88)
for i in [3,4,5,6,7,1,2,8]:
 m,z,c=data[i];host=2 if i==7 else 0
 M,Z,C=data[host]
 assert not (m&~M).any(),P[i]
 # flat glue seat; retain datum lands within the pocket
 q=grow(m,3)&M
 Z[q]=B[i]-.12
 C[q]=[0,1,1,4,4,4,4,0,0][i]
 land=~grow(~m,6)
 Z[land]=B[i]-.001
report={}
full=np.zeros_like(z);paint=np.zeros_like(c)
for i,(m,z,c) in enumerate(data):
 key=P[i].replace(' ','_')
 colors=clean(np.where(m,c+1,0).astype('uint8'))
 assert np.array_equal(colors>0,m)
 h=vertex(z,m)
 full[m]=z[m];paint[m]=colors[m]-1
 np.savez_compressed('/tmp/'+key,m=m,z=z,c=colors)
 comp=mesh(m,h-B[i],0)
 vol=write(comp,'Components/'+key+'.stl')
 report[key]=dict(bottom=B[i],volume=vol,colors={})
 del comp
 layers=report[key]['colors']
 floor=[1.16,.44,.44,.44,.44,.44,.44,.44,.44][i]
 foundation=[0,6,5,2,2,2,2,2,5][i]
 def layer(mask,h,b,name,id):
  layers[name]=[int(id),write(mesh(mask,h,b),'Colors/'+key+'_'+name+'.stl')]
 layer(m,np.full_like(z,floor),0,'Base'+names[foundation],foundation)
 for a in np.unique(colors[m]):
  layer(colors==a,h-B[i],floor,names[a-1],a-1)
 assert abs(sum(v[1] for v in layers.values())-vol)<vol*.002
 Path('geometry.json').write_text(json.dumps(report,indent=2))
M=data[0][0]
solid=mesh(M,vertex(full,M),0)
write(solid,'Lighthouse_Ornament_Assembled.stl')
print(solid.bounds)
save('Production',shade(full,paint))
