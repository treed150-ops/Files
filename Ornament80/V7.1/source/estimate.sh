#!/bin/bash
# Run in the scratch folder populated by release.py. Estimation only.
set -e
for f in *.stl; do
 n=0.6; w=0.60; h=0.30; s=4; p=3; d=1.24; fill=15; pattern=gyroid; brim=0; angle=32; il=3; spacing=1.6
 if [[ $f == 04* ]]; then n=0.4; w=0.42; h=0.20; s=6; fi
 if [[ $f == *Finishing* ]]; then fill=12; fi
 if [[ $f == *PETG* ]]; then
 d=1.27; fill=100; pattern=rectilinear; brim=4; angle=37; il=2; spacing=2.5
 if [[ $n == 0.4 ]];then p=4;fi
 fi
 prusa-slicer --threads 3 --export-gcode --output "$f.gcode" --center 128,128 --bed-shape 0x0,256x0,256x256,0x256 --filament-diameter 1.75 --filament-density "$d" --nozzle-diameter "$n" --layer-height "$h" --first-layer-height "$h" --external-perimeter-extrusion-width "$w" --first-layer-extrusion-width "$w" --extrusion-width "$w" --fill-density "$fill%" --fill-pattern "$pattern" --perimeters "$p" --solid-layers "$s" --skirts 0 --brim-width "$brim" --support-material --support-material-spacing "$spacing" --support-material-interface-layers "$il" --support-material-contact-distance "$h" --support-material-xy-spacing 0.4 --support-material-threshold "$angle" "$f" >"$f.log" 2>&1 || { tail "$f.log";exit 1; }
 echo "$f" $(grep '^; filament used \[g\]' "$f.gcode")
done
