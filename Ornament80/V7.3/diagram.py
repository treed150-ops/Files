from test73 import *
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
ink='#113f3c';gold='#efa84d';red='#ac403b';paper='#faf8f3'
fig=plt.figure(figsize=(13,9),facecolor=paper)
def text(x,y,t,size,b=False):
 fig.text(x,y,t,fontsize=size,color=ink,weight='bold' if b else 'normal')
text(.04,.935,'Ornament80   /   V7.3 locking reach',22,True)
text(.04,.891,'Center sections at the same scale. Wall to the left, latch exterior to the right. Dashed line shows the V7.2 nose height.',11)
fig.legend(handles=[Patch(color=red,label='Catch'),Patch(color=gold,label='PLA latch')],loc='upper right',bbox_to_anchor=(.96,.97),frameon=False,ncol=2)
for i,(s,t) in enumerate(cases.items()):
 x=.036+i*.318
 text(x,.823,f'{s}    +{t:.2f} mm',16,True)
 for j,angle in enumerate([8.5,0]):
  ax=fig.add_axes([x,.51-.371*j,.298,.29])
  ax.set_aspect('equal');ax.axis('off')
  ax.set_xlim(3.9,10.8);ax.set_ylim(-8.65,-3.95)
  for m,color in [(keeper(),red),(flip(variant(t),angle),gold)]:
   for v in mesh(m).section([1,0,0],[0,0,0]).discrete:
    ax.fill(-v[:,1],v[:,2],color=color,ec=ink,lw=1)
  if j==0:
   ax.text(4,-8.26,'Approach   /   8.5°',fontsize=11,color=ink)
  else:
   ax.plot([4.15,5.46],[-5.08]*2,'--',lw=1,color=ink)
   ax.plot([4.15,5.42],[-5.08-t]*2,lw=.95,color=ink)
   ax.annotate('',(4.45,-5.08),(4.45,-5.08-t),arrowprops=dict(arrowstyle='<->',color=ink,shrinkA=0,shrinkB=0,mutation_scale=7))
   ax.annotate('Shoulder',(5.85,-5.23),(4.05,-7.58),arrowprops=dict(arrowstyle='->',color=ink),fontsize=10,color=ink)
   ax.text(4,-8.26,'Seated   /   0°',fontsize=11,color=ink)
 text(x,.452,['Snap contact at 8.5°','Clear at 8.5°','Clear at 8.5°'][i],11,True)
text(.04,.083,'The rounded shoulder retains the catch. All three leading tips have the same 2.85 mm inward projection.',12,True)
text(.04,.041,'Nominal rigid geometry. Overlap during the snap indicates where the latch must flex. Installed play depends on the printed parts.',10)
fig.savefig('Engagement.png',dpi=180)
