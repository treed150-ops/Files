from PIL import Image,ImageDraw
import trimesh as tm,numpy as np
a=tm.load('RailFit.stl')
im=Image.new('RGB',(1464,770),'#edf3f2');draw=ImageDraw.Draw(im)
for t in a.triangles[np.argsort(a.triangles_center[:,2])]:
 if np.cross(t[1]-t[0],t[2]-t[0])[2]<=0:continue
 draw.polygon([(180+12*x,628-12*y) for x,y,z in t],fill='#142330' if 5.6<max(t[:,2])<5.8 or max(t[:,2])>28 else '#20736b' if max(t[:,2])>6 or max(t[:,2])<3 else '#94b8b4')
im.save('RailFit.png')
