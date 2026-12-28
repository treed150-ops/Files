# Corner organizer · Phase 1 Rev B

**Appearance review | Black PETG | Dimensions in mm**

One continuous rail follows both walls, rounds the rear corner and wraps across the curved front. All three tiers use the same loop. The 5 × 9 band rises to 50 above the shelf and leaves 41 open below it. Six slim uprights carry the band, two along each run. No rail seams or glue are needed.

| Angled view | Front |
|---|---|
| ![Perspective](Angle.jpg) | ![Front](Front.jpg) |
| Top | Rear |
| ![Closed loop](Top.jpg) | ![Rear](Rear.jpg) |
| Front return and upper cap | Separated stud and underside clip |
| ![Transition](Joint.jpg) | ![Fastening](Base.jpg) |

## How the rail comes off

![Guide, stud and clip](Details.png)

The inside of each front return has a shallow guide. It leaves about 0.55 radial clearance around the two outer posts on the lower tiers to limit lateral movement. The rear post has 1.4 clearance. On the top tier the caps end below the loop, so the six uprights support it independently.

Fit the guard to the loose deck first. Lower its studs through the six holes, then push the U-clips toward the rim from underneath. Short recesses in the perimeter rib give access to the grooves. Stack each guarded shelf over the structural keys, seat the next posts or caps and insert the transverse pins. To remove a lower guard, unload and unstack the tiers above it first. Slide the clips inward and lift the guard free.

## Exploded assembly

![Exploded assembly](Exploded.jpg)

## What stays the same

- Wall projections 205 × 205, maximum front span 272, deck levels 25, 255 and 485, overall height 535.
- Three identical 5 thick decks retain the drainage array and rib layout. Only rail holes and local rib clearance change.
- The Ø20 posts, keyed joints, caps and cross-pins retain their Phase 1 geometry. The [original fit coupon](https://github.com/treed150-ops/Files/blob/main/Corner_Organizer/Phase1/Fit.stl) still tests the structural joint. It does not test the new clips.

## Print and validation notes

Print each loop upside down with the continuous top face on textured PEI and the uprights growing vertically. The 204.15 square envelope fits the P2S with an 8 brim on every side. Print the clips flat. Check the short overhangs at the stud ends and upright junctions with the 0.6 nozzle before deciding whether localized support is needed.

The model check found one connected loop per tier and no positive-volume collisions involving the rails or clips above 0.001 mm³. Allow for PETG shrinkage and warping. Confirm all six studs seat together, clips retain after repeated removal, and the guides clear the posts on a physical trial. Strength, stability and print quality remain unverified. This revision is for approval only.

To regenerate the review images, use Python 3.12 with manifold3d 4, trimesh 5, NumPy, SciPy, Shapely and Matplotlib. Run model.py, validate.py and details.py, then blender -b -P render.py with Blender 4.3. The scripts share /tmp/revB.json.
