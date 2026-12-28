from model import *
data=json.load(open('/tmp/revC.json'))
items=[]
for group,v,f,_,__ in data:
 o=m.Manifold(m.Mesh(np.array(v,np.float32),np.array(f,np.uint32)))
 assert o.status()==m.Error.NoError,group
 lo,hi=np.array(o.bounding_box()).reshape(2,3)
 if group[0] in 'rsl':
  print(group,'bounds',lo.round(3),hi.round(3))
  assert np.max(hi-lo+[16,16,0])<=256
 for name,other,l,h in items:
  if np.all(hi>l) and np.all(h>lo) and ('l' in (name[0],group[0]) or 'r' in (name[0],group[0]) or 'u' in (name[0],group[0])):
   overlap=(other^o).volume()
   if overlap>.001:print('overlap',name,group,overlap)
 items.append((group,o,lo,hi))
print('overall',np.min([a[2] for a in items],0),np.max([a[3] for a in items],0))
print('deck span',np.ptp(np.array(outline.exterior.coords)@[1,-1])/sqrt(2))
