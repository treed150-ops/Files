# Geometry and slicing report

The production STLs were reloaded and checked for closed edges, consistent winding and positive enclosed volume. Each of the nine component meshes is one connected solid. The alignment coupon contains two solids. The color volumes include disconnected features held by a continuous foundation on each printed part. See Verification.txt for the per-file and palette checks.

The assembled model measures **130.1 × 139.3 × 6.0 mm** overall. The nominal 120 mm circle has a white silhouette extension. The integrated loop is about 15.3 mm outside with a nominal 5 mm through opening. The grid makes the opening about 5.1 mm across the axes. The backing is 2 mm away from features and locally thinner under the outer vine. Its bottom is planar at Z zero. The top of the large knot reaches 6 mm. Each part is a height field on a continuous flat base so there are no cantilevered inserts. The sliced layer heights can shift finished dimensions slightly.

Manifold solid intersections were checked for all 36 pairs of components using the assembly elevations in geometry.json. None exceeded 0.000001 cubic millimeters. The pockets have a nominal 0.20 mm lateral allowance with a grid transition up to about 0.30 mm. Small interior lands support the inserts over a 0.12 mm adhesive reservoir. The alignment coupon tests the starting allowance. Areas where recesses meet can have a larger local gap.

## Slicer estimates

Bambu Studio 02.09.02.65, Generic PLA, P2S 0.4 mm, individual plate projects, no supports. Includes startup, tower and flushing. Excludes coupon, plate changes, manual assembly and any retries. Slot amounts are grams in the local order shown in README.md.

| Plate | Time | Changes | Slot 1 | Slot 2 | Slot 3 | Slot 4 | In parts | Total PLA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 5h 07m 32s | 65 | 27.57 | 11.63 | 12.53 | 10.42 | 30.01 | 62.15 |
| 2 | 2h 22m 29s | 52 | 9.83 | 7.68 | 6.56 | 8.53 | 2.47 | 32.59 |
| 3 | 4h 46m 34s | 67 | 16.97 | 12.42 | 10.24 | 7.54 | 13.5 | 47.18 |

**Combined** 12h 16m 35s, 141.9 g total, 46.0 g in parts, 184 filament changes.

The split by material creates substantial purge waste. Several copies on a plate can share changes if you reslice and maintain prime tower clearance. Raw slicer reports are in Slicing. No machine-ready G-code is distributed.

## Limits

These are digital checks. No coupon or ornament has been physically printed. Adhesion, ribbon loading, color bleed, precise fit and dimensional accuracy remain untested. The 0.10 mm XY sampling, edge rounding and layer quantization affect very small features. The design thickens the lantern rays and connects the small decorations to foundations. A successful slice does not establish that every tapered tip, vein or snow accent survives at full width or height. Inspect fine features in Preview and print the coupon before the production plates. Actual time and waste depend on AMS settings and filament calibration.
