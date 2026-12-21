# Ornament storage • Medium 80

**Print Coupons.3mf first.** Approve the fit checks below before printing any full-size part. Only the 80 mm body is included. The lid adds 9 mm when seated. All dimensions are in mm.

![Dimensioned assembly](Assembly.png)

## P2S setup

Open the 3MF as a project in Bambu Studio. Verify the installed P2S 0.6 nozzle preset, select the actual build plate and calibrated filament, and use the same spool and settings for tests and production. The suggested material is matte PLA for indoor storage. Avoid hot attics with PLA. Repeat the tests if switching materials.

Use 0.60 line width, 0.30 first and subsequent layers, three requested wall loops, four top and bottom layers, supports off and no raft. Keep XY scaling at 100%. Check the sliced preview for continuous wall paths, readable markings, open slots and a continuous first layer. The nominal 80 height is between whole 0.30 layers. Check the sliced top height and use a shorter final layer if needed to stay at or below 80. Clean the bed thoroughly and keep drafts off the broad base. If corners lift, try a 4 mm outer brim on large parts and deburr it before fitting.

## Fit record

Allow everything to cool. Remove loose strings and brim residue. Numbers on the pieces give clearance per side in mm. Mark each result before proceeding.

- [ ] **S0.20 / S0.30 / S0.40** — Set each shorter plug into its matching taller socket, open sides up. The sockets have the same opening. Start with 0.30. Try each in both orientations a quarter turn apart. Look for a level seat 3 deep, easy hand removal and little side play. The pair should measure 19 high. Record preferred clearance ____.
- [ ] **M0.20** — Stand the rectangular tongue on its short edge and insert one vertical end between the two guides. Its bottom should touch the floor without spreading the guides. Slot width is 2.2.
- [ ] **X0.20** — Stand the two slotted pieces at right angles with one slot up and one down. Press to flush top and bottom edges. Reject bowing or a forced fit.
- [ ] **L0.30** — Nest the two equal-height pieces. Check for a level 21 overall height, smooth lift and no binding. These sample the lid perimeter only.
- [ ] **T0.25** — Slide the marked card down into the track until it stops. Check that it stays behind both lips and lift it out by the exposed edge.

If a fit fails, adjust the corresponding parameter in design.py and regenerate. Keep the same stacking clearance for the lid and body. Retest before scaling up. Small rings cannot predict full-bed warping. Check the first empty full-size assembly for rocking, corner lift and lid clearance before making multiples. No physical tests or load rating have been established.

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

The body including the label holder spans 231.6 × 232.7 × 80. The lid spans 231.6 × 231.6 × 12. The nominal P2S volume is 256 cubed. The generator checks plate bounds and spacing, reloads each STL to check for a single watertight volume, and tests solid intersections at the stack and grid positions. The projects were checked by ZIP/XML parsing and independent mesh import. Bambu Studio slicing and printer tests are pending.

Solid-volume estimates at 1.24 g/cm³ are 369 g for the body, 187 g for the lid, 33.7 g per divider, 1.8 g for the label and 76 g for the separate test plate. A 16-cell set is about 760 g before tests, purge and waste. Use Studio's sliced estimates for print time and actual filament.

## Edit and rebuild

Use Python 3.12 in this folder. Install with `python -m pip install -r requirements.txt`, then run `python design.py` to replace STLs and projects. Run `python preview.py` to regenerate the current medium illustration and models. The illustration's dimensions and annotation positions are specific to this release.

The top of design.py defines H, wall, floor, rib, engagement, lead-in, blade and clearances. Use fit for both plugs, mount for guides, cross for half-slots and tagfit for both label axes. The shared shell function defines the mating ends independently of body height. Keep W, R, wall and mating dimensions fixed across the family. H controls the divider height and rib length. Recheck label placement, plate packing and rigidity before releasing any other height. No other height is generated here.
