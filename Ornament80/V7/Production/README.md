# Ornament80 V7 | Standard latch

**Lid revision.** Both internal pinch handles and their textured ridges have been removed. The 2.4 mm deck, four reinforcement ribs, rim, rails and catches are unchanged. Estimated savings are 2.29 g PLA per lid.

**Start with the [illustrated V4 installation guide](Retrofit.md).** Projects 01–03 complete an existing medium box. The retrofit ZIP contains those projects and their individual meshes. The production ZIP includes the entire range, source and validation. All dimensions are in mm.

![CAD views of the three bodies and lid](Range.png)

## Physical approval record

| Coupon | User's initial physical results |
|---|---|
| L | All five tests passed |
| S | All five passed, preferred fit and feel, selected for production |
| T | Failed rotation, box locking, lid locking and release |

The replaceable PETG paddle is the original S STL, byte for byte. Width 38, bore 5.04, PLA axle 4.66, throat 4.16. Diametral running clearance is 0.38. The throat must spread 0.50 during installation. Use no separate pins or screws.

**Pending physical tests** include full-size assembly and finger access, adhesive strength, long-term retention, creep and repeated cycling. No verified load rating. Support the base when moving a stack.

## Build and stack

Use the [P2S settings and installation steps](Retrofit.md). For new boxes choose one plate from project 04, using the lid's PLA shell settings. No glued parts are needed on these bodies. Check first-layer adhesion across the full span and inspect support under the elevated hooks, label pocket and axles, especially on the tall body. Check finished height and rim seating after layer rounding. Print project 05 flat in PLA with 100% fill and supports off.

* Fit one pair from project 03 to the **upper** module at every joint. Leave the bottom module's rails bare. Seat the plug before closing both paddles onto the lower catches. Keep body labels facing the same direction or opposite. Each joint can be released separately.
* The lid's lower rails go over the side catches. Its upper catches are on the other two faces. To stack through a lid, turn the next box a quarter turn relative to the box below the lid. The lid adds 9 to stack height. Each body adds its height less 3. Allow room outside the installed paddles for opening.
* Number the five divider stations from one edge. For four cells use station 3 on each axis, for nine use 2 and 4, for sixteen use 1, 3 and 5. Choose different subsets for mixed sizes. Place the first parallel strips slots up and lower the perpendicular strips slots down. Delete unused copies before slicing.
* Slide the 60 × 20 × 1.2 card in before stacking. The shallow pocket moves 2.1 outward with its card base at 9.6 above the bed so the same card clears the rim.

![Stacked system](images/Family.png)

## Plate schedule and estimates

All estimates are **unsliced**. Values are per plate. Repeat only the plates needed.

| Project | Plate | Parts | g | minutes |
|---|---|---|---:|---:|
| 01 PLA | 1 | Jig and four mounts | 11.04 | 27–43 |
| 02 PLA | 1 | Universal lid | 189.49 | 238–370 |
| 03 PETG | 1 | Two S paddles | 3.48 | 15–24 |
| 04 PLA | 1 | Medium | 374.48 | 464–725 |
| 04 PLA | 2 | Shallow | 240.00 | 299–467 |
| 04 PLA | 3 | Deep | 484.98 | 599–937 |
| 05 PLA | 1 | Six shallow strips | 57.52 | 70–103 |
| 05 PLA | 2–3 | Three medium strips each | 101.16 | 119–176 |
| 05 PLA | 4–6 | Two deep strips each | 106.40 | 125–185 |
| 05 PLA | 7 | One card | 1.79 | 8–9 |

Solid CAD volume × 1.24 g/cm³ PLA or 1.27 PETG. Time assumes six minutes setup per plate plus effective flow in mm³/s of 7–11 for shells, 4–7 for mounts, 2.5–5 for paddles and 8–12 for flat parts. Infill voids, supports, brim and purge are excluded. Use Bambu Studio Preview for actual toolpaths and revised totals.

## Digital validation

[Detailed run log](Validation.txt) · [Individual meshes](stl) · [Plate projects](plates) · [Source](source)

All 12 meshes passed single-volume watertight checks. All 13 plate layouts passed STL triangle, placement, spacing and 256³ build-volume checks. These checks read the saved 3MF files directly. Bambu Studio import and slicing remain untested. Integrated hardware extends beyond the original 235 footprint. Bodies measure 244.86 × 232.90 (235 on shallow) × nominal height. Lid measures 244.86 × 242.90 × 12. Minimum centered model margin is 5.57 before supports.

V4 retains 2.4 walls and base, R5 exterior corners, 1.8 ribs and dividers, 3 engagement and 0.6 lead-in. Per-side clearances are 0.20 stacking, 0.10 lid, 0.20 divider mounts, 0.20 intersections and 0.35 label. Medium divider and blank card match the V4 archive exactly. Divider heights 19.8, 69.6 and 109.8 leave 4.8, 5.0 and 4.8 below the seated module. The checker tested the retrofit against the archived body, jig removal, mating combinations, label and divider clearances, and the rotated joint above a lid.

![Finger reach at 27 mm pitch](Access.png)

**Release the upper seam first on shallow stacks.** At 27 pitch, sampled 0–90° motion in 2° steps left 2.615 vertical clearance between adjacent paddle sweeps. A 16 diameter spherical fingertip clears with the lower latch closed. At 78° open the lower latch blocks that approach. Reclose it first. A 9 × 2 reach probe still clears at 60°, 78° and 90°. These geometric checks allow the intended elastic snap contact and cannot establish comfort or force.

## Rebuild

From this directory install source/requirements.txt in a Python environment. Retain stl/Paddle_S.stl, stl/Divider80.stl and stl/Label.stl as immutable inputs. Run `python3 source/production.py` then `python3 source/verify.py`. The archive comparison runs when ../../archive/Ornament80_V4.zip is present in the repository. The views and render scripts provide the Blender scenes. Run `python3 source/guides.py` to assemble the illustrated sheets from the PNGs.
