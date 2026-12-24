# Ornament80 V6 • Screw-free mechanism trial

**Stage 1 only.** Print the two small plates below. Use the same parts to test one joint at a time. You need no screws, glue, purchased hardware, or modifications to your printed V4 box for these tests. Keep the V4 box and dividers intact. The larger approval assembly, full-size production release and additional heights are on hold.

![Assembly order and lever positions](Review.png)

[Exploded](Exploded.png) · [Open](Open.png) · [Closed](Closed.png) · [Validation results](Validation.txt)

## Print both plates

| Project | Pieces | Estimated filament |
|---|---:|---:|
| [Pin_Test_PETG_V6.3mf](Pin_Test_PETG_V6.3mf) | 4 solid pins and 4 cross keys | 3.33 g PETG |
| [Latch_Test_PLA_V6.3mf](Latch_Test_PLA_V6.3mf) | 3 edge samples and 2 levers | 14.12 g PLA |

These are unsliced Bambu Studio projects. Estimates use solid mesh volume at 1.27 g/cm³ PETG and 1.24 g/cm³ PLA. Allow extra for purge and any adhesion aids.

- P2S, 0.6 mm nozzle, 0.60 mm line width, 0.30 mm layers including first, three walls, solid infill, supports off, 100% scale. Confirm the correct machine, material and build plate in Studio. The files reference Bambu PLA Matte and PETG HF. Use calibrated profiles for the PLA and dry PETG actually loaded. Prefer unfilled, non-brittle PLA for the spring trial.
- Keep the saved orientations. The levers and keys print flat so their arms bend in the layer plane. Pins print on their broad heads for round journals and accurate diameters. Axial strength then depends on layer bonding. Inspect the head junction and the short bridge across each cross window. The mounts print on their ends with the keyway vertical. Check the horizontal socket roofs for sag.
- Preview the fine walls and short bridges. For the small features, try 30–40 mm/s outer walls, 20–25 mm/s bridges and the material profile's cooling and temperature settings. Let parts cool before removal. Remove strings and loose flash. Do not enlarge the holes or sand the detents during comparison. Record any print defects.

## Identify the pieces

The two materials can be printed in any colors. The render uses contrasting colors to show each function.

| Feature | One recessed dot | Two recessed dots |
|---|---|---|
| PETG pin head | [5.8 mm](stl/Pin58.stl) | [6.0 mm](stl/Pin60.stl) |
| PETG key pull tab | [Light, 0.5 mm tooth overlap](stl/KeyLight.stl) | [Firm, 0.8 mm overlap](stl/KeyFirm.stl) |
| PLA thumb tab | [Light lever](stl/LeverLight.stl) | [Firm lever](stl/LeverFirm.stl) |
| Inside face of upper PLA edge | [Box, 0.20 mm gap](stl/Box.stl) | [Lid, 0.10 mm gap](stl/Lid.stl) |

The taller [Base](stl/Base.stl) has the female rim and pivot socket. On the PLA plate the three samples are Base, Box, Lid from left to right. Each is only 26 mm wide. Their sockets are fused to the samples to eliminate adhesive from this test. Each PETG row has two pins followed by two keys. The lower Y row has one-dot parts.

## Assembly

Work over a tray. Keep the small clips away from children. Start with **6.0 mm pins, light keys and the light lever**. Change one variable at a time.

1. **Try each bare pin first.** Insert its plain end from the front of Base. The recessed line on the head should be horizontal, dots above. Align the transverse window by looking through the side of the pad. Back the pin out slightly if needed. A pin that requires forcing fails the fit test.
2. **Lock the pin.** Slide a key from left to right with dots facing you and the thin spring arm above the straight bar. The bar goes through the pad and pin. The thin arm rides over the top of the pad, behind its raised front cheek. Push until the tooth clears and catches the right edge. Check for the tooth visually, then gently pull the head outward. The bar must block withdrawal. A key that bypasses a missing or partly inserted pin is not a successful test.
3. **Release deliberately.** Push the head gently inward to unload the key. Lift the protruding right tip just enough to clear the tooth while sliding the pull tab left. Pull the pin straight out. Avoid levering the spring sideways. Repeat with the second key and other diameter. Reject any key that backs out under a light sideways tug without lifting.
4. **Install the pivot.** Hold the lever against Base, marked face toward you, curved hook up, thumb tab to the right. Insert and key the pin through the lever and socket. Check that the lever swings freely under the head while the pin stays captured.
5. **Install the striker.** Fit a pin and key directly into Box without a lever. Use matching pin diameters initially. Raise the Base lever counterclockwise about 65°. Stack Box on the Base rim with hooks and pins facing you. Align the cut ends flush and hold the two edges seated by hand. Short samples lack the corner restraint of a complete box.
6. **Cycle the joint.** Press the thumb tab clockwise past the resistance peak to its lower stop. Check that the hook rests over the striker, resists gentle separation and releases smoothly when the tab is lifted. Do not squeeze the edges together to overcome binding. Stop for cracking, whitening, excess force, loose pins or a key sliding out.
7. Transfer the striker to Lid and repeat. Repeat with the firm lever. Use 5.8 mm pins to diagnose a tight socket or too much rotational resistance. Their extra clearance can eliminate the over-center feel. Do not accept free rotation alone as a locking pass.

## Record before proceeding

Try five insertion and removal cycles per pin/key combination. For each promising latch combination, try ten initial cycles and then 50 cycles on each edge. Inspect the tooth, window, lever root and pin heads after every ten. Leave the best unloaded sample closed overnight and recheck for a permanent set or easier unintended opening. These are screening tests, not a lifetime rating.

| Edge | Pin / key / lever dots | Head retained and key stayed seated? | Rotation and closing effort | Cycles completed / wear |
|---|---|---|---|---|
| Box | | | | |
| Lid | | | | |

Report the combinations, print defects, hand force, positive over-center feel, pin migration, intentional removal and any stress marks. Advance only after both connections lock and release repeatedly by hand without drift, damage or excessive resistance. If neither passes, keep this at Stage 1.

## Mechanical design and limits

- **Captive pin.** Both solid journal sizes share a 10.2 mm head. The 6.0 mm journal offers about 7% more gross cross-sectional area than 5.8 mm, before the slot. This is a geometric comparison only. A 2.4 × 1.8 mm PETG crossbar passes through the 3.0 × 2.4 mm aligned windows. Its broad shoulder and hooked tip block sliding in opposite directions. The key carries axial withdrawal load. Its separate 1.2 mm spring arm only keeps it in position.
- **PLA socket.** The pad is 7.8 mm deep with a 2.4 mm front reinforcing cheek and 6.2 mm bore. The lever bore is 6.3 mm. A 3.6 mm nominal under-head space gives the 3.0 mm lever 0.6 mm axial freedom before pin float. V5 screw holes and shoulder sleeves are incompatible with V6.
- **PLA lever.** A longer 1.8 mm curved arm returns to a rounded root farther left. A separate stop finger limits closing travel. The spring arc extends about 68° from its nominal start to the crest, versus 44° in V5. At the centered 6 mm striker the modeled crest travel falls from 0.55 mm to 0.41 or 0.50 mm. The longer arm and lower travel aim to reduce bending strain. The closed pocket has about 0.11 mm nominal clearance to limit sustained PLA bending. No force, fatigue or elastic recovery rating is implied.
- **Clearance sensitivity.** With both 6 mm pins, the sum of two socket radial gaps and one lever radial gap is 0.35 mm. Subtracting this conservative play allowance leaves approximately 0.06 and 0.15 mm of modeled over-center travel. Printed tolerances and edge movement can consume those margins. With two 5.8 mm pins the allowance can exceed the crest on both levers.
- **Compatibility.** Using millimeters per side, fit 0.20, lidfit 0.10, mount 0.20, cross 0.20 and tagfit 0.35 remain unchanged. The test edges use the original 3 mm engagement and 0.6 mm lead-ins. Each upper pivot stays 6 mm below the seating plane and each striker 9 mm above the mating base. The 15 mm center distance is independent of box height.
- **Future integration only.** Retain two opposing side stations, lower catches and upper latches per body. The flat pad back fits between the V4 center ribs, clear of the front label. Reserve 0.15 mm for glue in the later retrofit. The larger pads require a revised jig. Do not use the V5 jig. For an intermediate lid keep the upper pair on the perpendicular faces and turn the next box 90°. Each seam uses its own hardware. No full-size or multi-joint assembly is included or physically validated here.

## Digital checks and source

The verifier reopens the 3MF projects and STLs, checks mesh volumes, dimensions, plate spacing, positive key stops, pin and head capture, seating gaps and motion at half-degree intervals. The closing path includes intentional spring interference around 27°. The free-profile sweep leaves 1.65 mm between adjacent lever envelopes at the shortest proposed 27 mm station spacing. Actual clearance during elastic deformation and operation of stacked joints needs later physical confirmation.

Use Python 3.12 in this folder. The geometry helpers are in design.py, Stage 1 parameters and layouts in v6.py, and project writer in export.py. The last two commands are optional for renderings and require Blender 4.3 with Cycles.

```sh
python -m pip install -r requirements.txt
python v6.py
python verify_v6.py > Validation.txt
python preview.py
python sheet.py
```

The GitHub archive folder contains V5 and the earlier snapshots. The V6 ZIP contains only Stage 1 assets.
