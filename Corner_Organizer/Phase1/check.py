from model import *
from PIL import Image,ImageDraw
a=tm.load('Fit.stl')
im=Image.new('RGB',(1500,820),'#edf3f2')
draw=ImageDraw.Draw(im)
for t in a.triangles[np.argsort(a.triangles_center[:,2])]:
 if np.cross(t[1]-t[0],t[2]-t[0])[2]<=0:continue
 draw.polygon([(54+12*x,450-12*y) for x,y,z in t],fill='#142330' if 3<max(t[:,2])<3.2 else '#61978e' if max(t[:,2])>10 else '#94b8b4')
im.save('Coupon.png')
pts=np.array(outline.exterior.coords);print(pts.max(0),np.ptp(pts@[1,-1])/sqrt(2))
print('pieces')
for q in a.split():print(q.is_volume,q.euler_number,q.extents,q.volume)
print('area',outline.area,'centroid',outline.centroid)
