# Ornament80 V5 • Medium latch prototype

**Approval stage. Print [Approval_V5.3mf](Approval_V5.3mf) only.** Review the pictures and test the small assembly before any full-size print or permanent modification. Keep the V4 body and dividers. The revised lid replaces the unprinted V4 lid. Shallow and deep designs remain on hold.

![Review sheet](Review.png)

[Open](Open.png) · [Closed](Closed.png) · [Retrofit jig](Retrofit.png) · [Exploded](Exploded.png) · [Medium](Assembly.png) · [Through-lid stack](Stacked.png)

## What locks

Each joint has two opposed, independent PETG rotary flip locks. The spring hook moves past a cam crest and relaxes into a pocket around the upper module's lower pin. A stop limits travel in the closing direction. The headed pins guide the hook and are retained by screws. No hinge crosses a seam. The seated perimeter carries stack weight. Keep both latches open while placing or lifting a module.

Use the label face as the front. Standard body-to-body joints use the left and right faces. Align the labels or turn the next body 180°. Seat the lid with its **lower** catches facing the two levers. Its upper pivot pads are on the other two faces. To continue above a lid, attach a pair of levers there and turn the next body 90° relative to the body below. This keeps adjacent joints independent. Unused top mounts can stay bare. Support the upper group from underneath before releasing either latch. Lift the group vertically to rearrange boxes.

## Approval plate and hardware

Use the P2S with a 0.6 mm nozzle, 0.60 mm extrusion width, 0.30 mm layers and no supports. Open the project in Bambu Studio and confirm your calibrated PETG preset, plate type, 100% scale and sliced paths. The approval and lock projects request PETG HF and solid infill. All approval parts print in one material. The small shells represent the mating geometry. Later PLA bodies may fit differently.

Supply **eight M2.5 × 8 mm pan or button head screws** for the test, measured under the head. Use screws suitable for a 2.1 mm pilot in plastic, head diameter around 4.9 mm, no countersink. Check the pilot fit gently by hand. Do not use long screws, power drivers or threadlocker. Each 5.1 mm PETG shoulder pin has a 2.8 mm through bore. The nominal screw engagement is 2.9 mm. Stop for splitting, stripping, bottoming out or excessive resistance.

| Test plate part | Count | Identification |
|---|---:|---|
| TestBase | 1 | Left, high holes only |
| TestBox | 1 | Center, low holes only |
| TestLid | 1 | Right, high and low holes on alternating faces |
| CamLever | 4 | Flat asymmetric hooks |
| ShoulderPin | 8 | Small flanged sleeves, printed flange down |

1. Let parts cool. Clear any strings and first-layer burrs. Test the free fit of a pin in a lever. The smooth 5.4 mm shaft should rotate freely in the 5.8 mm hole.
2. At each high pilot on TestBase, orient the lever as in the closed picture, hook above the hole, thumb tab down and right when looking straight at that side. Insert the pin from outside through the lever, flange out, and fit the screw through its center. Seat the pin against the pad. The 3.6 mm shoulder gives the 3 mm lever 0.6 mm total axial freedom. Check free swing. Repeat on the opposite side.
3. At both low pilots on TestBox and TestLid, install a pin and screw **without** a lever. These are the strikers. Fit the final two levers and pins at the high TestLid pilots. Orient both sides the same way as seen from outside.
4. **Box to box.** Lift both TestBase tabs counterclockwise about 65°. Seat TestBox directly on TestBase with low pins above the pivots. Confirm full seating first. Press the tabs clockwise one at a time past the crest until the hooks rest around the pins. Reverse to lift off.
5. **Box to lid.** Substitute TestLid, matching its low pins to the same two levers. Repeat. With this seam closed, rotate TestBox one quarter turn and seat it on TestLid. Lock the upper seam. Check that cycling either pair leaves the other seam locked while the assembly is supported. Keep fingers clear of the moving hooks.
6. Try ten gentle cycles per joint. Report whether each tab passes the crest with light finger pressure, stays shut and opens by hand. Check for rocking, white stress marks, wall bowing, pin movement and permanent spring set. Stop if any joint binds, requires squeezing the walls, or snaps open. Do not pry it past a hard stop.

**Approval record** — Direct stack ____ · Lid ____ · Through-lid stack ____ · Release effort ____ · Wear after cycling ____ · Approved for full size ____.

The plate tests linkage and fit. It does not qualify the adhesive, long-term PETG creep, full-width warpage or load capacity. This is a storage closure. Never carry a stack by the lid or latches.

## V4 retrofit after approval

[Retrofit_V5.3mf](Retrofit_V5.3mf) includes one [alignment jig](stl/Jig.stl), two [upper brackets](stl/UpperBracket.stl) and two [lower catch bases](stl/LowerCatchBase.stl). Both base STLs intentionally share the same geometry. The upper gets a lever and shoulder pin. The lower gets a bare shoulder pin. Print the pads flat in PLA compatible with the original shell. The screw pilots face out after assembly.

1. Empty the V4 box and put it upright on a flat bench. Dry-fit on the left and right sides only. The 36 × 8 mm pads sit against the smooth center bay. The jig wings fit between the two nearest ribs at ±42 mm and clear the rib roots. No part bridges the rib peaks.
2. Rest the bottom edge of the jig on the same bench as the box, open notch up. Center both wings between the ribs. Hold flat with low-tack tape. The lower window center is 9 mm above the bench. The upper notch center is 71 mm above the bench, 9 mm below the nominal rim. Check the centers on both sides before gluing. The jig window allows 0.15 mm per edge. Center each pad in it.
3. Dry-fit with temporary tape before bonding. Check that the existing V4 wall is flat and that stacking and the lever path are clear. Verify adhesive compatibility on scrap PLA. Lightly scuff and clean the mating faces following the adhesive maker's instructions. Mask the jig edges and pilot holes. Use a thin, even layer of PLA-compatible two-part adhesive, targeting a 0.15 mm bond line. Avoid squeeze-out into the holes or the jig. Hold the pads without bowing the wall. Remove the jig without shifting the pads and allow the full specified cure.
4. Install the pins and levers as above. No drilling through the body is required. Inspect for peeling before and after cycling. Retire a joint if a pad moves. Confirm the first full-size lid seats without force before engaging the tabs.

## Full-size files on hold

[Ornament80_V5.3mf](Ornament80_V5.3mf) contains five PLA plates. The body and lid have reinforced, ramped mounting pads with blind pilots. Attach replaceable PETG pins at the catch stations. Print the shells upright, flat parts on their broad faces and pins flange down. Check sliced pilot roofs for short bridging and the rim for warping. The 80 mm nominal height falls between 0.30 mm layers. Inspect the final height in Studio.

| Plate | Part | PLA estimate |
|---|---|---:|
| 1 | [Integrated medium body](stl/Body_V5.stl) | 374.8 g |
| 2 | [Universal lid](stl/Lid_V5.stl) | 216.9 g |
| 3 and 4 | [Three dividers each](stl/Divider.stl) | 101.2 g each plate |
| 5 | [Label](stl/Label.stl) | 1.8 g |
| All five | One complete 16-cell set before locks | 795.8 g |

For the printed V4 box skip plates 1, 3 and 4. Use plate 2 and the retrofit set after approval. Print plate 5 only if needed. The jig and four pads use about 10.7 g PLA. The lid plus retrofit uses approximately 227.6 g PLA.

[Locks_V5.3mf](Locks_V5.3mf) supplies two [cam levers](stl/CamLever.stl) and four [shoulder pins](stl/ShoulderPin.stl), about 2.3 g PETG. Use one set and four screws per fully equipped module, including a lid carrying an upper pair. For one active seam use two pivot pins on the lower module and two striker pins on the upper. Fit additional lower pins for interchangeability. Two sets fully equip one box and lid. The approval plate uses approximately **97.2 g PETG**. Estimates use solid volumes at 1.24 g/cm³ PLA and 1.27 g/cm³ PETG. Allow for purge and waste. Actual consumption and time require slicing.

## Dimensions and compatibility

All measurements are in mm. The production body is 234.9 × 232.9 × 80 and the lid is 234.9 × 234.9 × 21 before removable hardware. The taller lid accommodates the second locking plane. Closed height is 98. Each body adds 77 and each intermediate lid adds 18. The installed screw heads extend beyond the original 235 envelope. Allow about 249 across each equipped axis, including 1.65 high screw heads, plus finger space. The printed shell and mounts stay within the original footprint limit. With no module above, the free hooks can project above the rim. Leave clearance or remove the unused levers.

| Parameter | Per side |
|---|---:|
| Body stacking fit | 0.20 |
| Independent lidfit | 0.10 |
| Divider mount | 0.20 |
| Divider cross | 0.20 |
| Label tagfit | 0.35 |

The 228 socket, 227.60 body plug, 227.80 lid plug, 3 engagement and 0.6 lead-ins remain common. The upper pivot axis is 6 below the bearing plane. The lower strike axis is 9 above the base. This fixes the seated pin pitch at 15 regardless of module height. The lever runs outside the 3.45-deep mounting pad. A 0.3 nominal gap separates each face from the adjacent bearing surface in the centered model.

The original 222.6 × 69.6 × 1.8 dividers use guide pairs 1–5 at 55.8, 74.4, 111.6, 148.8 and 167.4 from the inside edge. Use position 3 for four cells, 2 and 4 for nine, or 1, 3 and 5 for sixteen on each axis. Mix positions for unequal cells. Insert one direction slots up, then cross strips slots down. Slide the label into the front track from above. Keep contents below divider tops.

## Validation and editable source

[Validation output](Validation.txt) covers watertight single-volume STLs, reimported project geometry, plate bounds and separation in a 256 mm cube, divider and stacking fit, V4 contact surfaces, jig clearance and opposed lever travel. The model checks a 27 mm station pitch for future shallow compatibility using hardware envelopes alone. No shallow or deep body has been generated.

The 1° motion sweep gives about 0.07 nominal clearance in the pocket, a 0.55 radial deflection demand at 23° and 4.40 free clearance at 65°. The 0.55 is intentional interference at the spring crest before pivot play. The hook has to flex there. The rigid lever sweeps have 1.50 minimum separation at 27 pitch. These checks do not predict closing force, elastic recovery or fatigue. Physical approval remains pending. No full-size parts have been printed here.

Use Python 3.12 in this folder. Shell and approved fits are in design.py, lock geometry and plate layouts in locks.py, and project packaging in export.py. The optional rendering step requires Blender 4.3 with Cycles. Run the following in order.

```sh
python -m pip install -r requirements.txt
python locks.py
python verify_v5.py > Validation.txt
python preview.py
python sheet.py
```

The GitHub archive folder holds the complete V4 release and earlier versions.
