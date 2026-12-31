from matplotlib import pyplot as plt
from matplotlib.patches import Circle,Rectangle
fig=plt.figure(figsize=(12,5),facecolor='#f4f6f4')
a=fig.add_axes([.035,.06,.54,.8]);a.set(aspect='equal',xlim=(-3,78),ylim=(-10,39));a.axis('off')
ink='#192b33';teal='#08796e'
a.add_patch(Rectangle((0,-4),76,4,color='#ccd7d7'))
a.add_patch(Rectangle((8,0),62,6,color=teal))
a.add_patch(Rectangle((9,3),16,15,color=teal))
for r,c in [(14,teal),(10.4,'white'),(10,ink)]:a.add_patch(Circle((17,17),r,color=c))
for x in [40,61]:
 a.add_patch(Rectangle((x-2.6,0),5.2,6,color='#f4f6f4'))
 a.annotate('',(x,-3),(x,13),arrowprops={'arrowstyle':'->','color':ink,'lw':2})
a.text(17,17,'Post',color='white',ha='center',va='center')
a.text(50,16,'21 mm centers',ha='center',color=ink)
a.text(8,-8,'Wall face',color=ink)
fig.text(.05,.89,'REAR COLLAR    /    Top view',weight='bold',size=16,color=teal)
fig.text(.60,.8,'Installation order',size=16,weight='bold',color=ink)
for i,s in enumerate(['Slide over the rear post before\ninstalling the top shelf.','The rear post center sits 17 mm\nfrom both wall faces.','At the reference position the holes\nare 339 mm above the counter.','Mark through both Ø5.2 holes.\nUse fasteners suited to the wall.']):
 fig.text(.60,.66-.17*i,str(i+1)+'    '+s.replace('\n','\n      '),size=12,color=ink)
fig.savefig('Guide/Wall.png',dpi=150)
