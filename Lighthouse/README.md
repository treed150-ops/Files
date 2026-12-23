# Christmas Lighthouse • P2S assembly guide

![Production relief](Production.png)

Use **Plate_1_Landscape.3mf**, **Plate_2_Architecture.3mf** and **Plate_3_Christmas_Decorations.3mf** in sequence. Open each as a project in Bambu Studio. Each has a local four-slot palette. The master **Christmas_Lighthouse_Ornament.3mf** holds all three plates and eight logical colors for editing. If working from the master, map the four active filament IDs on each plate to your AMS before sending that plate. Print one plate at a time.

| Plate | AMS 1 | AMS 2 | AMS 3 | AMS 4 | Parts after printing |
|---|---|---|---|---|---|
| 1 | White | Light blue | Medium gray | Forest green | Landscape and backing |
| 2 | Brown | Black | Golden yellow | White | Beacon with rays, cottage with fence |
| 3 | Forest green | Christmas red | Brown | White | Border with bow, four tower swags and gable wreath |

Choose opaque PLA. The backing layer under each multicolor insert helps hold it together. Dark colors under yellow or white may show slightly through translucent filament. The ocean and sky use the same spool. Horizontal relief gives the ocean its contrast.

## Before the full print

1. Print **Alignment_Fit_Coupon.stl** as one file containing both shells at 100% scale, flat on textured PEI. Use a 0.4 mm nozzle, 0.20 mm first layer, then 0.12 mm layers. Allow the plate to cool before removal.
2. Place the key round end first in the matching pocket. It should drop in without force. The socket gives 0.20 mm clearance per side. The 1.28 mm key sits 0.68 mm proud in a dry 0.60 mm recess. A 0.12 mm glue film brings it to 0.80 mm. The coupon checks lateral fit. The production pockets also have interior seating lands.
3. If it binds, inspect for first-layer flare and calibrate flow and elephant-foot compensation before reprinting. Avoid resizing an entire insert to fix a local issue. A small scale error accumulates across the wreath.
4. Confirm the P2S 0.4 mm profile and correct AMS colors. Use the actual spool profile if it differs from Generic PLA. Review the first layer, lantern rays, fence, leaves, small bows and color changes in Preview. Keep the prime tower clear of the parts. Recalculate flush volumes if changing materials. Dark to pale transitions need more purge.

## Print settings

| Parameter | Value |
|---|---|
| Plate and orientation | Textured PEI, flat backs down |
| Wall generator and loops | Arachne, 3 |
| Top and bottom shells | 5 and 4 layers |
| Infill | 15% gyroid |
| Outer wall and top speeds | 40 and 35 mm/s |
| Small perimeter speed | 50% |
| Supports, ironing, flush into infill and supports | Off |
| Prime tower | On |
| First and subsequent layers | 0.20 and 0.12 mm |

## Assembly

![Exploded layout](Exploded.png)

Lay the landscape face up on a flat surface. Dry-fit **all** eight inserts before gluing. Remove stray strings and any small burrs. Support the entire wreath as you lift it from the cooled plate. Avoid bending the fence or lantern rays.

1. Seat the beacon above the gray tower. Its longer rays point left. Lower the cottage onto the right shoreline with the fence pointing left.
2. Seat the small green wreath with its red bow at twelve o’clock on the white gable.
3. Fit the four diagonal swags on the gray tower. From top to bottom use Swag0, Swag1, Swag2 and Swag3. They span approximately 17.4, 20.2, 22.5 and 13.1 mm respectively. The shortest one has one bow and ends beside the cottage. On plate 3 the four swags are ordered left to right, followed by the gable wreath.
4. Align the large red bow at six o’clock and match the berry branches to the white outline. Check that the hole remains clear. The vine lies in the outer channel.
5. Lift one assembly at a time. Apply tiny dots of PLA-compatible adhesive in the low areas between the seating lands. Avoid the perimeter and any through openings. Set the insert straight down until seated. Wipe away squeeze-out and leave flat for the adhesive maker’s full cure time. A slow-setting clear adhesive gives time to position the wreath.
6. Inspect the loop, joins and tips. Thread a narrow ribbon through the top opening. Check the bond over a soft surface before hanging. Indoor decorative use only. Keep PLA away from heat.

## Files and editing

- **Production.png** is the shaded production height map. Front, angled, rear and exploded PNGs preserve the approved design views. Those views omit some tolerances and edge thickening.
- **Components/** contains nine monochrome printable STLs. These lie at local Z zero with common XY registration. The assembly elevations in millimeters are in geometry.json under bottom.
- **Colors/** contains the 36 individual material volumes. Import all files with the same part prefix together as one multipart object, retaining their relative coordinates. Base-prefixed volumes are integral foundations. Never print an upper color volume separately.
- **Lighthouse_Ornament_Assembled.stl** is a fused single-color representation of the complete face. Internal glue spaces are filled. Use the plate projects for the multicolor build.
- **Source** uses Python 3.12. Install requirements.txt in a virtual environment. Run coupon.py, build.py, projects.py, check.py and verify.py in that order from this directory. The geometry build uses temporary files in /tmp. Edit the drawing in relief.py, seat heights and clearances in build.py and layouts in projects.py. P2S.json and p2s_profile.py supply project settings. Check the assembly and reslice after any change.
