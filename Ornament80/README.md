# Ornament storage • Medium 80 • V2

**Print [Coupons_V2.3mf](Coupons_V2.3mf) first.** Approve the fit checks below before printing any full-size part. Only the 80 mm body is included. The lid adds 9 mm when seated. All dimensions are in mm.

![Dimensioned assembly](Assembly.png)

## P2S setup

Open the 3MF as a project in Bambu Studio. Verify the installed P2S 0.6 nozzle preset, select the actual build plate and calibrated filament, and use the same spool and settings for tests and production. The suggested material is matte PLA for indoor storage. Avoid hot attics with PLA. Repeat the tests if switching materials.

Use 0.60 line width, 0.30 first and subsequent layers, three requested wall loops, four top and bottom layers, supports off and no raft. Keep XY scaling at 100%. Check the sliced preview for continuous wall paths, readable markings, open slots and a continuous first layer. The nominal 80 height is between whole 0.30 layers. Check the sliced top height and use a shorter final layer if needed to stay at or below 80. Clean the bed thoroughly and keep drafts off the broad base. If corners lift, try a 4 mm outer brim on large parts and deburr it before fitting.

## Physical tests and V2 decisions

Round one used PLA on a Bambu P2S with a 0.6 nozzle, 0.60 extrusion width and 0.30 layers. All fit values are per side.

| Round one | Physical result | V2 production setting |
|---|---|---|
| S0.20 / S0.30 / S0.40 | Perfect / too loose / too loose | 0.20 stacking |
| L0.30 | Too loose | 0.20 lid |
| M0.20 and X0.20 | Both perfect | 0.20 guides and crossings |
| T0.25 | Too tight | 0.35 label, pending confirmation |

## Round two • eight pieces

Run the standalone V2 project **or** plate 1 of Ornament80.3mf once. The first-round files are archived under archive/V1. Let parts cool, remove loose strings and match the marks.

- [ ] **L0.20** — Nest the two identical open rings facing up. Rotate a quarter turn and repeat. Look for 3 engagement, 21 combined height, a level seat, minimal play and easy hand removal.
- [ ] **T0.30** — Slide the matching label down to the stop. Record fit ____.
- [ ] **T0.35** — Check the production setting. Record fit ____.
- [ ] **T0.40** — Compare removal effort and side play. Record fit ____.

Choose the closest fit that slides freely, holds behind both lips and lifts out by the exposed edge. If the preferred fit differs from 0.35, change tagfit and regenerate before printing the body. If the lid binds or rocks, review the lid fit separately before changing the proven stack setting.

After coupon approval, test the empty full-size medium box with its lid, label and dividers. Check for corner lift, rocking and full rim seating. Test stacked boxes before loading ornaments. No load rating has been established. Both coupon and full-size approval are pending. Other heights remain on hold.

## Production and assembly

Ornament80.3mf has six plates. Plate 1 repeats the tests. Plates 2 and 3 each carry one part, body then lid. Plates 4 and 5 carry three interchangeable dividers each. Skip or delete surplus copies for smaller grids. Plate 6 holds a blank label. The STLs are in print orientation. Print the rim and lid grips facing up, dividers and label flat.

1. Count the five guide pairs along each wall from left to right or front to back. Use matching positions on opposite walls. The guide centers are 55.8, 74.4, 111.6, 148.8 and 167.4 from the inside edge.
2. Lower the first set of strips into the 9 high guides with slots facing up. Fit the perpendicular set slots down. Ease both ends into their guides as the intersections engage. All bottom edges should sit on the floor.

| Cells | Guide numbers on each axis | Strips | Approx. clear width away from rails |
|---|---|---:|---|
| 4 | 3 | 2 | 110.7 |
| 9 | 2 and 4 | 4 | 72.6–73.5 |
| 16 | 1, 3 and 5 | 6 | 54.0–54.9 |
| 6 mixed | 1 and 3 across, 3 front to back | 3 | Two narrow columns and one wide |

3. Slide the blank label into the exterior track from above. Leave the top 2 exposed for removal. Keep ornaments, hooks and padding below the divider tops, 69.6 above the floor. Allow extra room for fragile decorations.
4. Lower another box or the lid straight into the collar. The flat perimeter seat carries the load. Each added box contributes 77 in height. Pinch the two textured bars to lift the lid. Support the box from below when carrying it.

## Verification and material

The body including the label holder spans 231.6 × 232.9 × 80. The extra 0.10 clearance on each face of the label adds 0.20 to overall depth while preserving the 1.2 lip. The lid spans 231.6 × 231.6 × 12. The nominal P2S volume is 256 cubed. The generator checks plate bounds and spacing, reloads each STL to check for a single watertight volume, and tests solid intersections at the stack and grid positions. The projects were checked by ZIP/XML parsing and independent mesh import. V2 slicing and physical tests are pending.

Estimated PLA mass from solid mesh volumes at 1.24 g/cm³, excluding purge and waste

| Part or set | Grams |
|---|---:|
| Medium body | 369.5 |
| Lid | 187.3 |
| One divider | 33.7 |
| Blank label | 1.8 |
| V2 coupon plate | 46.5 |
| 4 / 9 / 16 cells with lid and label | 626.0 / 693.4 / 760.9 |
| All six plates including tests | 807.3 |

Totals use unrounded volumes. Use Studio's sliced estimates for actual filament and print time.

## Edit and rebuild

Use Python 3.12 in this folder. Install with `python -m pip install -r requirements.txt`, then run `python design.py` to replace STLs and projects. Run `python preview.py` to regenerate the current medium illustration and models. The illustration's dimensions and annotation positions are specific to this release.

The top of design.py defines H, wall, floor, rib, engagement, lead-in, blade and clearances. Use fit for both plugs, mount for guides, cross for half-slots and tagfit for both label axes. The shared shell function defines the mating ends independently of body height. Keep W, R, wall and mating dimensions fixed across the family. H controls the divider height and rib length. Recheck label placement, plate packing and rigidity before releasing any other height. No other height is generated here.
