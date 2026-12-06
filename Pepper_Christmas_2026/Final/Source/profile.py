"""Embed a production profile from Bambu Studio's P2S 0.2 mm presets."""
import json
from pathlib import Path
import sys

MACHINE = "Bambu Lab P2S 0.2 nozzle"
PROCESS = "0.08mm High Quality @BBL P2S 0.2 nozzle"
FILAMENT = "Generic PLA @BBL P2S 0.2 nozzle"
META = {"name","inherits","type","setting_id","from","instantiation","description",
        "include","compatible_printers","compatible_prints"}


def resolve(profiles,category,name):
    if not name:
        return {}
    data=json.loads((profiles/category/(name+".json")).read_text())
    out=resolve(profiles,category,data.get("inherits"))
    for template in data.get("include",[]):
        out.update(resolve(profiles,category,template))
    out.update({k:v for k,v in data.items() if k not in META})
    return out


def make(profiles,existing):
    # Use a fully materialized Bambu project for keys unrelated to these
    # presets. Replace process, machine and filament keys with native 0.2 values.
    settings=json.loads(existing.read_text())
    settings.update(resolve(profiles,"machine",MACHINE))
    settings.update(resolve(profiles,"process",PROCESS))
    material=resolve(profiles,"filament",FILAMENT)
    for key,value in material.items():
        if isinstance(value,list) and len(value)==1:
            settings[key]=value*4
        elif not isinstance(value,list) or key not in settings:
            settings[key]=value
    settings.update({
        "printer_settings_id":MACHINE,
        "print_settings_id":PROCESS,
        "default_print_profile":PROCESS,
        "filament_settings_id":[FILAMENT]*4,
        "filament_ids":["GFL99"]*4,
        "filament_colour":["#FFFFFF","#0F0F10","#E00016","#003F16"],
        "filament_multi_colour":[""]*4,
        "initial_layer_print_height":"0.08",
        "layer_height":"0.08",
        "enable_support":"0",
        "wall_generator":"arachne",
        "enable_prime_tower":"1",
        "brim_type":"no_brim",
        "top_shell_layers":"5",
        "bottom_shell_layers":"5",
        "sparse_infill_density":"25%",
        "wall_loops":"3",
        "curr_bed_type":"Textured PEI Plate",
        "wipe_tower_x":["29"]*3,"wipe_tower_y":["192"]*3,
    })
    return settings

if __name__=="__main__":
    p,template,out=map(Path,sys.argv[1:])
    out.write_text(json.dumps(make(p,template),indent=2)+"\n")
