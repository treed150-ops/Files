from model import *
import matplotlib.pyplot as pl
from matplotlib.patches import Rectangle,Circle
ink='#202e37';teal='#007a71';pale='#e4eeee'
f=pl.figure(figsize=(15,10));f.text(.05,.925,'01    /    Corner organizer                                      Design review     •     mm',size=24,weight='bold',color=ink)
def axes(rect,x,y):
 a=f.add_axes(rect);a.set(xlim=x,ylim=y,aspect='equal');a.axis('off');return a
def dim(a,p,q,label,off=(0,0)):
 a.annotate('',q,p,arrowprops=dict(arrowstyle='<->',color=teal,lw=1.35,shrinkA=0,shrinkB=0))
 x,y=np.mean([p,q],axis=0)+off
 a.text(x,y,label,color=teal,rotation=degrees(atan2(q[1]-p[1],q[0]-p[0])),ha='center',va='center',size=11,backgroundcolor='white')
def rect(a,x,y,w,h,c=pale):a.add_patch(Rectangle((x,y),w,h,fc=c,ec=ink,lw=.9))
a=axes([.025,.12,.37,.74],(-50,345),(-78,570))
for x in [0,136,272]:
 x=max(20,min(252,x))
 rect(a,x-10,0,20,504)
 for z in (25,255,485):a.add_patch(Circle((x,z+8),2.3,color=teal))
for z in (25,255,485):
 rect(a,0,z-5,272,5,ink)
 for x in [25,113,159,247]:rect(a,x-3,z,6,41)
 rect(a,2,z+41,268,9,ink)
 a.plot([272,311],[z,z],color=teal,lw=.6)
dim(a,(-23,0),(-23,535),'535')
for z in [25,255]:dim(a,(300,z),(300,z+230),'230')
dim(a,(300,485),(300,535),'50',(21,0))
dim(a,(0,-22),(272,-22),'272')
a.text(136,-62,'FRONT    /    deck levels 25 • 255 • 485',ha='center',color=ink,weight='bold')
a=axes([.4,.38,.32,.51],(-39,233),(-40,228))
a.fill(*outline.exterior.xy,fc=pale,ec=ink)
for x,y in holes:a.add_patch(Circle((x,y),2,fc='white',ec=teal,lw=.6))
for x,y in P:a.add_patch(Circle((x,y),10,color=ink))
a.plot(*rail.xy,color=ink,lw=5)
dim(a,(0,-17),(205,-17),'205')
dim(a,(-17,0),(-17,205),'205')
q=20/sqrt(2);dim(a,(d-q,185+q),(185+q,d-q),'272 max')
a.text(161,169,'R209',color=teal)
a=axes([.73,.46,.24,.39],(-19,19),(-12,27))
rect(a,-10,-10,20,5);rect(a,-15,-5,30,5,ink);rect(a,-10,0,20,19)
rect(a,-6.25,0,12.5,16,'white');rect(a,-6,-5,12,20,'#9ed4ce')
a.add_patch(Circle((0,8),2.3,fc='white',ec=ink))
dim(a,(-10,23),(10,23),'Ø20')
dim(a,(14,0),(14,16),'16')
a.text(0,-9,'12 key',ha='center',color=ink)
for x,h,lines in [(.41,'PLAN    /    90° corner',['205 projections along both walls','R20 returns at the two outer ends','Ø4 drains  /  24 grid, selected sites','5 deck + 6 deep × 4 wide ribs']),(.742,'POST    /    section',['15 engagement above deck','Ø4.6 bore at +8 above deck','16 socket depth in post or cap','0.25 trial clearance per side'])]:
 f.text(x,.37,h,weight='bold',color=teal,size=14)
 for i,l in enumerate(lines):f.text(x,.325-i*.04,l,color=ink,size=12)
f.text(.05,.065,'A    /    Proposed geometry for approval          •          Dimension values govern          •          25 to first surface, 20 to deck underside, 14 under ribs',size=12,color=teal)
f.savefig('Dimensions.png',dpi=165)
