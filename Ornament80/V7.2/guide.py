from test72 import *
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
fig=plt.figure(figsize=(12,5.8),facecolor='#f7f6f0')
ink='#113e39'
fig.text(.047,.898,'Ornament80   /   PLA clip trials',fontsize=21,weight='bold',color=ink)
fig.text(.818,.905,'V7.2    •    TEST',fontsize=13,color='#9d4514',weight='bold')
fig.text(.05,.823,'Front view of plate order    /    5.04 mm bore    /    4.66 mm axle    /    Clip section at X = 15.3 mm',fontsize=12,color=ink)
for i,(s,t) in enumerate(cases.items()):
 ax=fig.add_axes([.043+i*.315,.255,.29,.51])
 ax.set_aspect('equal');ax.axis('off');ax.set_xlim(-5,5);ax.set_ylim(-5,4.5)
 for poly in variant(t).rotate((0,-90,0)).slice(15.3).to_polygons():
  ax.fill(poly[:,1]+P,-poly[:,0]-Z,color='#197267')
 ax.add_patch(Circle((0,0),2.33,facecolor='#e9c086',edgecolor='#aa5b22'))
 ax.text(0,0,'Ø 4.66',ha='center',va='center',weight='bold',color=ink)
 for z in [-t/2,t/2]:ax.plot([1.72,4.6],[z,z],color='#9a4514',lw=1)
 ax.annotate('',xy=(4.26,t/2),xytext=(4.26,-t/2),arrowprops=dict(arrowstyle='<->',lw=1.5,color='#9a4514'))
 ax.text(4,0,f'{t:.2f}',rotation=90,va='center',ha='right',color='#9a4514',weight='bold')
 x=.188+i*.315
 fig.text(x,.195,f'{s}   {t:.2f} mm',ha='center',fontsize=17,color=ink,weight='bold')
 fig.text(x,.139,f'{(4.66-t)/2:.2f} mm nominal spread per jaw',ha='center',fontsize=11,color=ink)
fig.text(.05,.046,'Keep the loose tags with the parts. Start with C for the least spread. Check retention before cycling.',fontsize=12,color=ink)
fig.savefig('Clip_trials.png',dpi=160)
