# Ornament80 V7.2 | PLA removal trials

**Test only.** V7.1 printed cleanly in PLA but a clip cracked during removal. No variant has physical approval. Use an intact 4.66 mm axle. Keep all V7 and V7.1 hardware as printed.

![Cross sections in plate order](Clip_trials.png)

[One P2S project](PLA_Clip_Test_V7.2.3mf) · [STLs](stl/) · [Measurements](Validation.txt) · [Test log](Results.csv)

## What changed

Both jaws have a flared entry (0.40 rise per mm, about 22°), a nominal R0.60 transition to the throat, R0.40 relief into the bore and R0.65 blend where the ring meets the paddle web. These soften abrupt changes at the mouth and root. The actual crack origin is unknown. PLA layer bonding, support scarring and twisting during removal may contribute. No stress or life rating is inferred.

The width is 38 mm. Both 5.04 mm bores retain nominal 0.19 mm radial clearance. The central slot, flexing bar, smooth paddle, thumb pad and locking lip are unchanged. A 4.16 mm V7.1 throat required 0.25 mm nominal travel per jaw under equal spreading. The new gaps reduce that demand but also reduce resistance to withdrawal. C is the easiest starting point by geometry and has the least retention margin. A is the most restrictive. Printed dimensions can vary by enough to change the ranking.

## Print one comparison set

Open the 3MF as a project. Facing the front of the bed, A is left, B center and C right. Each has a separate embossed ID card immediately in front. Keep the layout and remove one labeled pair at a time. No letters are on the moving parts.

* Bambu Lab P2S, 0.4 mm nozzle, 0.16 mm layers including first layer, 0.42 mm lines, 4 walls, 100% rectilinear infill and 5 mm outer brim. Use calibrated unfilled PLA, the same spool and settings for all three. Select the correct build surface and material. Keep scale at 100% and extra XY compensation at zero.
* Keep the supplied side tilt. The axle axis is 12° from vertical to keep jaw bending largely in the layer plane and allow support under the recessed lower clip. This differs from the V7.1 print orientation. Compare A, B and C within this run.
* Use normal automatic support, 40° threshold, 1.5 mm base spacing, three top interface layers, 0.16 mm contact gap and 0.35 mm XY separation. Inspect Preview for support under both clips and the tab. Block trapped support in bores, entry and flexure slot if needed. Let the plate cool and remove support while backing each jaw. Reject scarred or fused jaws. Do not file working surfaces.
* Reference slice of the assembled plate using PrusaSlicer 2.9.2 estimated 11.21 g including tags, brim and support. Bambu Studio import and slicing are unverified. Use its Preview for the final total.

## Physical screening

Test C, then B, then A on an empty assembly. Check for axle wear between variants. Record results separately for each in Results.csv. Stop at the first crack, whitening, permanent opening, binding or unexpected detachment.

1. **Installation.** Inspect both roots under light. Support the rail, align both openings with the axle and press evenly. Record whether each seats without excessive force.
2. **Rotation.** Move from closed to 90° and back five times. Watch for binding, asymmetric jaw movement or walking off the axle.
3. **Retention.** With the latch open, apply a gentle outward tug without attempting release. Confirm both clips stay seated. Check again after cycling. Do not lift the box by the latch.
4. **Locking.** On a supported empty box, seat the mating module and verify positive lip capture and thumb release. Run 25 lock/release cycles, inspecting after 1, 5 and 25. Test box and lid connections separately. Use a known good latch on the opposite side.
5. **Removal.** Unlock, support the axle close to each clip and press from both clip roots in the reverse installation direction. Avoid twisting, prying one jaw or pulling on the long tab. Inspect both roots and tips immediately. If intact, repeat up to five installation/removal cycles. Recheck rotation and retention.

The counts are proposed screening checkpoints. Physical fit, removal and durability are pending. The CAD interference checks confirm mechanical capture and intended snap contact, not the force required.

## Rebuild in the repository

Use the dependencies in ../V7/Production/source/requirements.txt and run from Ornament80/V7.2.

```sh
export PYTHONPATH="$PWD/../V7/Production/source:$PWD/../V7/V7.1"
python3 test72.py
python3 check.py > Validation.txt
python3 guide.py
```
