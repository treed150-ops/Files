# Corner organizer  /  Phase 1

**Design A · Black PETG · Visual review and fit trial only**

| Angled | Product scale |
|---|---|
| ![Angle](Angle.jpg) | ![Stocked](Stocked.jpg) |
| Front | Rear |
| ![Front](Front.jpg) | ![Rear](Rear.jpg) |
| Plan | Underside |
| ![Top](Top.jpg) | ![Base](Base.jpg) |
| Assembly order | Upper joint, separated |
| ![Exploded](Exploded.jpg) | ![Joint](Joint.jpg) |

## Dimensions for approval

![Dimensioned drawing](Dimensions.png)

- **Wall fit.** Two uninterrupted 205 mm legs meeting at 90° would span 289.91 mm. This proposal measures each 205 from the virtual corner to the farthest point parallel to that wall. Straight contact runs from 4 to 185 mm along each wall. The R20 ends give a maximum span of 272 perpendicular to the corner bisector. The R209 center arc and short tangent transitions approximate the photograph. Its center projects about 60 mm beyond the line between the two widest points. If 272 was measured at specific rail ends, mark those points before approval.
- **Height.** Deck tops sit at 25, 255 and 485. The 50 high rail gives 535 overall, 176.2 below the available height. A bottle on top has 226.2 mm of headroom. The lower tiers have 219 beneath the ribs. Allow extra space to lift a bottle over the rail.
- **Print envelope.** Align walls with the bed axes. An 8 mm outer brim brings the shelf to 221 × 221 on a 256 square bed. The nominal 225 shoulder-to-shoulder post plus its 20 key is 245 long. Print the deck face down and the separate rail upside down. The post will need an orientation and strength trial, especially at the key root.

## How the parts go together

![Rail fastening section](Rail.svg)

1. Start with three flared feet on a level counter. Each has a 20 mm shoulder height and a chamfered square key. Lower an identical deck onto the three shoulders.
2. Slide the sockets of three Ø20 posts over the protruding keys. Each 12 mm key passes through 5 mm of deck and projects 15 into a 16 deep socket. Align bores and insert transverse pins. The square flats resist twist. Pins resist lift. Repeat with the second deck and three more posts. Finish the third deck with three caps. Assemble away from the walls to access pins.
3. Each separate 6 × 9 curved guard has four uprights. Proposed fastening uses through-studs with a groove below the deck and removable U-clips inserted from underneath. Local rib relief, stud grooves, clips and captive pin ends are still to be detailed. The renders show mounting bosses and plain pins. The long gauge pin is for handling during testing.
4. For cleaning, empty the shelves, release the clips, lift off rails, then withdraw pins and lift the layers off from the top down. Verify pull-out and repeated removal on prototypes before use.

## Print Fit.stl first

![Coupon plan with clearances per side](Coupon.png)

Import as millimeters at 100%. Keep the three loose pieces in the supplied orientation. The raised digits are the same color as the body. The diagram adds contrast. The gauge bar prints on a flat.

- P2S, textured PEI, dry black PETG, 0.6 hardened nozzle, 0.24 layers, 5 walls, 5 top and bottom, 25% gyroid. Make the gauge pin and key solid. Use the intended production filament profile and record any XY compensation. No supports inside bores. Check the first layer and raised decimals in the slicer.
- Let the print cool. Remove loose strings only. Start at **0.35** and work toward **0.15**. Each value is per side. For example, 0.25 gives 12.50 across the flats. Insert the key from the labeled face with the round grip above and the bore facing the numbers. Seat fully before sliding in the octagonal pin. Do not force a tight fit.
- Remove the pin before pulling the key. Repeat five times. Report the smallest smooth fit, sideways play, whether the pin goes through and stays put, and any binding or whitening. If none works, report where it jams. The coupon tests fit and bore alignment only.
- Export check passed for three closed, consistently oriented solids, 116 × 61 × 19 overall. Solid volume 30.14 cm³, about 38 g at 1.27 g/cm³ before slicing. Actual use varies with settings.

## Stability and release checks

The two outer foot centers lie about 146 mm from the corner along the bisector. With 12 mm foot radii, the front support limit is about 158. A bottle centered at 180 acts about 22 mm beyond that line. For an illustrative rack center at 125, a front load of about 1.5 times the rack mass would balance it on that edge. This static example ignores side tipping, impacts, wet surfaces and pull forces. It is not a load rating. Keep heavy glass low and toward the corner. Use a removable upper restraint before loading glass. A proposed split collar around the upper rear post would tether to a wall anchor appropriate to the wall. The restraint and anchor are outside this fit trial.

The 5 mm skin, perimeter rib and crossing webs shorten unsupported spans. PETG creep, joint wobble, pad leveling, side loading and sustained deflection still need physical tests. All tiers use one geometry. Check final part interference, slicer fit, interchangeability, retention and disassembly after choosing clearances. No production meshes or printer project are released.

## Rebuilding the review

Run model.py, drawing.py and check.py in this directory with Python 3.12, manifold3d 4, trimesh 5, NumPy, SciPy, Shapely, Pillow and Matplotlib. Then run blender -b -P render.py with Blender 4.3 on the same machine. The scripts exchange scene geometry through /tmp/m.json. Only the fit trial is exported as STL.
