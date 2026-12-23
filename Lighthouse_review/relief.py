"""Approval model. XY in reference units, Z in mm."""
import numpy as np, cv2 as cv, random, math
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from math import sin,cos,pi
random.seed(13)
R=random.uniform
scale=8.5
cx,cy=620,646
white,blue,green,red,gray,brown,black,gold=range(8)
palette=np.float32([[249,247,242],[155,201,240],[19,101,43],[221,14,29],[119,120,131],[117,64,35],[34,32,40],[255,194,42]])
def disk(x,y,r):return Point(x,y).buffer(r,48 if r>60 else 16)
def path(w,*p):return LineString(np.reshape(p,(-1,2))).buffer(w/2,6)
def poly(*p):return Polygon(np.reshape(p,(-1,2))).buffer(0)
def oval(x,y,u,v,w):
 a,b=u-x,v-y;l=math.hypot(a,b)
 return Polygon([(x+t*a-b/l*w*s*sin(pi*t)**.77,y+t*b+a/l*w*s*sin(pi*t)**.77) for s in [1,-1] for i in (range(21) if s==1 else range(19,0,-1)) for t in [i/20]]).buffer(2)
def polar(t,r):return cx+r*cos(t),cy+r*sin(t)
parts={}
def use(name):
 global stack
 stack=parts.setdefault(name,[])
def add(p,c,h,r=.42):stack.append((p,c,h,r))
def dot(x,y,r,c,h):add(disk(x,y,r),c,h,min(.94,r/14))
def line(c,h,w,*p):add(path(w,*p),c,h)
def face(c,h,*p):add(poly(*p).buffer(2),c,h)
use('Landscape')
field=disk(cx,cy,472)
add(field,blue,2.6,0)
for i in range(58):
 x,y=R(160,1070),R(224,750)
 if not (596<x<999 and 310<y<471) and math.hypot(x-cx,y-cy)<436 and (x<704 or x>890):
  dot(x,y,R(5.2,9),white,3.42)
for x,y in [(480,308),(557,474),(347,690),(552,317),(946,463),(452,580)]:
 for t in np.arange(3)*pi/3:line(white,3.55,5,x-12*cos(t),y-12*sin(t),x+12*cos(t),y+12*sin(t))
for i in range(24):
 y=779+i*11
 for j in range(6):
  x=R(90,780)
  p=path(R(5,8),x,y,x+52,y+R(-4,4),x+R(90,190),y+R(-3,3))&field
  if p.area>60:add(p,blue,R(3,3.28))
add(path(6,176,770,700,770)&field,white,3.12)
for x,y,w in [(340,893,72),(388,904,90),(424,917,112),(515,930,122),(550,944,155),(630,962,145),(718,981,164),(403,889,195),(508,891,222),(646,917,181),(732,950,197),(842,941,150)]:
 h=min(142,(y-798) if w>=180 else w*.4)
 def rock(a,b):return x+a*w,y-b*h
 p=Polygon([rock(a,b) for a,b in [(0,0),(.22,.59),(.42,.9),(.7,1),(.91,.86),(1,.12),(.7,-.03)]]).buffer(3)
 add(p,gray,3.68)
 for k in range(6):
  u,v=rock(.18+k*.119+R(-.04,.04),R(.01,.22))
  add(oval(u,v,u+w*.21,v-h*R(.51,.8),R(4,9))&p,gray,3.98)
 face(white,4.22,*rock(.14,.41),*rock(.33,.84),*rock(.63,1.06),*rock(.87,.96),*rock(.96,.67),*rock(.74,.74),*rock(.63,.53),*rock(.64,.7),*rock(.4,.39),*rock(.45,.65))
add(poly(270,963,465,1017,615,1002,798,968,950,902,1010,927,850,1110,431,1144)&field,white,3.87)
for x,y,length in [(219,363,207),(178,445,159),(153,539,224)]:
 line(green,3.55,19,x,y,x+length,y+93)
 for i in range(10):
  a=x+length*i/10;b=y+9*i
  for k in [1,0]:
   add(oval(a,b,a+R(21,48),b+R(26,63)+k*16,9),green,3.81)
  line(white,4.24,19,a,b,a+32,b+R(15,38))
 line(white,4.26,25,x,y-5,x+length*.83,y+68)
face(gray,3.4,744,435,853,435,898,797,700,797)
for y in range(473,766,31):
 x=741-(y-435)*.12
 line(gray,3.77,5,x+4,y,799,y-3,1596-x,y)
for x,y,s in [(654,799,1),(580,806,.58)]:
 line(green,3.62,12,x,y,x,y-216*s)
 for i in range(5):
  b=y-i*42*s;w=(74-i*13)*s
  for side in [-1,1]:
   for k in range(4):
    u=x+side*w*k/4;v=b-52*s+10*s*k
    add(oval(u,v,u+side*22*s,v+46*s,10*s),green,3.84)
    line(white,4.23,10*s,u,v,u+side*18*s,v+18*s)
use('Beacon')
for sign in [-1,1]:
 for i in [-1,0,1]:
  line(gold,3.48,6,800+sign*43,392+i*14,800+sign*(186 if sign<0 else 125),392+i*52)
face(black,3.91,717,438,725,397,749,389,749,350,800,310,851,350,851,389,875,397,882,438)
add(box(756,355,844,398),gold,4)
for x in [763,781,819,837]:line(black,4.42,6,x,354,x,399)
dot(800,376,12,white,4.51)
line(black,4.2,8,800,283,800,324)
dot(800,308,11,black,4.6)
for x in [747,775,825,853]:line(black,4.4,6,800,316,x,350)
for y in [404,421]:
 line(white,4.08,12,731,y+4,770,y-3,830,y-3,869,y+4)
for x in range(731,875,23):line(black,4.49,8,x,397,x,432)
line(white,4.61,12,723,443,757,434,844,434,876,443)
use('Cottage')
face(brown,3.53,806,798,806,704,869,668,869,650,950,550,1058,601,1054,799)
for y in range(697,795,16):line(brown,3.92,8,813,y,1040,y)
face(white,4,874,686,875,651,951,561,1034,651,1034,686)
for y in range(606,682,15):
 w=(y-561)*.8
 line(white,4.36,5,951-w,y,951+w,y)
face(white,4.28,850,654,945,541,1049,570,1075,664,1033,658,952,564)
line(brown,4.61,12,856,663,951,557,1042,663)
for x in [840,913,961,1015]:
 add(box(x-20,718,x+20,769),brown,4.26)
 add(box(x-14,724,x+14,763),gold,4.34)
 line(brown,4.76,5,x,723,x,765)
 line(brown,4.76,5,x-15,744,x+15,744)
for x in [811,874,892,989,1043]:line(brown,4.5,10,x,699,x,791)
face(white,4.7,799,710,872,674,1038,669,990,706)
line(brown,4.87,8,801,714,989,710,1038,674)
for y in [781,801]:line(brown,4.58,10,645,y,816,y-2,1012,y+6)
for x in range(646,1015,45):
 line(brown,5,13,x,774,x,809)
 dot(x,774,6,white,5.16)
def bow(x,y,s):
 def pt(a,b):return x+d*a*s,y+b*s
 for d in [-1,1]:
  def ribbon(points,h):
   add(Polygon([pt(*p) for p in points]).buffer(-s*12).buffer(s*14),red,h,.94)
  ribbon([(0,7),(33,15),(109,120),(66,113),(38,138)],5.57)
  ribbon([(0,0),(103,32),(142,56),(119,72),(86,69),(28,31)],5.26)
  ribbon([(6,-14),(70,-63),(105,-74),(133,-67),(147,-41),(142,56),(114,33),(27,23),(0,18)],5.84)
  if s>.5:
   for p,q in [((26,-5),(104,-41)),((20,11),(128,1)),((15,25),(66,103))]:
    add(oval(*pt(*p),*pt(*q),10),red,5.98,.54)
 add(box(x-15*s,y-18*s,x+15*s,y+18*s).buffer(14*s),red,6 if s>.5 else 5.95,.68)
for i in range(4):
 use('Swag'+str(i))
 y=489+85*i;x=741-i*9;end=857+i*10 if i<3 else 798
 line(green,4.63,21,x,y,end,y-(end-x)*.4)
 for u in range(x+9,end,14):
  v=y-(u-x)*.4
  for d in [1,-1]:add(oval(u-7,v,u+10,v+12*d,5),green,4.97)
  if R(0,1)<.75:line(white,5.36,6,u-6,v,u,v-5,u+4,v)
 bow(x,y,.143)
 if i<3:bow(830,y-(830-x)*.4,.173)
use('Door wreath')
for i in range(16):dot(954+27*cos(i*pi/8),639+27*sin(i*pi/8),10,green,5.37)
bow(954,612,.12)
use('Garland')
vine=disk(cx,cy,478)-disk(cx,cy,460)
add(vine,brown,4.48,.69)
for a in [198,229,243,280,300,316,347,26,58,121,160]:
 t=a*pi/180
 def polar2(k,r):return polar(t+k/469,r)
 line(brown,4.48,14,*polar2(-46,467),*polar2(0,500),*polar2(42,535))
 for k,r,b in [(-29,524,-20),(8,540,4),(47,531,29),(46,499,18)]:
  u,v=polar2(k,r)
  line(brown,4.52,12,*polar2(b,500+b*.55),u,v)
  dot(u,v,R(13,17),red,5.2)
for i in range(42):
 t=2*pi*i/42
 if 1.31<t<1.87:continue
 for sign in [-1,1]:
  if sign>0 and i%3==1: continue
  u,v=polar(t,469)
  a,b=polar(t+R(.118,.171),469+sign*R(30,51))
  add(oval(u,v,a,b,R(13,18)),green,4.92,.77)
  line(green,5.28,5,u+.13*(a-u),v+.13*(b-v),u+.84*(a-u),v+.84*(b-v))
bow(620,1072,1)
def footprint(items):return unary_union([p for p,*_ in items]).buffer(.05)
outer=footprint(stack).buffer(15).union(disk(cx,cy,510)).union(disk(620,101,65)).union(path(94,620,108,620,182)).buffer(10).buffer(-10)-disk(620,101,21.25)
N=1290
def raster(items):
 Z=np.zeros((N,N),np.float32);C=np.zeros_like(Z,np.uint8)
 for p,c,h,r in items:
  for g in getattr(p,'geoms',[p]):
   if g.is_empty or g.area<1:continue
   x,y,a,b=np.int32(g.bounds)
   m=np.zeros((b-y+5,a-x+5),np.uint8)
   cv.fillPoly(m,[np.int32(np.array(ring.coords)-[x-2,y-2]) for ring in [g.exterior,*g.interiors]],1)
   sl=np.s_[y-2:b+3,x-2:a+3]
   d=cv.distanceTransform(m,2,5)
   z=h-r*np.maximum(0,1-d/min(19,max(2,d.max())))**2
   Z[sl][m>0]=z[m>0];C[sl][m>0]=c
 return Z,C
def shade(Z,C):
 z=cv.GaussianBlur(Z,(5,5),1.12)
 y,x=np.gradient(z*scale)
 n=np.sqrt(1+x*x+y*y)
 l=(.42*x+.56*y+.72)/n
 ao=np.maximum(0,cv.GaussianBlur(Z,(0,0),6)-Z)
 f=.55+.59*l.clip(0,1)-.34*ao.clip(0,1)
 rgb=palette[C]*f[:,:,None]+(39*((.22*x+.31*y+.925)/n).clip(0,1)**18)[:,:,None]
 rgb[Z==0]=[0,0,0]
 return np.uint8(rgb.clip(1,255))*(Z>0)[:,:,None]
def save(name,img):
 m=(img.max(2)>0).astype('float32')
 bg=np.array([231,225,214])*(1-.33*cv.GaussianBlur(np.roll(m,14,0),(0,0),16)[:,:,None])
 cv.imwrite(name+'.png',np.uint8(np.where(m[:,:,None]>0,img,bg))[:,:,::-1])
def angle(z,c):
 rgb=shade(z,c)
 out=np.zeros_like(rgb)
 for i in range(8,-1,-1):
  y,x=np.where(z>0)
  u=np.int32(635+(x-620)*.94-(y-640)*.25)
  v=np.int32(670+(x-620)*.18+(y-640)*.69-z[y,x]*6.1*(1-i/8))
  out[v,u]=rgb[y,x]*(1 if not i else .62)
 return out
base=[(outer,white,2,.31)]
allitems=base+sum(parts.values(),[])
z,c=raster(allitems)
save('Front',shade(z,c));save('Angled',angle(z,c))
save('Rear',shade(*raster(base))[:,::-1])
canvas=np.zeros((1650,2550,3),np.uint8)
for items,dx,dy in [(base+parts['Landscape'],0,450),(parts['Garland'],1220,-90)]:
 im=angle(*raster(items));y,x=np.where(im.max(2)>0);canvas[y+dy,x+dx]=im[y,x]
for name,x,y in [('Beacon',150,100),('Cottage',630,65),('Door wreath',990,370),('Swag0',150,417),('Swag1',369,417),('Swag2',580,417),('Swag3',811,417)]:
 im=shade(*raster(parts[name]));v,u=np.where(im.max(2)>0)
 canvas[v-v.min()+y,u-u.min()+x]=im[v,u]
save('Exploded',canvas)
for name,s in parts.items():print(name,footprint(s).geom_type)
