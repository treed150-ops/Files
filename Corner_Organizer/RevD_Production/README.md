# Corner organizer · Rev D production

**Start with one shelf.** Print 01, 02, 03 and Test_6clips once. This trial takes about 7 hours and 226 g. Keep the parts for the final build if the test passes. A complete build with the trial clips uses an estimated **1,003 g**. Have a second spool available.

| Approved exterior | Assembly order |
|---|---|
| ![Rev D](Guide/Angle.jpg) | ![Stack](Guide/Exploded.jpg) |

## Plate schedule

Open each Plates file as a project in Bambu Studio. Each 3MF is one arranged, editable plate. Do not auto-orient or auto-arrange. Estimates are for one run, including slicer startup time. Runs include the first shelf.

| Plate | Contents | Runs | PETG per run | Time per run |
|---|---|---:|---:|---:|
| 01 | Deck, storage face down | 3 | 164.20 g | 4h 03m 25s |
| 02 | Upper loop, long stems up | 3 | 34.34 g | 1h 38m 13s |
| 03 | Lower loop, sleeves up | 3 | 26.07 g | 1h 07m 30s |
| 04 | Six posts, sockets down | 1 | 268.18 g | 7h 06m 55s |
| 05 | 3 feet, 3 caps, 12 pins, 24 clips | 1 | 47.02 g | 1h 42m 13s |
| 06 | Optional removable wall collar | 1 | 13.08 g | 30m 02s |
| Test_6clips | Early set of 6 clips | 1 | 0.90 g | 10m 44s |

The rack takes 9 pins and 18 clips. Plate 05 alone provides 3 extra pins and 6 extra clips. The early set adds six more clips. Individual STLs are in print orientation. Reference/Assembled.stl is a combined display mesh with collar, never a print plate. The illustrations reuse the approved exterior. The current reference uses the tested pins.

### Printer setup and slice checks

Use the P2S with hardened 0.6 nozzle, textured PEI and dry black PETG. Projects use Bambu Studio's 0.24 Balanced Quality and Generic PETG P2S settings, 0.24 first and regular layers, 5 walls, 5 top and bottom layers, 25% gyroid. Verify the actual material preset against your successful coupons. The reference slice used 255 °C nozzle and 70 °C textured bed. Keep scale at 100% and avoid additional hole compensation.

- 01–03 use 8 mm outer brims. Only the two rails use normal automatic supports from the bed, 25° threshold. Inspect the curved guide lips and stud ends in Preview. Keep bores clear. The two loops print separately to avoid perimeter bridges.
- 04 uses a 10 mm brim. Keep sockets open. Monitor adhesion on these 195 tall parts. Discard any shifted or split posts. Caps print closed end down. Plate 05 and the early clips use no brim. Their short cross-bores bridge without internal supports. Pins lie on an octagonal flat. Five walls fill them, and the clips are only eight layers. Sliced sparse paths on 05 occur only in feet and caps.
- 06 uses a 4 mm brim. Check the two short transverse mounting holes. Allow all prints to cool before removal. Remove only brim, support and loose strings. Do not enlarge the mating bores.

Bambu Studio CLI 02.09.02.65 returned success for every final plate. Its G-code analyzer also logged “Invalid T command (T65535)” at the stock P2S AMS unload command in the end sequence. The vendor sequence is unchanged. These are unsliced projects. Re-slice with your installed P2S profile, check the printer and AMS selection and review Preview before printing. No printer-ready G-code is supplied. Actual time and purge consumption vary.

## 1 · Full-size rail test

![Sleeve and stud](Guide/Section.png)

1. Lay the deck flat with ribs down. Check for rocking or bowing. Place the lower loop with its six hollow sleeves resting on the deck. Both straight runs face the walls.
2. Align all six upper stems at once and lower them evenly. Each Ø5 stem passes through a Ø5.50 sleeve and Ø5.50 deck hole. The lower band center is 25 high. The upper band tops out at 50. Stop if any stem must bend to seat.
3. Support the rim while turning the assembly over. From inside the rib relief, push the clip's open end outward toward the nearest edge until the neck sits in the round seat. The enlarged stud end should remain visible. Repeat six times. Inspect for incomplete seating, whitening or cracks.
4. Apply a gentle lift to each rail connection while holding the deck down. Check flatness, shoulder contact and clip security. To remove, support the stud and push the clip back toward the deck center. Do not lever against a thin rail. Check one disassembly and reassembly before repeating 01–03 twice.

## 2 · Assemble the stack

![Dimensions](Guide/Dimensions.png)

1. Work away from the wall for pin access. Place the three feet under the first deck. Align all transverse holes parallel to the same straight wall run. Each 12 key crosses 5 of deck and seats 15 in the socket above. Seat three posts socket down. Pass one pin through each joint by hand and center it.
2. The **28 mm octagonal pin** on Plate 05 matches the physical coupon. Its 4.2 corner diameter fits the unchanged Ø4.6 bore. The original Rev D preview instead showed a 21 × Ø4 round pin. OptionalRound21.stl preserves that geometry separately. It is untested and excluded from the plates. Do not substitute it on the basis of the octagonal pin test.
3. Lower the second deck over the three keys. Seat three more posts and insert three pins. Slide the optional collar over the upper rear post before adding the last deck. The collar does not require a change to any post.
4. Lower the third deck, seat the caps and center the final three pins. Confirm all nine pins engage both socket walls. The three Ø20 post lines should be vertical. Check levels 25, 205 and 385 and overall height 435. The two shelf gaps provide 169 clearance under ribs. An upright bottle lifted over the rail has about 119 clearance under those ribs.

## 3 · Restrain before loading

![Wall collar](Guide/Wall.png)

The removable collar is a new accessory, untested on your wall. The Ø20.8 ring slips over the upper rear post. The flat flange sits against one wall, extending along it. The reference position spans heights 330–348. Hold the empty rack level and mark the actual holes. Remove the rack before drilling. Check for plumbing, wiring and waterproofing. Use two corrosion-resistant pan-head screws and anchors selected for the substrate, with shanks clearing Ø5.2 and heads bearing fully on the 6 thick flange. Hardware is not supplied. Do not rely on adhesive or weak tile alone. If the flange cannot sit flush, do not pull the rack out of square with screws. Use an independently rated restraint where required.

To take down, empty the rack, support it and remove the wall screws. Withdraw the top pins, caps and top shelf, slide off the collar and continue downward. Never lift a loaded unit by the rails.

## 4 · Staged stability and load trial

The foot line extends only about 158 forward from the rear corner along the bisector. The curved front reaches about 209. Keep heavy items low and toward the rear. The earlier empty-rack model predicted tipping from a forward top push of roughly 1 N. Do not rely on the rack freestanding around glass. Fit the restraint first. There is no certified load rating.

1. **Empty.** On a level, dry counter verify all feet bear evenly. Check the anchored rack with a light fingertip touch from each side while guarding it from falling. Stop if a foot lifts, the anchor moves or a pin walks out. Record unloaded deck heights at the front midpoint and center.
2. **Single shelf.** Use sealed plastic water bottles over a protected area. Start with 250 g distributed on the bottom shelf. Add 250 g at a time up to the planned working load only. Wait 10 minutes at each step and record center and edge deflection. Repeat on the middle and upper shelves with the lower loads in place.
3. **Uneven loading.** With another person guarding the frame, shift one small bottle toward one side and then toward the front, staying inside the rail. Check the actual intended loading and the sequence of removing lower bottles. Stop immediately for sliding, rocking, shifting clips, growing sag, cracking, whitening or any anchor movement. Unload from the top first.
4. **Creep.** Recheck at 1 hour and 24 hours under monitored conditions. A conservative trial stop is 2 mm sag or 0.5 mm permanent set after one hour unloaded. These are screening criteria, not a load certification. Recheck weekly, keep the surface dry and discontinue use if the plastic deforms.

## Engineering record

The fit changes are confined to the 12.30 structural openings and Ø5.50 sleeve bores. The Rev D rear rib relief remains 11.5 radius. The deck stays solid with three key openings and six attachment holes. Nominal dimensions are millimeters. See Guide/Geometry.txt and Guide/Slicing.txt. Static mesh checks cover 49 installed solids including the collar. Physical testing so far covers the user's coupons only.

Source uses Python 3.12, manifold3d 4, trimesh 5, networkx, NumPy, SciPy, Shapely, matplotlib, Pillow and lxml. From this directory run Source/model.py, Source/export.py and Source/plates.py in order. Set BBL to the Bambu Studio resources/profiles/BBL folder. Use the matching release of Studio. The intermediate file is /tmp/production.json. Source/section.py, drawing.py and wall.py regenerate diagrams. Source/audit.py takes a folder with one subfolder per plate containing CLI result.json and plate_1.gcode. The audit is for verification only.
