# Ornament storage • Medium 80 • V3 lid trials

**Print [Coupons_V3.3mf](Coupons_V3.3mf) only.** One plate holds three pairs, six pieces in total. The production files and illustration below remain at V2. The lid is pending physical approval.

## Test procedure

Use the same P2S, PLA, 0.6 mm nozzle, 0.60 mm width and 0.30 mm layer settings as before. Keep XY compensation and filament calibration consistent. Allow the pieces to cool completely.

1. Start with L0.15, then try L0.10 and L0.05. Match the codes. Keep both openings up and lower **LID onto BODY**. Reversing them tests the fixed 0.20 stacking fit.
2. Check that the pair seats flat at 21 mm combined height. Rotate the lid a quarter turn and repeat. Stop if it binds. Avoid forcing or prying.
3. Record play and removal effort for each pair. Prefer the loosest fit that limits play and lifts off comfortably by hand through several cycles. If none qualify, leave the lid pending.

| Code | BODY opening | LID plug | Gap per side | PLA per pair | Result |
|---|---:|---:|---:|---:|---|
| L0.05 | 36.00 | 35.90 | 0.05 | 14.89 g | Pending |
| L0.10 | 36.00 | 35.80 | 0.10 | 14.86 g | Pending |
| L0.15 | 36.00 | 35.70 | 0.15 | 14.83 g | Pending |

**Plate estimate is 44.6 g PLA** from solid volumes at 1.24 g/cm³ before purge and waste. All six 39.6 × 39.6 × 12 mm meshes passed volume and watertightness checks. The assembled pairs have no modeled interference. The reloaded project fits the 256 mm cube. Slicing and physical removal tests remain pending.

## Geometry audit

All dimensions are in mm. V2 physical results were L0.20 too loose, T0.30 too loose, T0.35 perfect and T0.40 too loose. The approved stacking, guide and crossing gaps remain 0.20 each. The label gap remains 0.35.

V2 used two identical shells. The production 228.00 opening and 227.60 plug and the coupon 36.00 opening and 35.60 plug both measure 0.20 per side. V3 uses the production shell and lid functions with the same R5 reference corners, 3 engagement, perimeter seat and 0.6 chamfers. Only the lid bottom varies between trials. The marking on BODY identifies its matching LID. The socket opening stays fixed.

The table reports measured STL spans across opposite flats on both axes midway through engagement. Divide the opening minus plug width by two. The gaps widen at the lead-ins. The short coupons reproduce the local mating surfaces but cannot predict full-perimeter friction, shrinkage or warping. Confirm hand removal again at full size after coupon approval. Shallow and deep variants remain on hold.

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

## V2 production reference • pending lid approval

Ornament80.3mf has six plates. Plate 1 contains the old V2 tests. Skip it. Plates 2 and 3 each carry one part, body then lid. Plates 4 and 5 carry three interchangeable dividers each. Skip or delete surplus copies for smaller grids. Plate 6 holds a blank label. The STLs are in print orientation. Print the rim and lid grips facing up, dividers and label flat.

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

## V2 verification and material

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

Use Python 3.12 in this folder. Install with `python -m pip install -r requirements.txt`. Run `python design.py` to regenerate only the six V3 STLs and V3 project. Run `python verify_v3.py` with the V2 reference STLs present to check the exported geometry. The preview script renders the reference assembly.

In design.py, `fit` controls body stacking. The independent `lidfit` retains the V2 reference value of 0.20 until results arrive. The trial loop passes each candidate directly to the lid function. The upper socket is independent of both plug clearances. Keep `mount`, `cross` and `tagfit` at their approved values. The separate build_medium() function is reserved for a later production rebuild.
