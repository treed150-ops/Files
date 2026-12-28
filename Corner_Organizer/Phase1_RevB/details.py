from model import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
f=plt.figure(figsize=(13,6),facecolor='#f0f5f4')
ink='#172b33';teal='#007f71';light='#a5dbcf'
def pane(l,b,title,xlim,ylim):
 a=f.add_axes([l,.12,b,.68]);a.set(xlim=xlim,ylim=ylim,aspect='equal');a.axis('off')
 f.text(l,.84,title,color=teal,weight='bold',size=13)
 return a
f.text(.04,.92,'B    /    Rail attachments                                              Section and plan   •   mm',color=ink,weight='bold',size=19)
a=pane(.04,.29,'01    Post guide',(163,209),(-2,44))
a.fill(*outer.exterior.xy,color=ink)
a.fill(*band.interiors[0].xy,color='#f0f5f4')
a.fill(*disk(185,d,10).exterior.xy,color=teal)
a.text(185,d,'Ø20',ha='center',va='center',color='white',weight='bold')
a.text(165,40,'0.55 nominal',color=ink,backgroundcolor='white')
a.annotate('',(195.1,23),(182,39),arrowprops={'arrowstyle':'->','color':ink})
a=pane(.37,.29,'02    Through the deck',(-12,12),(-12,12))
def rect(x,y,w,h,c):a.add_patch(Rectangle((x,y),w,h,fc=c))
rect(-2.9,4,5.8,10,ink)
a.fill([-4.25,4.25,4.25,2.9,-2.9,-4.25],[0,0,2,5,5,2],color=ink)
for x in [-12,2.75]:rect(x,-5,9.25,5,light)
rect(-2.5,-5.25,5,5.25,ink);rect(-1.75,-7.6,3.5,2.36,ink);rect(-2.5,-9.1,5,1.5,ink)
rect(-7,-7.4,5.05,2,teal);rect(1.95,-7.4,1.85,2,teal)
a.text(-11,-3,'5 deck',color=ink);a.text(4,-7,'clip',color=teal)
a.text(3.4,8,'Ø5.8',color=ink)
a=pane(.70,.26,'03    Clip from below',(-12,12),(-12,12))
clip=box(-7,-4,3.8,4).buffer(-1).buffer(1).difference(disk(0,0,1.95).union(box(0,-1.65,5,1.65)))
a.fill(*clip.exterior.xy,color=teal)
a.fill(*disk(0,0,1.75).exterior.xy,color=ink)
a.annotate('',(8,-7),(-7,-7),arrowprops={'arrowstyle':'->','color':ink,'lw':2})
a.text(-7,-9,'Toward rim',color=ink)
for x,label in [(.04,'Guide faces the outer post.'),(.37,'The stud passes through a Ø5.5 hole.'),(.70,'Slide into the neck to retain.')]:f.text(x,.075,label,size=11,color=ink)
f.savefig('Details.png',dpi=155)
