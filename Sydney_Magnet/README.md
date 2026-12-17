# Sydney’s Vermont Storm Dad magnet
[Front](Front.png) · [Angle](Angle.png) · [Rear](Rear.png) · [Exploded](Exploded.png) · [Toolpath proof](Toolpaths.png) · [Nine-color assembly](Assembled.3mf)

![Model projection](Front.png)

120 mm diameter • 5.6 mm maximum before glue • PLA • four physical prints plus a fit coupon. The assembled file is for inspection only. Print numbered files in order. Each 3MF is one multipart plate with local filament assignments. The STL files are aligned material bodies. Do not print each color separately. If importing the STLs, select all files with the same prefix together and load as one object with multiple parts, retaining relative heights.

## Plate and filament guide

| File | Nozzle | AMS 1 | AMS 2 | AMS 3 | AMS 4 |
|---|---|---|---|---|---|
| [00 Coupon](00_Fit_04.3mf) | 0.4 | Black | — | — | — |
| [01 Back](01_Back_04.3mf) | 0.4 | Black | — | — | — |
| [02 Face](02_Face_02.3mf) | 0.2 | Black | Royal blue | Golden yellow | Red → white |
| [03 Sydney](03_Sydney_02.3mf) | 0.2 | Black | Skin | Blonde → royal blue | Brown → white |
| [04 Dad](04_Dad_02.3mf) | 0.2 | Black | Skin | Dark gray | Brown |

The face combines A, B, C, F, G and H. Sydney and Dad each print as a single insert. Nine colors are preserved across plates. The ball uses a black rim and red seams inset flush with the gold leather. Fine strokes and shadows were adapted from the approved front proof. The crest is a trace of that proof, not an exact reproduction of the original vector mark.

## Bambu Studio setup

Choose the installed P2S printer profile and matching nozzle. These are unsliced projects with basic settings, without machine-specific start code. Confirm filament mapping by part name. Use 0.10 mm layers including the first, Arachne, PLA, solid rectilinear fill, no variable layers, no raft, no supports. Use a smooth plate and calibrated first layer. Keep the prime tower on for color work. Check purge volumes for dark-to-light transitions. If Studio changes layer heights use the Z heights below.

**Add the pauses manually in Preview and reslice.** The same slot is reused at different heights. Studio will display the initial spool color for both phases. Check in Preview that the old material is unloaded from the nozzle before replacing it. If it is still loaded, adjust the filament order so the layer ends on another slot before pausing. Never pull loaded filament. Use matching PLA profiles, disable automatic refill and purge until clean. If the printer cannot release a slot at pause, assign separate virtual filaments and use a compatible manual change workflow before starting.

* 02 — Complete 1.20 mm, then pause before 1.30 mm (layer 13). Replace red in slot 4 with white. Allow extra flushing to avoid pink lettering.
* 03 — Complete 1.30 mm, then pause before 1.40 mm (layer 14). Replace blonde in slot 3 with royal blue and brown in slot 4 with white.
* 00, 01 and 04 — No swaps. Magnets are installed after printing.

## Fit and assembly

1. Print the [23 mm coupon](STL/00_Fit_04_Black.stl) first, opening up. Check the actual 15 × 2 mm magnet slides in without force. The 15.3 × 2.1 mm seat allows 0.15 mm per side and 0.10 mm under the magnet. Check flushness with a straightedge before committing to the back.
2. Print the 3.2 mm back with holes up. Its four centers are (0, ±41) and (±41, 0) mm with a 1.1 mm floor. The face prints decoration up. Allow both disks to cool flat. Dry-fit with the smooth surfaces together and edges aligned.
3. Dry-fit Sydney left and Dad right into the 0.30 mm seats, nominal 0.18 mm clearance per side. Remove stray strings. Lightly scuff only bonding surfaces, clean and dry. Use a thin film of PLA-compatible epoxy on the disk joint. Clamp evenly using soft pads clear of raised details. Bond the inserts with a toothpick-sized application spread thinly under each. Avoid squeeze-out. Follow the adhesive cure time.
4. Test polarity and mark the exposed faces. Secure the four magnets with a thin epoxy film, wipe excess, check flushness and cure fully away from steel. Keep loose magnets away from children and pets. Test holding force low on the refrigerator before use.

## Verification and source

17 STL bodies including coupon checked for closed volume, winding and nondegenerate faces. No pairwise overlap above 0.000001 mm³ in the assembled meshes. At 0.10 mm section spacing the combined parts passed a layer support check with 0.04 mm lateral tolerance. The angle and rear are shaded geometry projections. Approval contains the earlier artistic views.

PrusaSlicer 2.9.2 sliced the individual materials at 0.10 mm with Arachne. Toolpaths.png composites extrusion paths at their assembled locations. Isolated color bodies can trigger unsupported or low adhesion warnings because their foundations are on other channels. This check shows the lettering, jersey 21, crest and stitching. Some hair, glove and outline strokes merge or fall below 0.45 mm. It does not validate Bambu Studio scheduling, purge performance or physical fit. Inspect the combined P2S preview before printing.

Edit NAME and NUMBER in build.py to re-typeset the inscription and number. Defaults use the traced paths. Alternate text uses Z003 and Liberation Sans Bold Italic at the Linux paths in the script. Inspect custom text for fit. Edit art.svg by path ID, retaining absolute M coordinate lists and Z closures with transforms baked in. The small ball stitches are generated in build.py. Running trace.py overwrites the SVG from Approval/front.png.

Use Python 3.12 with numpy, manifold3d, trimesh, opencv-python-headless and Pillow. Run python build.py then python verify.py from this directory. To regenerate the toolpath proof use PrusaSlicer CLI on each STL separately with --center 100,100 and the settings above. Save each as its full STL name plus .gcode and run python proof.py followed by that folder path. Do not send those diagnostic slices to the printer.
