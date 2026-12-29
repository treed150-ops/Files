# Reference filament usage

PrusaSlicer 2.9.2 G-code per plate, including support, pads and any brim. Use Bambu Studio's own sliced totals for your printer. Different support algorithms, printer calibration lines, purge, flow settings and spool densities can change consumption. These are reference estimates, not Bambu Studio slice results.

| Plate | 0.4 mm (g) | 0.6 mm (g) | 0.4 / 0.6 edge margin (mm) |
|---|---:|---:|---:|
| PLA_Bottom_30 | 237.09 | 239.32 | 2.44 / 3.30 |
| PLA_Bottom_80 | 383.04 | 384.80 | 2.44 / 3.30 |
| PLA_Bottom_120 | 500.48 | 502.32 | 2.44 / 3.30 |
| PLA_Stackable_30 | 239.70 | 241.89 | 5.26 / 5.40 |
| PLA_Stackable_80 | 385.53 | 387.40 | 5.26 / 5.40 |
| PLA_Stackable_120 | 502.98 | 504.93 | 5.26 / 5.40 |
| PLA_Finishing_Lid | 218.86 | 226.13 | 5.64 / 5.87 |
| PLA_Universal_Lid | 190.98 | 191.35 | 2.44 / 3.30 |
| PETG_Smooth_S_2x | 6.14 | 6.79 | 73.23 / 73.43 |
| PETG_Smooth_S_6x | 18.38 | 20.69 | 41.59 / 40.03 |

## Method

Combined meshes exported at the project placements with the same copies and sacrificial geometry. Used 1.75 mm filament, PLA 1.24 g/cm³ and PETG 1.27 g/cm³. Settings in source/estimate.sh approximate the Bambu projects. Grams come from the slicer filament-used field. Edge margins measure the nearest extrusion centerline endpoint for linear XY extrusion moves, including generated support, against a 256 mm square. These margins exclude printer-specific startup paths. The model-only report is in Validation.txt.

## Rail support checks

The reference slices below contain generated support beneath both axle ends at each opposing rail. A positive support path check does not measure adhesion or ease of removal.

* 04PLA_Finishing_Lid 4 of 4 axle ends
* 04PLA_Stackable_120 4 of 4 axle ends
* 04PLA_Stackable_30 4 of 4 axle ends
* 04PLA_Stackable_80 4 of 4 axle ends
* 04PLA_Universal_Lid 4 of 4 axle ends
* 06PLA_Finishing_Lid 4 of 4 axle ends
* 06PLA_Stackable_120 4 of 4 axle ends
* 06PLA_Stackable_30 4 of 4 axle ends
* 06PLA_Stackable_80 4 of 4 axle ends
* 06PLA_Universal_Lid 4 of 4 axle ends
