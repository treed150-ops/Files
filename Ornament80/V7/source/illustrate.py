from coupon import *
jobs=[]
lower=wall_piece('BASE'); upper=wall_piece('BOX'); cap=wall_piece('LID')
pine='207363';mint='90CEAD';orange='F5A134'
def scene(name,items,target,direction,span):
 data=[]
 for m,c in items:
  q=m.simplify(.0001).to_mesh()
  data.append([q.vert_properties[:,:3].tolist(),q.tri_verts.tolist(),c])
 jobs.append((name,data,target,direction,span))
front=(.48,-1,.43)
g=paddle('S')
scene('Identify',[(paddle(n).rotate((0,0,180)).translate((i*42,0,0)),orange) for i,n in enumerate(variants,-1)],(0,6,0),(.01,-1,.18),134)
scene('Seat',[(upper,pine),(g.translate((0,-16,0)),orange)],(0,-9,3),(1.2,-1,.62),78)
scene('Align',[(upper,mint),(flip(g,78),orange),(lower.translate((0,0,-10)),pine)],(0,-5,-4),front,83)
scene('ClosedTest',[(upper,mint),(g,orange),(lower,pine)],(0,-4,0),front,80)
scene('Release',[(upper,mint),(flip(g,28),orange),(lower,pine)],(0,-4,0),(.9,-1,.22),78)
scene('Swap',[(cap,mint),(flip(g,78),orange),(lower,pine)],(0,-5,0),(-.53,-1,.45),82)
subprocess.run(['blender','-b','-t','2','--factory-startup','-P','source/render.py'],input=json.dumps(jobs).encode(),check=True)
