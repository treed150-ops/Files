import json
def profile(settings,pal):
 base=json.load(open('P2S.json'))
 n=len(pal)
 settings["filament_self_index"]=[str(i+1) for i in range(n)]
 if n==8:
  for k,v in base.items():
   if isinstance(v,list) and len(v)==4 and len(set(v))==1:
    base[k]=2*v
 settings['filament_settings_id']=['Generic PLA @BBL P2S']*n
 settings['filament_ids']=['GFL99']*n
 settings['inherits_group']=['']*(n+2)
 settings['different_settings_to_system']=['layer_height;initial_layer_print_height;wall_generator;wall_loops;top_shell_layers;bottom_shell_layers;sparse_infill_pattern;sparse_infill_density;outer_wall_speed;top_surface_speed;small_perimeter_speed;enable_support;ironing_type;enable_prime_tower;flush_into_infill;flush_into_support;top_shell_thickness;bottom_shell_thickness']+['']*(n+1)
 settings['flush_volumes_matrix']=[str(0 if a==b else 620 if b in (0,7,1) and a in (2,3,5,6) else 400 if b in (0,7,1) else 300) for a in pal for b in pal]
 settings['flush_volumes_vector']=['150']*(n*2)
 base.update(settings)
 return base
