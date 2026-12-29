# Ornament80 V7.3 | Universal PLA latch trials

**Physical approval pending.** [Comparison plate](PLA_Reach_Test_V7.3.3mf) · [STLs](stl/) · [CAD checks](Validation.txt) · [Record results](Results.csv)

![Approach and seated center sections](Engagement.png)

## Physical record and design choice

V7.2 A fitted the retrofit best but fell short on the red universal lid. B fitted the red lid best but engaged poorly on the retrofit. C was too loose. No clip cracked during removal. PLA gave the preferred finish. The reported tip contact informed this test. No calibrated photograph or measurements of the installed offset were available.

The V7.2 throat changes affected clip entry and retention. They did not change the nominal seated pivot or the lip. All three new trials share a 4.35 mm throat, 5.04 mm bore, 4.66 mm axle, 38 mm paddle, rounded V7.2 roots and chamfers, smooth faces, working flexure slot and 2.85 mm inward projection.

| Loose tag | Leading tip drop | Tip Z from seam | Rigid contact on closing |
|---|---:|---:|---:|
| D | 0.25 mm | −5.33 mm | 9.1° to 2.0° |
| E | 0.50 mm | −5.58 mm | 7.7° to 2.0° |
| F | 0.75 mm | −5.83 mm | 7.7° to 2.0° |

A plain downward translation would bypass the nominal snap on E and F. The full-width leading nose and underside ramp move down by the tagged amount. An R0.25 shoulder behind the nose retains the catch at a common height. This tests tip clearance while controlling play. None of the three has modeled closed preload. Nominal vertical travel to first contact is 0.29 mm versus 0.17 mm previously. The maximum calculated vertical relief during snap is 0.278 mm versus 0.397 mm previously. These are rigid center-section metrics with a centered pivot. Axle clearance, placement, warpage and PLA flex affect real retention and release. E and F have nearly identical nominal contact timing. If all three hang up at the shoulder, measure the actual axle-center-to-catch height on both assemblies before extending again.

## Print and test

Open the single project on a P2S, PLA Basic, 0.4 mm nozzle, 0.16 mm first and subsequent layers. It embeds the unchanged V7.2 settings. Use the supplied 12° axle tilt from vertical, 0.42 mm lines, four walls, solid infill and 5 mm brim. Normal automatic supports at 40°, 0.16 mm gaps and three interface layers. Confirm in Bambu Studio Preview that support is removable at both clips and below the lip. Clean the bores and slot without filing the lip. Reference PrusaSlicer 2.9.2 slice used 11.24 g including tags and support. Bambu Studio import and actual consumption remain unverified.

1. Facing the printer, keep the separate tags with D left, E center and F right. Do not rearrange the plate. Use the same spool and calibration throughout.
2. Start with E on the empty, fully seated red lid and then the retrofit. Test D and F on the same stations. Support both clip roots and snap on evenly. Check free rotation and gentle withdrawal resistance.
3. Close slowly while viewing the catch from the side. Record tip blockage, a full snap underneath, vertical play, accidental lift-off and thumb release effort. Avoid forcing the lip. Use a known working latch opposite and support the box underneath.
4. On each successful fit, perform 25 close/release cycles, checking at 1, 5 and 25. Remove evenly at both roots. Stop for whitening, cracking, pad movement, binding or poor retention. Photograph the closed joint square-on with a scale. Select the shortest reach that clears and holds on both assemblies.

No production approval or load rating. All boxes, lids, brackets and earlier latch files remain unchanged.

## Rebuild in the repository

Use the existing V7 Production Python requirements. Run from Ornament80/V7.3.

```sh
export PYTHONPATH="$PWD/../V7.2:$PWD/../V7/Production/source:$PWD/../V7/V7.1"
python3 test73.py
python3 check.py > Validation.txt
python3 diagram.py
```
