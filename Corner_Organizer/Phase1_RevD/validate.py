from model import *
from collections import defaultdict
def check(rev):
 data=json.load(open('/tmp/rev'+rev+'.json'))
 items=[]; masses=defaultdict(float); moment=np.zeros(3);full=0; count=0
 for group,v,f,_,__ in data:
  a=tm.Trimesh(v,f,process=False)
  typ=group if group.startswith('p') else group[0]
  solid=a.volume*.00127
  mass=solid*dict(s=.72,p1=.69,p2=.69,p0=.85,c=.88).get(typ,1)
  masses[typ]+=mass;moment+=mass*a.center_mass;full+=solid
  if rev=='C':continue
  o=m.Manifold(m.Mesh(np.array(v,np.float32),np.array(f,np.uint32)))
  lo,hi=a.bounds
  assert a.is_volume and o.status()==m.Error.NoError and len(o.decompose())==1,group
  assert np.max(hi-lo+[16,16,0])<=256
  if group in ['s0','s1','s2','r0','l0','p1']:print(group,(hi-lo).round(3),round(a.volume,2))
  for name,other,l,h in items:
   if np.all(hi>l) and np.all(h>lo):
    count+=1
    overlap=(other^o).volume()
    assert overlap<=.001,(name,group,overlap)
  items.append((group,o,lo,hi))
 if items:print(len(items),'parts',count,'candidate pairs',np.min([a[2] for a in items],0),np.max([a[3] for a in items],0))
 g=sum(masses.values());c=moment/g
 print(rev,'grams',g,'solid',full,dict(masses),'center',c)
 edge=(185+d)/sqrt(2)+12;cg=sum(c[:2])/sqrt(2)
 print('edge',edge,'cg',cg,'tip N',g*.00981*(edge-cg)/(435 if rev=='D' else 535),'500g margin',(g*(edge-cg)+500*(edge-180))/(g+500))
 print('side margin',LineString([P[0],P[1]]).distance(Point(c[:2]))+12)
if __name__=='__main__':
 check('D')
 import os
 if os.path.exists('/tmp/revC.json'):check('C')
 print('span',np.ptp(np.array(outline.exterior.coords)@[1,-1])/sqrt(2))
