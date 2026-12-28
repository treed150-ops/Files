from model import *
path=outer.buffer(-2.5).exterior
dist=sorted(path.project(Point(x,y)) for x,y,a in stands)
for a,b in zip(dist,dist[1:]+[dist[0]+path.length]):
 print('path and chord',round(b-a,1),round(path.interpolate(a).distance(path.interpolate(b%path.length)),1))
