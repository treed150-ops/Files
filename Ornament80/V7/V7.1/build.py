from production import *
key='Latch_V7.1'
# approved.latch() is the S without coupon lettering. Restore the planar face
# and extend the original radiused thumb pad to its former rib crests.
p=latch()+block(21,1,4.2,0,-10,-2.35)+rect(13.6,2.8,10.22,-10.55,1.35,1.69)
def mesh(m):
 q=m.simplify(.00005).to_mesh()
 return tr.Trimesh(q.vert_properties[:,:3],q.tri_verts)
def build():
 a=mesh(p.rotate((45,0,0)))
 a.apply_translation(-a.bounds.mean(axis=0))
 a.apply_translation([0,0,a.extents[2]/2])
 a.export(key+'.stl')
 a=tr.load(key+'.stl')
 cfg=json.loads(Path('../Production/source/PETG.json').read_text().replace('0.6 nozzle','0.4 nozzle').replace('0.30mm','0.20mm'))
 for k in cfg:
  if k.endswith('line_width'):cfg[k]='0.42'
 cfg.update(nozzle_diameter=['0.4'],printer_variant='0.4',layer_height='0.2',initial_layer_print_height='0.2',support_top_z_distance='0.2',support_bottom_z_distance='0.2',wall_loops='4')
 Path('PETG.json').write_text(json.dumps(cfg,indent=2)+'\n')
 for n,xs,ys in [(2,[96,160],[128]),(6,[64,128,192],[104,152])]:
  projects({key:a},[(str(n)+' smooth PETG latches',[(key,x,y) for y in ys for x in xs])],f'PETG_{n}x_V7.1','PETG.json')
if __name__=='__main__':
 build()
 if 'render' in sys.argv:
  q=mesh(p)
  for name,d in [('Front',[0,-1,0]),('Rear',[0,1,0]),('Angled',[.76,-1,.55])]:
   scene=[name,[[q.vertices.tolist(),q.faces.tolist(),'E78935']],[0,-7.5,-1],d,46]
   subprocess.run(['blender','-b','-t','4','--factory-startup','-P','../Production/source/render.py'],input=json.dumps([scene]).encode(),check=True)
