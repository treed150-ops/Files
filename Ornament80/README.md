# Ornament80 V4 • Medium production release

Open [Ornament80_V4.3mf](Ornament80_V4.3mf) as a project. Print one medium set for full-size physical approval. All dimensions are in mm. No test pieces are included.

| Plate | Part | Quantity | Estimated PLA |
|---|---|---:|---:|
| 1 | [Medium body](stl/Medium.stl) | 1 | 369.5 g |
| 2 | [Universal lid](stl/Lid.stl) | 1 | 187.6 g |
| 3 | [Dividers](stl/Divider.stl) | 3 | 101.2 g |
| 4 | [Dividers](stl/Divider.stl) | 3 | 101.2 g |
| 5 | [Blank label](stl/Label.stl) | 1 | 1.8 g |

**All five plates total approximately 761.2 g** for 16 cells. A 4-cell set uses about 626.3 g and a 9-cell set about 693.8 g. Each strip uses 33.72 g. Estimates use unrounded solid volumes at 1.24 g/cm³ and exclude purge, brim and waste. Use Bambu Studio for sliced consumption and time.

![Dimensioned assembly](Assembly.png)

## P2S setup

Open the 3MF as a project in Bambu Studio. Verify the installed P2S 0.6 nozzle preset, select the actual build plate and calibrated filament, and use the same spool and settings for tests and production. The suggested material is matte PLA for indoor storage. Avoid hot attics with PLA. Repeat the tests if switching materials.

Use 0.60 line width, 0.30 first and subsequent layers, three requested wall loops, four top and bottom layers, supports off and no raft. Keep XY scaling at 100%. Check the sliced preview for continuous wall paths, open slots and a continuous first layer. The nominal 80 height is between whole 0.30 layers. Check the sliced top height and use a shorter final layer if needed to stay at or below 80. Clean the bed thoroughly and keep drafts off the broad base. If corners lift, try a 4 mm outer brim on large parts and deburr it before fitting.

## Assembly

Print the body and lid open side up. Print the label and strips flat. Leave out unused strips for smaller layouts.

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

## Approved clearances and audit

| Parameter | Per side | Application |
|---|---:|---|
| fit | 0.20 | Body on body or body on lid |
| lidfit | 0.10 | Lid bottom in body rim |
| mount | 0.20 | Divider guides |
| cross | 0.20 | Divider intersections |
| tagfit | 0.35 | Label width and thickness |

V3 physical results were L0.05 too tight, L0.10 perfect and L0.15 too tight. The archived project meshes matched their individual STLs triangle for triangle. Inspection of the embossed BODY and LID marks confirmed the correct pairs. Socket widths were 36.00 across both axes and plugs measured 35.90, 35.80 and 35.70 respectively. No geometry or marking error was found to explain the unexpected L0.15 result. The physical cause remains undetermined.

The V4 lid plug measures 227.80 across flats in the 228.00 socket. The body plug stays 227.60. Both use 3 engagement and 0.6 lead-ins. The body including its label holder measures 231.6 × 232.9 × 80. The lid measures 231.6 × 231.6 × 12. Closed height is 89.

## Validation and first assembly

Each STL passed single-volume and watertightness checks. The generator checked interference for both stack configurations, the lid, the label and all divider positions. The reloaded 3MF matched the STLs and passed plate membership, spacing and 256 × 256 × 256 build-volume checks. Bambu Studio slicing and full-size printing are pending.

Check the cooled body for corner lift. Confirm that the lid seats evenly and lifts off by hand without forcing, that the grid seats fully and that the label slides freely. Check an empty stack for rocking before loading ornaments. No load rating has been established. The 30 and 120 variants remain on hold pending physical approval of the assembled medium box.

## Rebuild

Use Python 3.12 from this folder. Run the following commands in order.

```sh
python -m pip install -r requirements.txt
python design.py
python verify_v4.py
python preview.py
```

The editable dimensions are at the top of design.py. The illustration and validation targets describe this release. The repository stores V1 through V3 snapshots separately under archive. The production ZIP contains V4 only.
