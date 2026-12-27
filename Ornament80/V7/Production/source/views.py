"""Render assembled CAD solids. Use from Production/ with Blender 4.3."""
from production import *
pine='226A60';green='2C7E70';mint='91C5AC';gold='F3A444';cream='F6E6C9';dark='10453E';blue='7DBBC1'
def unit(h):
 return [(mounted(plain(h),h),pine),(label_at(h),cream)]+[(g,cream) for g in grid(h,stations[::2])]
def scenes():
 bare=plain(80)
 def R(m,z=0,d=0):
  return m.translate((0,-W/2-d,z)).rotate((0,0,90))
 face=(1,-.19,.23)
 for name,out in [('Locate',0),('DryFit',20),('Bond',0),('Remove',0)]:
  bits=[(bare,pine)]
  if name!='Remove':bits.append((R(jig_wall()),cream))
  if name!='Locate':bits.extend([(R(hinge(),0,out),gold),(R(keeper(),77,out),gold)])
  yield name,bits,(114,0,40),face if not out else (1,-.67,.29),126 if not out else 145
 yield 'Finish',[(bare,pine),(pair(hinge()),dark),(pair(keeper(),77),dark),
    (locking_lid().translate((0,0,77)),mint),(pair(latch(),77),gold),(label_at(80),cream)],(0,0,47),(1,-.69,.52),385
 for h in sizes:
  yield 'Body'+str(h),unit(h),(0,0,h/2),(1,-.7,.59),388
 yield 'Lid',[(locking_lid(),mint),(pair(flip(latch(),78)),gold)],(0,0,6),(1,-.7,.72),396
 bits=[]
 for h,z in [(120,0),(80,117),(30,194)]:
  bits.extend((m.translate((0,0,z)),c) for m,c in unit(h))
  if z:bits.append((pair(latch(),z),gold))
 bits.extend([(locking_lid().translate((0,0,221)),mint),(pair(latch(),221),gold)])
 yield 'Family',bits,(0,0,110),(1,-.77,.47),450
 yield 'Shallow',bits,(115,0,207),(1,-.3,.25),109
if __name__=='__main__':
 for name,items,target,direction,span in scenes():
  if len(sys.argv)>1 and name not in sys.argv[1:]:continue
  data=[]
  for m,c in items:
   q=m.simplify(.0001).to_mesh()
   data.append([q.vert_properties[:,:3].tolist(),q.tri_verts.tolist(),c])
  subprocess.run(['blender','-b','-t','2','--factory-startup','-P','source/render.py'],input=json.dumps([(name,data,target,direction,span)]).encode(),check=True)
