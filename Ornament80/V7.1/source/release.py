from design71 import *
import shutil
src=Path('../V7/Production')
latchsrc=Path('../V7/V7.1')
def copy(f,k):
 shutil.copyfile(f,'stl/'+k+'.stl')
 load(k)
for h in sizes:
 save('Bottom_'+str(h),base(h))
 copy(src/f'stl/Body{h}.stl','Stackable_'+str(h))
save('Finishing_Lid',cap.rotate((180,0,0)))
copy(src/'stl/Universal_Lid.stl','Universal_Lid')
copy(latchsrc/'Latch_V7.1.stl','Smooth_S')
for code in ['06','04']:
 small=code=='04'
 nozzle,line,dz,skins=('0.4','0.42','0.2','6') if small else ('0.6','0.6','0.3','4')
 for k,m in parts.items():
  pet=k=='Smooth_S'
  cfg=json.loads((src/('source/PETG.json' if pet else 'source/Shell.json')).read_text().replace('0.6 nozzle',nozzle+' nozzle').replace('0.30mm','0.20mm' if small else '0.30mm'))
  for field in cfg:
   if field.endswith('line_width'):cfg[field]=line
  cfg.update(printer_variant=nozzle,nozzle_diameter=[nozzle],layer_height=dz,initial_layer_print_height=dz,top_shell_layers=skins,bottom_shell_layers=skins,support_top_z_distance=dz,support_bottom_z_distance=dz)
  if pet and small:cfg['wall_loops']='4'
  if not pet:cfg.update(support_base_pattern_spacing='1.6',support_interface_top_layers='3',support_on_build_plate_only='0',support_expansion='0',support_initial_layer_expansion='1.5')
  if k=='Finishing_Lid':cfg['sparse_infill_density']='12%'
  profile='source/'+('PETG' if pet else 'Finish' if k=='Finishing_Lid' else 'PLA')+code+'.json'
  Path(profile).write_text(json.dumps(cfg,indent=2)+'\n')
  model=m
  if k.startswith('Stackable') or k=='Universal_Lid':
   # Continuous disposable pads. Automatic supports grow from the pads.
   dy=0 if k=='Universal_Lid' else -(plain(int(k.split('_')[1])).bounding_box()[1]+115.8)/2
   pads=pair(block(43,8,2*float(dz),0,-4.9)).translate((0,dy,0))
   model=tr.util.concatenate([m,mesh(pads)])
  for count in ([2,6] if pet else [1]):
   name=('PETG_Smooth_S_'+str(count)+'x' if pet else 'PLA_'+k)
   layout=[(k,128,128)] if not pet else [(k,x,y) for x in ([96,160] if count==2 else [64,128,192]) for y in ([128] if count==2 else [104,152])]
   projects({k:model},[(name,layout)],'plates/'+code+'/'+name,profile)
   if Path('/tmp/slice71').exists():
    tr.util.concatenate([model.copy().apply_translation([x-128,y-128,0]) for _,x,y in layout]).export('/tmp/slice71/'+code+name+'.stl')
