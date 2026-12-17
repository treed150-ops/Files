"""Run after trace.py, before build.py. Coordinates in mm."""
exec(open('build.py').read().split('# Change')[0])
def poly(p):return C([np.array(p)],m.FillRule.EvenOdd)
def smooth(s,r=.14):
 rings=[]
 for pts in s.to_polygons():
  p=np.vstack((pts,pts[0]))
  l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
  if l[-1]<.5:continue
  t=np.linspace(0,l[-1],max(12,int(l[-1]/.065)),endpoint=False)
  q=np.array([np.interp(t,l,a) for a in p.T]).T
  n=max(1,round(r/(t[1]*.58)))
  for _ in range(3):
   q=sum(np.roll(q,i,axis=0) for i in range(-n,n+1))/(2*n+1)
  rings.append(q)
 return C(rings,m.FillRule.EvenOdd).simplify(.012)
def choose(k,f):return sum((p for p in paths[k].decompose() if f(*p.bounds())),C())
def line(points,w):
 return sum((C.batch_hull([C.circle(w/2,24).translate(tuple(a)),C.circle(w/2,24).translate(tuple(b))]) for a,b in zip(points,points[1:])),C())
def bez(a,b,c,d):
 return np.array([(1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d) for t in np.linspace(0,1,48)])
def rounded(s,r):return s.offset(-r).offset(r).simplify(.01)
# Parallel letter contours, with matched collegiate bowls
def bowl(x,y,w,h,r):
 return poly([(x,y),(x+w-r,y),*[(x+w-r+r*np.cos(t),y+r+r*np.sin(t)) for t in np.linspace(-np.pi/2,0,22)],*[(x+w-r+r*np.cos(t),y+h-r+r*np.sin(t)) for t in np.linspace(0,np.pi/2,22)],(x,y+h)])
d=bowl(-24.9,15.8,15.3,15.2,5.7)+poly([(-26.6,15.8),(-24,15.8),(-24,18.5),(-26.6,18.5)])+poly([(-26.6,28.3),(-24,28.3),(-24,31),(-26.6,31)])
d-=bowl(-20.25,18.9,5.95,9,2.65)
a=poly([(-9.25,16),(-9.25,18.7),(-7.9,18.7),(-3.4,31),(3.4,31),(7.9,18.7),(9.25,18.7),(9.25,16),(2,16),(2,18.5),(3.4,18.5),(2.7,20.5),(-2.7,20.5),(-3.4,18.5),(-2,18.5),(-2,16)])-poly([(-1.95,23),(1.95,23),(0,28.2)])
dad=smooth(d+d.translate((38.25,0))+a.translate((.95,0)),.075)
storm=smooth(choose('athletic',lambda x,y,u,v:y>37 and u<26),.125)
vermont=smooth(choose('type',lambda x,y,u,v:y>46),.05).offset(.04)
paths['type']=dad+vermont+(storm.offset(.52)-storm)
paths['athletic']=(dad.offset(.79)-dad)+storm
badge=poly([(-27.3,36.9),(-25,48.3),(-13,48.3),(-12,47),(27.7,47),(25,36.9)])
badge=rounded(badge,1.4)+C.circle(1,192).scale((15.15,12.3)).translate((.15,43.15))
paths['crest']=badge+dad.offset(1.57)+bowl(-20.25,18.9,5.95,9,2.65)+bowl(18,18.9,5.95,9,2.65)
s=poly([*bez((-12.6,38.5),(-5,32.1),(6,32.4),(12.1,37.6)),*bez((12.1,37.6),(7,30.4),(-6.1,29.6),(-12.6,38.5))])
for points,w in [([(-12.2,48.9),(-6,53.4),(4.2,53.6),(9,49.8)],.52),([(-8.3,49.5),(-3.3,52.1),(3.4,52),(7.5,49.6)],.64),([(-4,53.5),(1,54.6),(8,53.7),(11.6,50.3)],.47),([(-1,35.9),(4,34.8),(7,36.5),(9,38.1)],.55)]:
 s+=line(bez(*points),w)
paths['swoosh']=s.simplify(.012)-paths['type'].offset(.28)
# Twin seams, evenly distributed along a smooth arc
def seam(t):return np.array([32.9+24*t-3.1*t*t,36.8-38.7*t])
sewing=line([seam(t) for t in np.linspace(0,1,48)],1.18)
for t in np.linspace(0,.865,7):
 p=seam(t)
 sewing+=line([p+[1.73,3.12],p,p+[-3.72,.1]],1.59)
paths['seams']=(sewing+sewing.mirror((1,0))).simplify(.012)^disk(55.15)
x=np.linspace(-48,48,145)
ribbon=poly([*zip(x,-16.65-.00253*x*x),(50,-23.4),(50,-25.4),(45,-31),(45.6,-37.4),(44,-39),*[(i,-34.48-.00235*i*i) for i in np.linspace(43,-43,140)],(-44,-39),(-45.6,-37.4),(-45,-31),(-50,-25.4),(-50,-23.4)])
paths['ribbon']=smooth(ribbon,.42)
paths['panel']=paths['ribbon'].offset(-1.44)
paths['grass']=paths['grass']^poly([(-52,-8),(52,-8),(49,-23),(44,-24),(-44,-24),(-49,-23)])
for k in paths:
 if k.startswith(('Dad','Sydney')):
  s=paths[k]
  paths[k]=trim(smooth(trim(s,.31),.105).offset(.03),.31) if k not in ('Sydney','Dad') else smooth(s,.13)
paths['Sydneyshirt']=choose('Sydneyshirt',lambda x,y,u,v:y<6)
for k in ['message','Love_Sydney_21','speed','flight','flashes','plate','home']:
 paths[k]=smooth(paths[k],.09 if k=='message' else .14).offset(.036)
root=ET.parse('art.svg')
for e in root.getroot():
 s=paths[e.get('id')]
 e.set('d',' '.join('M'+' '.join('%.5f,%.5f'%(u,-v) for u,v in p)+'Z' for p in s.to_polygons()))
ET.register_namespace("", "http://www.w3.org/2000/svg")
root.write('art.svg',encoding='unicode',default_namespace=None)
