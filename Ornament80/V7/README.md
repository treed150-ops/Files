# Ornament80 V7 • Physical latch trials

Print one of each test plate. No glue, tools or loose hinge hardware are needed for assembly. Leave your printed V4 body and dividers untouched. The mounting features are integral to these 65 mm wide samples only.

[Complete coupon ZIP](V7_Coupons.zip) · [Illustrated test sequence](Test_Guide.png) · [Digital checks](Validation.txt)

| Project | Print once | Solid part estimate |
|---|---|---:|
| [V7_PLA_Test.3mf](V7_PLA_Test.3mf) | [BASE](stl/BASE.stl) with catch, [BOX](stl/BOX.stl) and [LID](stl/LID.stl) with rails | 12.76 g PLA |
| [V7_PETG_Test.3mf](V7_PETG_Test.3mf) | One 38 mm paddle of each hinge fit | 5.22 g PETG |

The 17.98 g total is mesh volume at 1.24 g/cm³ PLA and 1.27 g/cm³ PETG. Add support, brim, purge and waste. Use Bambu Studio's slice for actual mass and time. These projects have not been sliced or physically printed here.

## P2S print setup

Open each 3MF as a project. Confirm the installed 0.6 mm nozzle, the selected plate and actual filament. The projects reference PLA Matte and PETG HF. Use a calibrated, dry PETG for repeated flexing. Keep scale at 100% and use the same compensation and filament for all three paddles.

- Both plates use 0.30 mm layers including first, 0.60 mm line widths, three wall loops, four top and bottom layers and solid rectilinear infill. Moderate outer wall speed around 30–40 mm/s and bridges around 20–25 mm/s are suggested starting points. Use the filament maker's temperatures and cooling range.
- **PLA** prints flat backs down to keep the axle lengths in the layer plane. BASE is the lower receiver. BOX and LID have the same axle but different mating profiles. Remove any material under the axle ends and inside the rim. The seating ledge must be clean.
- **PETG** is arranged L, S, T from left to right. Keep the 45° tilt and 4 mm outer brim. The transverse spring runs across the layers' XY plane. The tilt avoids a broad unsupported paddle face and keeps the clip mouths accessible. Avoid printing on a narrow end with layer lines across the flexible bar.
- The axle ends, undercut lip and raised paddle shoulders need local support in these orientations. Both profiles request automatic normal supports at a 37° threshold, two interface layers and 0.30 mm top separation. Inspect the sliced support paths. Clear any isolated starts and avoid trapping support inside the hinge. If necessary, paint support under the outer shoulders and axle ends. Ensure the 1.5 mm flexure slot stays open after cleanup.
- Let parts cool completely. Remove support and brim carefully. Remove loose flash only. Do not sand the axle, bore, lip or throat between tests. Note any fused support, sagging or scarred contact faces before evaluating fit.

## Identify the hinge fit

The raised letter is on the wall-facing side of each paddle. The standard paddle retains the approved axle, ribbed grip, flexure slot and locking lip. Only the clip radius, entry width and identification letter vary. Dimensions are nominal millimeters.

| Paddle | Bore diameter | Entry throat | Radial gap to 4.66 axle | Nominal opening per jaw for insertion |
|---|---:|---:|---:|---:|
| [L • looser](stl/Paddle_L.stl) | 5.24 | 4.36 | 0.29 | 0.15 |
| [S • standard](stl/Paddle_S.stl) | 5.04 | 4.16 | 0.19 | 0.25 |
| [T • tighter](stl/Paddle_T.stl) | 4.84 | 3.96 | 0.09 | 0.35 |

Start with L to learn the motion. Compare S before trying T. Skip T if S already requires heavy pressure. Use the standard fit if it rotates freely, stays captured and passes both connections.

![Six-step guide](Test_Guide.png)

## Assembly and physical checks

1. Lay BOX flat with the rail facing up, the embossed BOX lettering upright and the male foot at the bottom. Leave BASE separate. Hold the paddle with the ribs visible, tab down, C openings facing the two axle ends.
2. Center both clips on the axle ends. Support the rail from behind. Apply even pressure directly over the two clip barrels until they seat. Never force the paddle by its thumb tab. Stop for whitening, cracking or bending of the PLA.
3. Swing freely from closed to nearly a right angle five times without BASE. A good hinge turns smoothly and stays captured under a gentle outward tug. Open it again.
4. Rest the flat backs on the same hard bench. Bring BOX down into BASE. Align both cut ends, seat the full 3 mm interface and keep both backs flat. This recreates the wall offset of the complete box. The samples have no corners, so hold the edges against sideways drift. Never squeeze the rim to compensate for a bad fit.
5. Press the paddle down gently. Feel for a small rise and drop in resistance. Look from the side to check the lip sits behind the catch ridge. With the backs flat, gently draw the samples apart along the stacking axis without touching the tab. The lip should hold and the clips should remain on the rail. Stop if the walls bow or the bar stays deflected.
6. Lift the ribbed thumb tab outward with one finger and swing the paddle clear. The wall sections should then separate freely. Aim for a deliberate release without prying or twisting.
7. Remove the paddle with the walls separated. Rotate it back parallel to the upper wall and pull evenly outward at both clip barrels while supporting the rail. Repeat on LID with the same BASE. Repeat both combinations with the other paddles. Check the axle ends for wear between variants.
8. For the best fit, cycle each connection 25 times. Check after cycles 5 and 25 for whitening, cracks, a growing gap or loss of retention. Leave the unloaded winner closed overnight, then compare its free shape, release effort and hold with the initial result. Discontinue use if there is visible permanent set or binding.

| Trial | Snap-on effort | Free rotation | Retains on gentle pull | Thumb release | Wear or set |
|---|---|---|---|---|---|
| L / BOX | | | | | |
| L / LID | | | | | |
| S / BOX | | | | | |
| S / LID | | | | | |
| T / BOX | | | | | |
| T / LID | | | | | |

Record light, comfortable, hard or skipped for effort. Report failures on either connection. Do not approve a fit that is easy to release but also unclips or separates accidentally.

## Design checks and limits

The samples use the V4 mid-wall section, 2.4 wall, 3 engagement, 0.6 chamfers and 0.20 box or 0.10 lid clearance per side. The 12 mm lid includes its top rim. The mounting webs fill the proposed glue gap without moving the rail or catch. The hinge center is 6.25 above the seat and 6.10 out from the wall. Divider mount, crossing and label parameters stay at 0.20, 0.20 and 0.35 per side.

The exported mesh checks cover fit dimensions, single watertight bodies, placement, material settings and project geometry. The kinematic checks cover the entry constriction, axle clearance, lip capture and release. The nominal seated hinge has radial clearance, and the closed lip has no modeled interference. The rigid hook blocks a 0.35 mm straight lift with the pivot fixed relative to its upper wall. Passing the ridge requires about 0.40 mm equivalent vertical relief near 6°. This is an interference measurement, not measured strain or closing force. See the [lip section](Lip.png).

A 0–90° sweep at 2° increments leaves 2.615 mm of vertical separation between adjacent paddle envelopes at 27 mm pitch for a future 30 mm box. Only the hardware spacing was checked. Hand access, actual elastic motion, print variation, fatigue, adhesive performance and full perimeter behavior remain unverified. Do not use the coupons to support loads.

No production box, permanent retrofit mount or new height is included. Approve physical fit before proceeding.

## Rebuild

Use Python 3.12 from this directory. The optional illustration step uses Blender 4.3 with Cycles.

```sh
python -m pip install -r source/requirements.txt
python source/coupon.py
python source/verify.py > Validation.txt
python source/illustrate.py
python source/guide.py
```
