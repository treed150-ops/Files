import json,os
from pathlib import Path
root=Path(os.getenv('BBL','/tmp/squashfs-root/resources/profiles/BBL'))
def read(group,name):
 d=json.loads((root/group/(name+'.json')).read_text())
 p=read(group,d['inherits']) if d.get('inherits') else {}
 for inc in d.get('include',[]):p.update(read(group,inc))
 p.update(d)
 return {k:v for k,v in p.items() if k not in ('inherits','include','type','name','from','setting_id','instantiation','description','compatible_printers','compatible_prints')}
def settings():
 p=read('machine','Bambu Lab P2S 0.6 nozzle')
 p.update(read('process','0.24mm Balanced Quality @BBL P2S 0.6 nozzle'))
 p.update(read('filament','Generic PETG @BBL P2S'))
 return p
if __name__=='__main__':
 p=settings()
 print(len(p),len(p['machine_start_gcode']),p['line_width'],p['nozzle_temperature'],p['textured_plate_temp'])
