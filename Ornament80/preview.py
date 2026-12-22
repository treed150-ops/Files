"""Orthographic exploded view rasterized directly from mesh triangles."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from matplotlib.font_manager import findfont,FontProperties
from design import body,cover,grid,block,H,card,W,tagfit
img=Image.new('RGB',(2000,1500),'#F8F6F0')
draw=ImageDraw.Draw(img)
ink='#163C38'
red='#AE422D'
def label(x,y,t,size=32,c=ink,b=False):
 draw.text((x,y),t,font=ImageFont.truetype(findfont(FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),size),fill=c)
def line(a,b,c=ink,w=3):draw.line((a,b),fill=c,width=w)
def dim(a,b,t,dx,dy):
 line(a,b)
 for x,y in (a,b):line((x-6,y+7),(x+6,y-7))
 label((a[0]+b[0])/2+dx,(a[1]+b[1])/2+dy,t,29,ink,True)
def render():
 out=np.full((2600,2500,3),[248,246,240],dtype='uint8')
 buf=np.full(out.shape[:2],-1e6)
 right=np.array([.8,.6,0])
 eye=np.array([.48,-.64,.6])
 proj=np.array([right,np.cross(right,eye),eye]).T
 for solid,col in [(body,[49,134,114]),(cover.translate((0,0,187)),[62,147,125]),(block(60,card,20,0,-W/2-card/2-tagfit,H/2-10),[255,233,187])]+[(grid[i],[235,149,87]) for i in [0,1,4,5,8,9]]:
  m=solid.simplify(.0001).to_mesh()
  pts=(m.vert_properties[:,:3]@proj)*6.6+[1230,1800,0]
  for tri in m.tri_verts:
   a,b,c=pts[tri]
   n=np.cross(b-a,c-a)
   if n[2]>=-1e-7: continue
   x,y=np.floor(np.minimum(np.minimum(a,b),c)[:2]).astype(int)
   X,Y=np.ceil(np.maximum(np.maximum(a,b),c)[:2]).astype(int)+1
   v,u=np.ogrid[y:Y,x:X]
   s=((u-a[0])*(c[1]-a[1])-(v-a[1])*(c[0]-a[0]))/n[2]
   t=((v-a[1])*(b[0]-a[0])-(u-a[0])*(b[1]-a[1]))/n[2]
   z=a[2]+s*(b[2]-a[2])+t*(c[2]-a[2])
   B=buf[y:Y,x:X]
   ok=(s>=-1e-8)&(t>=-1e-8)&(s+t<=1.0000001)&(z>B)
   B[ok]=z[ok]
   light=.46+.64*max(0,n@np.array([.42,.78,-.46])/np.linalg.norm(n))
   out[y:Y,x:X][ok]=np.clip(light*np.array(col),0,255)
 img.paste(Image.fromarray(out).resize((1250,1300),Image.Resampling.LANCZOS),(10,139))
render()
label(74,40,'Ornament storage   /   80',64,ink,True)
label(1370,74,'02    MEDIUM     •     MILLIMETRES',28,red,True)
line((75,145),(1920,145))
dim((77,1115),(687,1389),'231.6',-65,10)
dim((755,1361),(1215,993),f'{body.bounding_box()[4]-body.bounding_box()[1]:.1f}',20,0)
dim((1190,765),(1190,976),'80',14,-20)
label(74,1422,'Exploded assembly    /    16 cells    /    89 mm closed',32,ink,True)
for y,t,lines in [(213,'01   Universal lid',['12 high  ·  3 engagement','Twin grips below the load surface','Raised grid stiffens the 2.4 skin']),
 (475,'02   Reversible dividers',['222.6 × 69.6 × 1.8  ·  2.2 slots','5 clear below the bearing surface','Use 2, 4 or 6 identical strips']),
 (737,'03   Medium shell',['223.2 clear span  ·  R5 corners','2.4 walls and floor  ·  1.8 ribs','60 × 20 × 1.2 label  ·  0.35 per side'])]:
 label(1300,y,t,39,ink,True)
 for i,l in enumerate(lines):label(1300,y+68+48*i,l,30)
line((1300,994),(1920,994))
label(1300,1034,'Perimeter seat',37,red,True)
def poly(points,col):draw.polygon([(1500+x*37,1295-z*37) for x,z in points],fill=col)
poly([(-2.4,-3),(-2.4,0),(0,0),(0,2.4),(.6,3),(1.8,3),(1.8,0),(0,-1.8),(0,-3)],'#297B69')
poly([(-5,0),(-.8,0),(-.2,.6),(-.2,3),(0,3.2),(0,4.5),(-2.4,4.5),(-2.4,2.4),(-5,2.4)],'#DC874A')
label(1610,1125,'0.20 per side',30,ink,True)
label(1610,1180,'0.6 lead-ins',29)
label(1610,1235,'1.6 flat contact',29)
label(1610,1290,'77 stack pitch',29)
label(1300,1410,'Section enlarged   /   nominal fit',27)
img.save('Assembly.png')
img.resize((800,600)).save('/tmp/check.png')
