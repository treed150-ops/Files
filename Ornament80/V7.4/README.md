# Ornament80 V7.4 | Universal PLA latch

**Preferred latch — V7.3 Variant D.** The production plates use the exact tested part. Repeated-cycle durability and overnight retention are still awaiting physical approval.

[Individual STL](Universal_PLA_Latch_D_V7.4.stl) · [2 latches](PLA_D_2x_V7.4.3mf) · [4 latches](PLA_D_4x_V7.4.3mf) · [6 latches](PLA_D_6x_V7.4.3mf) · [12 latches](PLA_D_12x_V7.4.3mf)

Use one pair per connection. The projects cover one, two, three or six connections. All copies are identical and unmarked. There are no identification tags.

## Physical record

The user reported secure locking on the red universal lid and the retrofit box, no cracking during removal and better surface quality in PLA than earlier PETG prints. Slight C-clip wobble on the retrofit axle is acceptable only while the latch remains securely retained.

## Compatibility

The 38 mm smooth paddle fits the V7 and V7.1 rail and catch system, including the V4 retrofit with V7 hardware. The 5.04 mm bore, 4.35 mm throat and rounded roots and entries match the tested clips for the 4.66 mm axle. The leading tip retains the +0.25 mm drop, 2.85 mm inward projection and rounded retaining shoulder. Leave the transverse flexure slot open.

Fit the two clips evenly over the rail on the upper module, thumb tab down and lip inward. Seat the module before closing both latches. A dedicated bottom box receives the latches from above and carries no lower rails. The universal lid can accept a box above it turned a quarter turn. The finishing lid ends the stack. Compatibility with other combinations follows the common interface. Only the two fits described above were reported physically tested for D.

## Printing on the P2S

Open the 3MF as a project. Match the successful V7.3 spool and plate. Keep the supplied orientation with the axle 12° from vertical, scale 100% and standard speed mode. Do not auto-orient or use speed overrides.

| Setting | V7.3 profile retained |
|---|---|
| Material and nozzle | PLA Basic, 0.4 mm |
| First and subsequent layers | 0.16 mm |
| Line width | 0.42 mm |
| Walls and fill | Four walls, 100% rectilinear, six top and bottom layers |
| Outer / inner wall speed | 40 / 65 mm/s |
| Adhesion | 5 mm outer brim |
| Normal automatic supports | 40°, three interface layers, 1.5 mm base spacing |
| Contact gap / XY separation | 0.16 / 0.35 mm |

Inspect Preview for support under each clip and the locking lip. Check that the bore, throat and slot can be cleared. Cool fully before removing support. Brace the clip roots and avoid prying on one jaw.

## Remaining qualification

Use an empty, supported assembly. Check both the red lid and retrofit, especially the looser axle. Record the initial play and whether a gentle outward tug dislodges either clip. Repeat lock and release cycles, recording the count and checking for increased play, whitening, cracking or incomplete engagement. Separately leave the assembly closed overnight, then recheck capture, rotation, release and retention. Stop using any latch that walks off the axle, develops a crack or loses capture. No carrying or load rating.

[Validation log](Validation.txt) lists the original STL and settings hashes. The saved projects were read back and compared against the V7.3 D mesh and profile. They are unsliced. Bambu Studio toolpaths and batch prints remain unverified. Rebuild from Ornament80/V7.4 in the repository with the V7 Production dependencies using `PYTHONPATH=../V7/Production/source python3 release.py`.
