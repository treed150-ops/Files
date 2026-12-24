"""Produce the Blender input meshes in assembly coordinates."""
from locks import *
import tempfile,subprocess
from pathlib import Path
steel='394754'
leaf='237568'
pine='15534D'
amber='FF893B'
cream='F5DCAC'
mint='81B9A1'
def screw():
 return (cyl(2.45,1.65)-M.cylinder(1.2,1.2,circular_segments=6).translate((0,0,.65)))+cyl(1.25,8,-8)
def unit(z=0,turn=0,kind='box',lidabove=False):
 boxmode=kind=='box'
 main=vbody if boxmode else vlid
 out=[(main,leaf if boxmode else mint)]
 if boxmode:out+=[(block(60,card,20,0,-W/2-card/2-tagfit,H/2-10),cream)]
 return [(m.rotate((0,0,turn)).translate((0,0,z)),c) for m,c in out]
def joint(seat,angle=0,turn=0,explode=0):
 out=[]
 for a in sides:
  for i in [0,1]:
   def pos(m,offset):
    return station(m.translate((0,0,offset)),W,seat-pivot+pitch*i,a+turn)
   shift=explode*(2 if i==0 else 1)
   out.extend([(pos(pin(),depth+shift),cream),(pos(screw(),depth+5.1+shift+explode),steel)])
   if not i:out.append((pos(moving(angle),explode),amber))
 return out
def scenes():
 # Local mechanical sections show the real nested shells.
 cut=block(40,67,48,110,0,48)
 section=[(vbody^cut,leaf),(vlid.translate((0,0,77))^cut,mint)]
 for n,a in [('Closed',0),('Open',throw)]:
  yield n,section+joint(77,a)[:5],(116,0,74),(1,.15,.21),72
 bits=[(body,leaf),(vlid.translate((0,0,169)),mint)]
 bits+=[(grid[i].translate((0,0,46)),cream) for i in (0,1,4,5,8,9)]
 bits+=[(pair(pad(),W+26,z),mint) for z in (catch,71)]
 bits+=[(block(60,card,20,0,-147,H/2-10),cream)]
 yield 'Exploded',bits+[(m.translate((0,0,92 if i%5>=3 else 0)),c) for i,(m,c) in enumerate(joint(77,0,0,22))],(0,0,95),(.85,-1,.57),416
 yield 'Stacked',unit()+unit(77)+unit(154,0,'lid')+unit(172,90)+unit(249,90,'lid')+joint(77)+joint(154)+joint(172,0,90)+joint(249,0,90),(0,0,127),(1,-.85,.46),423
 yield 'Retrofit',[(body,leaf),(station(jig(),W,0,90),cream),(pair(pad(),W,71),amber),(pair(pad(),W,catch),amber)],(114,0,40),(1,-.16,.2),118
 yield 'Assembly',unit()+unit(77,0,'lid')+joint(77),(0,0,46),(1,-.85,.53),350
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as td:
  jobs=[]
  for name,items,target,direction,span in scenes():
   job=[]
   for i,(m,color) in enumerate(items):
    q=m.simplify(.0001).to_mesh()
    path=str(Path(td)/(name+str(i)+'.stl'))
    tr.Trimesh(q.vert_properties[:,:3],q.tri_verts).export(path)
    job.append((path,color))
   jobs.append((name,job,target,direction,span))
  path=str(Path(td)/'jobs.json')
  Path(path).write_text(json.dumps(jobs))
  subprocess.run(['blender','-b','-t','2','--factory-startup','-P','render.py','--',path],check=True)
