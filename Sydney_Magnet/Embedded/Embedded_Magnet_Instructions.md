# Sydney softball • embedded backing

**Print the 23 mm coupon first.** Open the numbered 3MF as a project in Bambu Studio. Keep the orientation as supplied. The flat refrigerator side goes on the plate. The sealed top bonds to the existing face. The STLs contain enclosed voids and carry no pause or profile. Avoid mesh repair, cavity filling and automatic orientation.

![Section](Embedded_Magnet_Cross_Section.png)

## Before sending either print

Select a Bambu Lab P2S with a standard 0.4 mm nozzle, black Bambu PLA Basic and Textured PEI. Confirm 0.10 mm first and subsequent layers, no adaptive layers, Arachne, three walls, 100% rectilinear infill (stored as zig-zag in Studio 2.9), no support, ironing or prime tower. Bridge, internal solid infill and top surface speeds are set to 20 mm/s throughout both projects. The refrigerator side is geometrically flat. Textured PEI leaves a grain.

1. Slice and inspect Preview. Layers 1–4 form the floor. Layers 5–25 must leave every pocket empty. Check for exactly one **Pause** before layer 26, the first bridge at Z 2.60 mm. If missing, select that layer on the vertical slider, right-click the plus and choose **Add Pause**, then re-slice and verify. Never add a second pause or use Change Filament.
2. Measure each magnet. After layer 25 finishes at Z 2.50, wait for the head to park. Leave the plate seated. Insert one magnet for the coupon or all four for the back with consistent polarity. Keep loose magnets away from the toolhead. Use a nonmagnetic straightedge and check for rocking, debris, lift or proud edges. A nominal 2.00 mm magnet rests at Z 0.40 and ends at Z 2.40. Do not resume unless each is seated and recessed by 0.10 mm.
3. Clear tools and hands. Watch the first crossing for magnet lift, nozzle contact or loose strands. Stop if anything shifts. Layers 26–29 seal the pockets. After cooling, inspect both skins for holes or bulges, shake gently to check retention and test grip on the actual refrigerator. Confirm the full assembly holds before leaving it unattended. Keep loose magnets away from children and pets.

![Pause view](Embedded_Magnet_Back_Preview.png)

## Verification and limits

Compared with Sydney_Magnet at 3414835, the 120 mm flat glue interface and four original centers are retained. The original 0.25 mm high rim bevel to Ø119.6 is on the bed side after reversing print orientation. No separate locating pins were present. Figure seats remain in the approved face. The backing changes from 3.20 to 2.90 mm. The tallest front feature is 0.50 mm seat height plus 1.90 mm Sydney height, giving **5.30 mm assembled before glue** against the 5.60 mm limit. Dry-fit before bonding. No original files changed.

Both reloaded STL meshes passed watertight, consistent winding, positive material volume, nondegenerate triangle and two-faces-per-edge checks. Each pocket is a separate inward-facing cylindrical shell, Ø15.30 × 2.10 with the same 192 segments as the original. Nominal radial play is 0.15 mm. No internal supports or posts.

Bambu Studio 02.09.02.65 CLI sliced both supplied projects successfully in standalone slice mode. Each produced 29 uniform layers from Z 0.10 to 2.90, one native M400 U1 before layer 26 extrusion, open pockets through layer 25 and 36 crossing paths per pocket at 20 mm/s on layer 26. The CLI flagged T65535 in the stock P2S end-of-print AMS unload sequence. Packaged sliced export crashed, so these are editable project files. Re-slice locally with the trusted P2S preset and check Preview before printing. No printer-ready G-code is supplied. Physical fit, firmware parking and resume, bridge quality, magnet retention and holding force remain untested.
