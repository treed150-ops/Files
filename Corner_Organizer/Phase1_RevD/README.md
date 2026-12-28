# Corner organizer · Phase 1 Rev D

**Visual review and two fit trials only | Black PETG | Dimensions in mm**

The three usable surfaces sit at 25, 205 and 385. Each 180 step leaves 175 below the next deck and 169 under the ribs. Lifting an upright bottle straight over a 50 rail leaves only 119 under the ribs. Taller bottles may require tilting or top-tier storage.

| Angled | Front |
|---|---|
| ![Angled](Angle.jpg) | ![Front](Front.jpg) |
| Rear | Top |
| ![Rear](Rear.jpg) | ![Solid deck](Top.jpg) |

![Elevation and plan](Dimensions.png)

The same solid deck is used three times. Each retains three keyed post openings and six rail holes at the perimeter. The 5 thick floor and 6 deep ribs remain. A rear rib cutout radius changed from 13 to 11.5 to eliminate two tangent edges and leave 1.5 of material at the narrow points. This is underneath the deck and does not change post fit. The exterior views were rendered before this underside fix. The revised geometry was used for validation.

The face has no drains or recesses in the storage area. Wipe away standing water. A face-down print will pick up the PEI texture. Use a PETG-compatible smooth plate with the manufacturer's release precautions if a gloss-smooth finish is essential.

## Assembly

![Exploded assembly](Exploded.jpg)

Clip the paired loops to each deck before stacking. Insert the feet, add posts, lock with pins and repeat with the next deck. Fit caps above the last deck. Reverse the sequence to remove the rails. Six intermediate posts now have 175 bodies and 20 keys. Each key crosses 5 of deck and engages 15 in a 16 socket. The 12 flats, Ø4.6 bores and pin axes 8 above each surface are unchanged.

![Rail section](Section.png)

## Print the coupons only

P2S, 0.6 hardened nozzle, dry black PETG, textured PEI. Import each STL separately in mm at 100%, retaining orientation and relative placement. Use 0.24 layers, five walls, five top and bottom layers and 25% gyroid with solid stems, pins and clips. Preview the stud lip, pin bores and labels. Keep supports out of the bores. Use a small outer brim on the tall stem if needed. Cool before removal.

### RailFit.stl · 112 × 53 × 59.1

![Nine loose parts, contrast added to the plan](RailFit.png)

1. The five labeled sleeves have 0.15, 0.20, 0.25, 0.30 and 0.35 radial clearance on the same Ø5 stem. The corresponding bores are 5.30, 5.40, 5.50, 5.60 and 5.70. Rev D currently models 0.30. The two clips are identical. One is a spare.
2. Start with 0.35. Push the stem through the flat, unmarked face of the label tab. The shoulder seats against this face. The tube points down toward the shelf. Test progressively smaller gaps without forcing.
3. Rest the tube end on the smooth face of the miniature deck. Pass the stud through the fixed Ø5.5 opening. The ribs face away from the sleeve. From the ribbed side slide the clip, open end first, toward the nearest edge into the narrow groove between the deck and stud tip.
4. Check for a fully seated shoulder, side play, pull-out, rattling and stress whitening. Slide the clip back inward to release. Repeat five times. If the stem binds only in the deck, report that separately. A single test cannot establish six-hole alignment on a full print.

### StructuralFit.stl · 116 × 61 × 19

This is a byte-for-byte copy of the original Fit.stl. Insert the key from above into the tallest face of each socket, starting at 0.35. Align the bore with the label and slide the gauge pin through. Remove the pin before pulling the key. Repeat five times. Report the smallest freely removable fit for each coupon and whether the pin and clip stay in place.

## Validation and material budget

All 48 assembled scene parts passed closed-volume, winding and manifold checks. Of 1,128 pairs, 132 had overlapping bounding boxes and were checked by solid intersection. None exceeded 0.001 cubic mm of overlap. Both STL exports were read back as closed volumes, nine rail pieces and three structural pieces. The checks cover static geometry. They do not establish print quality, physical retention or load capacity.

| Group | Quantity | Estimated PETG, total |
|---|---:|---:|
| Solid-face decks | 3 | 518 g |
| Intermediate posts | 6 | 289 g |
| Upper and lower loops | 3 pairs | 180 g |
| Feet, caps, pins and clips | 33 | 49 g |
| **Organizer** | **48 pieces** | **1,036 g** |

At 1.27 g/cm³, fully dense geometry is 1,374 g. The planning estimate uses effective solid fractions of 72% for decks, 69% for posts, 85% for feet, 88% for caps and 100% for thin or small parts. These approximate shell and infill effects. Allow 1.2–1.3 kg including both tests (up to 64 g solid), brims and modest waste. Confirm by slicing before printing. Largest bed envelope is 221 × 221 including an 8 brim. Posts are 195 long including keys. Print both rail loops separately, top faces down, checking localized overhangs at the guides and studs.

## Stability estimate

Assuming a level rigid surface, full Ø24 foot contact, no sliding and the above mass distribution, the forward support boundary is 157.6 from the corner along its bisector. Rev D's estimated center projects to 118.4, leaving 39.3 forward and about 77 to either side edge. The center height falls from 256.5 in Rev C to 207.1. A simple top-edge push threshold equals weight times forward margin divided by rail height above the counter. This gives **0.92 N** forward for empty Rev D versus **0.82 N** for Rev C. These are small forces.

A 500 g bottle centered 180 from the corner along the bisector leaves only 19.2 forward margin versus 20.8 for Rev C. Shortening the posts also removes counterweight. Height alone does not improve resistance to a static overhanging load. For the same section and load, an isolated post's bending deflection scales roughly as (175/225)³, about 47% of the prior value. Joint play, shelf sag, PETG creep and rocking still require loaded trials. Keep glass low and toward the corner and use a suitable wall restraint before loading. No load rating is assigned.

## Review source

Use Python 3.12 with manifold3d 4, trimesh 5, Shapely, NumPy, SciPy, Matplotlib and Pillow. Run model.py, validate.py, coupon.py, plan.py and drawing.py. Render via blender -b -P render.py with Blender 4.3. Temporary scene data uses /tmp/revD.json. Rev C comparison uses /tmp/revC.json from the preceding revision. Section.png is unchanged from Rev C.
