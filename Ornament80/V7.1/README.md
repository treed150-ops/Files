# Ornament80 V7.1 | Visual approval

[Six box options](Boxes.png) · [Both lids and smooth latch](Lids.png) · [Assembly and support detail](Assembly.png) · [CAD checks](Checks.txt)

The existing [V7 production set](../V7/Production/) and [smooth Standard latch](../V7/V7.1/) stay intact. This folder is the design review. New printable files are held for visual approval. Physical tests of the finishing lid and smooth latch are required before final approval.

![Assembled design](images/Closed.png)

## Assembly

Start with a bottom box. Its upper catches remain on the left and right. Its lower rails and mounting pads are absent. The underside plug, walls, floor, ribs, divider guides and label pocket remain. A bottom box cannot lock onto a module below it.

Snap two smooth PETG paddles onto the lower rails of each stackable box and lid. Open both, align the sides, seat the plug and close over the catches below. Release the top seam first on shallow stacks. The universal lid can still take a box rotated a quarter turn above it. The smooth lid ends a stack.

## Smooth lid proposal

The top is one continuous plane. The 9 mm section adds 6 mm when seated. Print top against a smooth compatible plate. Two 1.2 mm skins separated by 6.6 mm of sparse infill give bending stiffness without a solid slab. Start with 12% gyroid and three walls. Rails are recessed below the top plane. Check the support interface under both axles in this orientation. The original 3 mm insertion, 0.6 mm lead and 0.10 mm per-side lid fit remain. Body fit is 0.20 mm per side.

## Support trial

The deep box support failure was reported by the user. The cause has not been confirmed. Axle bottoms start 3.92 mm above the bed. They need local support even on the 120 mm body. The tall supports are under the upper catches. To isolate adhesion from a geometry problem, inspect the first layers and the interface under both ends before committing to another deep print.

* On stackable bodies, try one connected support base per rail, about 43 × 10.4 mm, with broad end pads and central support. Gold in the detail view represents removable material only. The illustration shows approximate support regions, not toolpaths. Keep the neighboring brim inside the bed. Avoid isolated tree tips. Bottom boxes eliminate this support entirely.
* A permanent 45° ramp from the lower wall to the outer axle would need more rise than the space above the 3 mm mating zone allows. Supports under the rotating ends must come away to leave room for the C clips. Retain the integral center webs. Under upper catches use connected normal support with a broad base and two interface layers. Avoid permanent material beneath the locking ledge where the lip engages.
* Proposed PLA profiles on P2S use 0.42 mm lines and 0.20 mm layers for 0.4, or 0.60 mm lines and 0.30 mm layers for 0.6. Use a one-layer support gap as a starting point. Center full-size models without a skirt or purge tower. Inspect support footprints in Preview. The 244.86 mm rail span leaves 5.57 mm on each side.
* Keep PETG paddles tilted 45° as supplied. Start with the 0.4 profile, four walls, solid fill and a 4 mm brim. A 0.6 trial uses three walls and the same orientation. Keep supports out of the bore, throat and slot. Verify retention, free rotation, lock, release and repeated cycling with both box and lid.

## Preliminary material budget

Unsliced PLA estimates in grams. Thin bodies and original lid use CAD volume at 1.24 g/cm³. Supports and waste are excluded.

| Height | Bottom | Stackable |
|---|---:|---:|
| 30 | 237 | 240 |
| 80 | 371 | 374 |
| 120 | 482 | 485 |

Universal lid about 189 g. Smooth lid about 215–225 g using the proposed skins and infill, including an allowance for edges and rails. The 582 g solid equivalent in the geometry log is a reference volume only. Smooth PETG latch about 1.77 g each, 3.54 g per pair or 10.63 g for six.

## Verification scope

All 30 combinations of six receiving boxes with five upper modules passed nominal CAD seating checks. Both lid and box latch stations were sampled independently. Mesh checks used in-memory triangulations. Support reliability, actual print mass, warpage, finish, latch feel and durability need slicing and physical tests. No load rating.
