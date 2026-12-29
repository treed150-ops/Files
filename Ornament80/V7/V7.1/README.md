# Ornament80 V7.1 · Smooth Standard latch

![Smooth latch](images/Angled.png)

[Front](images/Front.png) · [Rear](images/Rear.png) · [Mesh and fit report](Validation.txt)

The three front recesses are filled flush. The release pad is smooth to the original crest depth of 11.91 mm from the wall datum. This fills the valleys between the two raised grip ribs while retaining the rounded pad footprint. The S emboss is gone. The long horizontal opening is the working flexure slot and must stay clear.

## Print the pair first

Open PETG_2x_V7.1.3mf as a project in Bambu Studio. Use PETG_6x_V7.1.3mf for three pairs after confirming fit. Each STL and project uses the supplied 45° tilt about the horizontal axle. Keep the thumb end down and both clips up. This keeps the bearing axis parallel to the plate and avoids loading a single layer along the paddle neck.

* Select P2S, 0.4 mm nozzle, 0.20 mm layers, 0.42 mm lines, four walls, 100% rectilinear fill and 4 mm outer brim. Use dry PETG and select the calibrated profile for your spool. The starting material preset is PETG HF. Keep scale at 100% and hole compensation at zero.
* Start with normal automatic support, 37° threshold, two interface layers, 0.20 mm top and bottom gaps and 0.40 mm XY separation. Inspect the first contact under the thumb pad, projecting locking lip, paddle shoulders and underside of each clip. Add support locally if islands appear. Block inaccessible support inside both bores, entry throats and the long flexure slot in Prepare, then verify in Preview. The projects use automatic support without painted exclusions.
* Let the parts cool. Remove brim and support from the outside, supporting each clip at its root. Do not pry the jaws apart or sand the bore. Inspect the complete slot against light. Reject bridged slots or fused throats.
* With the smooth face out and tab down, press both clips evenly onto the 4.66 mm rail. Check retention and rotation, lock an empty box and lid, then test a box joint. Compare release force to the original S over repeated cycles. Stop on whitening, sticking or incomplete capture.

The two C clips, 38 mm width, slot, locking bar and catch lip retain the V7 geometry. The rigid sweep compares the designed snap contact with V7. Filling the face can change stiffness and thumb traction. Printed force, fatigue and the 0.4 mm process remain unqualified. The projects have been checked as 3MF geometry, without slicing.

## Rebuild

The [approved original](../Production/stl/Paddle_S.stl) and V7 projects remain unchanged. From this directory in the repository, install ../Production/source/requirements.txt and run the following commands. Omit render if Blender is unavailable.

```sh
export PYTHONPATH=../Production/source
python3 build.py render
python3 verify.py > Validation.txt
```
